"""Tessellate the final assembly STEP (XCAF, with colours and names) into per-instance STL files for rendering."""
import time, json, os, sys
import numpy as np
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ColorType
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDF import TDF_LabelSequence, TDF_Label
from OCP.TDataStd import TDataStd_Name
from OCP.TopLoc import TopLoc_Location
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE, TopAbs_SOLID
from OCP.TopoDS import TopoDS
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRep import BRep_Tool
from OCP.TopLoc import TopLoc_Location as TL
from OCP.Quantity import Quantity_Color
from OCP.TopAbs import TopAbs_REVERSED
import os; ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); OUT=ROOT+'/_work/rend/mesh'; os.makedirs(OUT, exist_ok=True)
t=time.time()
doc=TDocStd_Document(TCollection_ExtendedString('d'))
r=STEPCAFControl_Reader(); r.SetNameMode(True); r.SetColorMode(True)
r.ReadFile(ROOT+'/cad/rc_submarine_assembly.step'); r.Transfer(doc)
st=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()); ct=XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
def nm(l):
    n=TDataStd_Name(); return n.Get().ToExtString() if l.FindAttribute(TDataStd_Name.GetID_s(),n) else '?'
def fcol(f):
    c=Quantity_Color()
    for k in (XCAFDoc_ColorType.XCAFDoc_ColorSurf, XCAFDoc_ColorType.XCAFDoc_ColorGen):
        try:
            if ct.GetColor_s(f,k,c): return [c.Red(),c.Green(),c.Blue()]
        except Exception: pass
    return None
def col(l):
    c=Quantity_Color()
    for k in (XCAFDoc_ColorType.XCAFDoc_ColorSurf, XCAFDoc_ColorType.XCAFDoc_ColorGen):
        if ct.GetColor_s(l,k,c): return [c.Red(),c.Green(),c.Blue()]
    return None
inst=[]
def walk(label, loc, path):
    C=TDF_LabelSequence(); st.GetComponents_s(label,C)
    for j in range(1,C.Length()+1):
        c=C.Value(j); ref=TDF_Label(); st.GetReferredShape_s(c,ref)
        L=loc.Multiplied(st.GetLocation_s(c)); p=path+[nm(c)]
        if st.IsAssembly_s(ref): walk(ref,L,p)
        else: inst.append((p, ref, L))
F=TDF_LabelSequence(); st.GetFreeShapes(F)
for i in range(1,F.Length()+1): walk(F.Value(i), TopLoc_Location(), [])
print('leaf instances', len(inst), round(time.time()-t,1), flush=True)
man=[]
cache={}
import struct
def tess(shape, ref):
    key=ref.Tag()
    BRepMesh_IncrementalMesh(shape, 0.08, False, 0.35, True)
    groups={}
    ex=TopExp_Explorer(shape, TopAbs_FACE)
    solids=[]
    while ex.More():
        f=TopoDS.Face_s(ex.Current()); ex.Next()
        loc=TL(); tri=BRep_Tool.Triangulation_s(f, loc)
        if tri is None: continue
        fc=fcol(f)
        tr=loc.Transformation()
        pts=np.array([(lambda q:(q.X(),q.Y(),q.Z()))(tri.Node(k).Transformed(tr)) for k in range(1, tri.NbNodes()+1)], dtype=float).reshape(-1,3)
        T=np.array([[tri.Triangle(k).Value(i+1)-1 for i in range(3)] for k in range(1, tri.NbTriangles()+1)])
        if f.Orientation()==TopAbs_REVERSED: T=T[:, ::-1]
        groups.setdefault(tuple(fc) if fc else None, []).append((pts,T))
    return groups
for idx,(p, ref, L) in enumerate(inst):
    shape=st.GetShape_s(ref)
    g=tess(shape, ref)
    tr=L.Transformation(); M=np.array([[tr.Value(i,j) for j in range(1,5)] for i in range(1,4)])
    base='%03d_'%idx + ''.join(ch if ch.isalnum() else '_' for ch in p[-1])[:60]
    parts=[]
    for gi,(fc, lst) in enumerate(g.items()):
        V=[];T=[];off=0
        for pts,tt in lst:
            q=pts@M[:3,:3].T+M[:3,3]; V.append(q); T.append(tt+off); off+=len(pts)
        V=np.vstack(V); T=np.vstack(T)
        fn=f'{base}_{gi}.stl'
        import trimesh
        trimesh.Trimesh(V, T, process=False).export(OUT+'/'+fn)
        parts.append(dict(file=fn, color=list(fc) if fc else None, tris=int(len(T))))
    man.append(dict(idx=idx, path=p, name=p[-1], ref=nm(ref), refcolor=col(ref), parts=parts))
    if idx%20==0: print(idx, p[-1], round(time.time()-t,1), flush=True)
json.dump(man, open(ROOT+'/_work/rend/manifest.json','w'), indent=1)
print('done', round(time.time()-t,1))
