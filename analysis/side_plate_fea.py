"""Side plate under thruster loads, and its natural frequencies wet and dry. Usage: side_plate_fea.py side_plate.step SIZE out.json
Needs numpy scipy gmsh pypardiso. fea.py is the ten-node tetrahedron toolkit."""
import sys, json, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from fea import *
STEP, SIZE, OUT = sys.argv[1], float(sys.argv[2]), sys.argv[3]
E, NU, RHO = 2600., .35, 72.03/106.2*1e-9      # PLA, sliced mass over CAD volume
TMAX = 22.0                                    # N, one thruster at the seller's 2.2 kg (upper bound: that figure is at 16 V)
def build(mt, dens=RHO):
    X, T, q = mesh_step(STEP, SIZE); m = Model(X, T, E, NU, dens); x, y, z = X.T
    fix = np.where((abs(y-48) < .05) & (np.hypot(abs(x)-103, abs(z)-31) < 6))[0]       # screw contact rings on the clamp-ring pads
    M = []
    for xs, zs, cx, d in (((-57, -87), 7.5, -74, 0), ((7.5, 22.5), 15, 15, 2)):
        n = np.where((abs(y-62) < .05) & (np.minimum.reduce([np.hypot(x-a, z-b*zs) for a in xs for b in (1, -1)]) < 5))[0]; assert len(n) > 8
        M.append(m.rigid_mass(n, mt*1e-6, (cx, 102.9, 0), tuple(mt*1e-6*r*r for r in (30, 30, 30))))
    m.build(); return m, X, T, q, fix, M
out = {}
for tag, mt, dens in (('dry', 210, RHO), ('wet', 210+81+190, 1.0e-9)):      # wet: displaced volume 81 cm3 plus water held in the duct 190 cm3 [A]; plate counted at water density extra
    m, X, T, q, fix, M = build(mt, dens); fixed = (fix[:, None]*3+np.arange(3)).ravel(); f, _ = m.modes(6, shift=-1., fixed=fixed); out['f_'+tag] = f.round(1).tolist()
    if tag == 'dry':
        out.update(size=SIZE, nodes=len(X), tets=len(T), q_mean=float(q.mean()), q_min=float(q.min()))
        dof = lambda k: m.N0+6*k; W = 210e-6*9810
        for name, L in (('full_thrust', ((0, 0, TMAX), (1, 2, TMAX))), ('jammed_or_carried_5g', ((0, 2, -5*W), (1, 2, -5*W)))):
            F = np.zeros(m.N)
            for k, ax, v in L: F[dof(M[k])+ax] += v
            if name == 'full_thrust':
                for k in M: F[dof(k)+2] -= W-.081*9.81            # own weight in water
            u, _, info = m.solve(F, fixed); e, vn, _, _ = m.stress(u); i = int(np.argmax(vn)); g = m.solve(F, fixed)[2]
            out[name] = dict(vm=float(vn[i]), at=X[i].round(1).tolist(), p999=float(np.percentile(vn, 99.9)), sf=35/float(vn[i]), tip_mm=[float(np.linalg.norm(u[dof(k):dof(k)+3])) for k in M], applied_N=float(np.linalg.norm([sum(v for k, a, v in L if a == ax) for ax in range(3)])), residual=info['residual'], reaction_N=info['reaction'])
json.dump(out, open(OUT, 'w'), indent=1); print(json.dumps(out))
