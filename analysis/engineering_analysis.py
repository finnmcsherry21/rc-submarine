"""Depth, stability, thermal, electrical and propulsion estimates for the RC submarine.
Writes analysis/engineering_analysis.json and four plots in docs/. Run after hydrostatics.py. Needs numpy scipy trimesh matplotlib.
[S] = supplier figure, [A] = assumption, everything else is calculated from the CAD or from those two."""
import json, os, sys
import numpy as np, trimesh
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H); sys.path[:0] = [R+'/cad']
import build_assembly as BA
HY = json.load(open(H+'/hydrostatics.json')); g = 9.81; RHO = 1000.; out = {}
plt.rcParams.update({'font.size': 10, 'axes.grid': True, 'grid.alpha': .3, 'axes.spines.top': False, 'axes.spines.right': False, 'figure.dpi': 150})
BL, OR, GN, RD, GY = '#1f6fb4', '#e07b00', '#2a9d5c', '#c0392b', '#666666'
depth = lambda p: p*1e6/(RHO*g)                      # MPa -> m of fresh water, gauge

# ---------------------------------------------------------------- 1 depth
OD, ID, dOD, dID = 88.9, 76.2, .7, 2.0               # [S] BR-102649 and its tolerance
L = 240.                                             # full tube length: conservative, the flanges support part of it
E_S, E_C, NU = 2900., 1450., .37                     # MPa, cast acrylic short term, and [A] half of it for creep
SC = 98.; KD = .8                                    # MPa compressive strength, low end; [A] out-of-round knockdown on buckling
def hull(od, id_, E):
    a, b = id_/2, od/2; t = b-a; D = od-t
    k_hoop = 2*b*b/(b*b-a*a)                         # Lame, bore, external pressure: |hoop|/p
    pc = 2.42*E*(t/D)**2.5/((1-NU**2)**.75*(L/D-.45*(t/D)**.5))   # Windenburg-Trilling (US Experimental Model Basin)
    return dict(t=t, hoop_per_MPa=k_hoop, crush_m=depth(SC/k_hoop), buckle_m=depth(pc*KD))
hn, hw, hc = hull(OD, ID, E_S), hull(OD-dOD, ID+dID, E_S), hull(OD-dOD, ID+dID, E_C)
FOAM_P = .104; FOAM_SF = 2.5                          # MPa [S] 15 psi minimum, ASTM D1621, FOAMULAR NGX project panel 9WE
r_cap, t_cap = 40.0, 6.0; q = lambda m: m*RHO*g/1e6    # end cap as a simply supported 6061 plate, x2 for the port holes
cap = lambda m: 2*3*(3+.33)/8*q(m)*(r_cap/t_cap)**2
D_OP = np.floor(depth(FOAM_P/FOAM_SF)*2)/2
foamV = HY['groups']['Foam'][1]; net_wet = HY['cases'][1]['net_g']; net_dry = HY['cases'][0]['net_g']
out['depth'] = dict(nominal=hn, worst_wall=hw, worst_wall_creep=hc, hull_sf3_m=hc['buckle_m']/3, hull_sf3_short_m=hw['buckle_m']/3, supplier_m=150, foam_crush_m=depth(FOAM_P), foam_sf=FOAM_SF, operating_m=D_OP,
    at_op=dict(p_kPa=q(D_OP)*1e3, hoop_MPa=q(D_OP)*hw['hoop_per_MPa'], hull_buckling_sf=hc['buckle_m']/D_OP, end_load_N=q(D_OP)*np.pi*(OD/2)**2, cap_MPa=cap(D_OP), foam_sf=depth(FOAM_P)/D_OP),
    end_cap_MPa_at_150m=cap(150), foam_loss_to_sink_pct=100*net_wet/foamV, vacuum_test_equiv_m=depth(10*3386.4e-6))
fig, ax = plt.subplots(figsize=(8, 3.9))
rows = [('Supplier rating, acrylic tube', 150, GY), ('Tube buckling, nominal wall, short dive', hn['buckle_m'], BL), ('Tube buckling, thinnest wall, short dive', hw['buckle_m'], BL), ('Tube buckling, thinnest wall, long-load', hc['buckle_m'], BL),
        ('Tube limit used here (last row above / 3)', hc['buckle_m']/3, GN), ('XPS foam crush (15 psi minimum)', depth(FOAM_P), OR), ('Operating limit for this build', D_OP, RD)]
for i, (n, v, c) in enumerate(rows[::-1]): ax.barh(i, v, color=c, height=.62); ax.text(v*1.06, i, '%.3g m'%v, va='center', weight='bold')
ax.set_yticks(range(len(rows)), [r[0] for r in rows[::-1]]); ax.set_xscale('log'); ax.set_xlim(1, 1500); ax.set_xlabel('depth in fresh water, m (log scale)'); ax.set_title('The foam sets the depth limit, not the hull', loc='left', weight='bold'); ax.grid(axis='y', visible=False)
fig.tight_layout(); fig.savefig(R+'/docs/analysis_depth.png'); plt.close(fig)

# ---------------------------------------------------------------- 2 stability
W = HY['mass_g']/1000*g; cg, cb = np.array(HY['cg']), np.array(HY['cb']); BG = (cb-cg)[2]
h = 2.0; P, Q = [], []                                # voxel centres and the volume each stands for; scaled so every body keeps its CAD volume
for (n, f, M), in zip(BA.ITEMS):
    k = os.path.basename(f)[:-3]; r = [x for x in HY['rows'] if x['name'] == n]
    if not r or not r[0]['wet'] or r[0]['vol'] <= 0: continue
    p = [d for d in (R+'/_work/pstl/', R+'/_work/cstl/') if os.path.exists(d+k+'.stl')][0]
    m = trimesh.load(p+k+'.stl'); M = np.array(M, float).reshape(-1, 4); m.apply_transform(np.vstack([M[:3], [0, 0, 0, 1]])); v = m.voxelized(h).fill().points
    P.append(v); Q.append(np.full(len(v), r[0]['vol']*1000/len(v)))
G = np.stack(np.meshgrid(np.arange(-132, 162, h), np.arange(-46, 46, h), np.arange(-46, 46, h), indexing='ij'), -1).reshape(-1, 3); rad = np.hypot(G[:, 1], G[:, 2])
e = G[(rad < OD/2) & ((G[:, 0] < 127) | (((G[:, 0]-127)/34.6)**2+(rad/34.3)**2 < 1))]; P.append(e); Q.append(np.full(len(e), HY['hull_cm3']*1000/len(e)))
P, Q = np.vstack(P), np.concatenate(Q); Q *= HY['volume_cm3']*1000/Q.sum()
def afloat():
    o = np.argsort(P[:, 2]); cv = np.cumsum(Q[o]); need = W/g/RHO*1e9; i = np.searchsorted(cv, need); zw = P[o[i], 2]; s = P[:, 2] <= zw
    layer = abs(P[:, 2]-zw) <= h*1.5; a = Q[layer]/(3*h); y = P[layer, 1]; x = P[layer, 0]
    kb = (Q[s]*P[s, 2]).sum()/Q[s].sum(); x0 = (a*x).sum()/a.sum()
    return dict(waterline_z=float(zw), cb_z=float(kb), waterplane_cm2=float(a.sum()/100), BM_T=float((a*y*y).sum()/need), BM_L=float((a*(x-x0)**2).sum()/need), GM_T=float(kb-cg[2]+(a*y*y).sum()/need), GM_L=float(kb-cg[2]+(a*(x-x0)**2).sum()/need))
out['stability'] = dict(GM_submerged_mm=BG, righting_max_Nmm=W*BG, righting_per_deg_Nmm=W*BG*np.pi/180, surface=afloat(), old_net_wet_g=14.3, new_net_wet_g=net_wet, net_dry_g=net_dry)
def proj(ax_):                                        # solid silhouette area (cm2) and centroid of the wetted bodies along an axis
    c = np.unique(np.round(np.delete(P, ax_, 1)/h).astype(int), axis=0)*h; return len(c)*h*h/100, c.mean(0)
Af, cf = proj(0); Ap, cp = proj(2)
XT = 15.0   # duct centre from the CAD bounds
arm = XT-cg[0]
def heave(T, Net):                                    # T down, N; steady descent if T > net lift. Nose-down pitch
    D = max(T-Net, 0); M = T*(XT-cg[0])-D*(cp[0]-cg[0]); s = (M-W*(cb-cg)[0])/((W+Net)*BG); return np.degrees(np.arcsin(s)) if s < 1 else np.nan
ZT = 86.0                                              # tether saddle height above the thrust line
def surge(T, f=0.): s = T*((1-f)*cf[1]+f*ZT)/(W*BG); return np.degrees(np.arcsin(s)) if s < 1 else np.nan      # thrust on z = 0; drag at the silhouette centroid, share f at the saddle: nose up

# ---------------------------------------------------------------- 3 propulsion
VN = 11.1; TS, IS, VS = 2.1*g, 12.0, 16.0              # [S] one thruster at 16 V
GUARD = .85                                           # [A] loss in two printed guards
T1 = lambda d, V=VN: TS*(V/VS)**2*d**2*GUARD; I1 = lambda d, V=VN: IS*(V/VS)**2*d**3          # d = speed fraction; thrust ~ n2, power ~ n3 at the same pack voltage
Tf = T1(1.); N0 = net_dry/1000*g; Nw = net_wet/1000*g
cap_T = lambda f, lim: max(t for t in np.linspace(0, 2*Tf, 2000) if not np.isnan(f(t)) and f(t) <= lim)
v15, s15 = cap_T(lambda t: heave(t, N0), 15), cap_T(surge, 15)
CD, CDT = 1.0, 1.2; LT = 5.0                          # [A] bluff body, cable normal to the flow, 5 m of cable in the stream
def speed(T, lt): return np.sqrt(T/(.5*RHO*(CD*Af/1e4+CDT*.0076*lt)))
fc = CDT*.0076*LT/2/(CD*Af/1e4+CDT*.0076*LT/2); s15c = cap_T(lambda t: surge(t, fc), 15)      # half of the cable drag pulls on the sub, half on the helper
def vheave(T): return np.sqrt(max(T-N0, 0)/(.5*RHO*1.2*Ap/1e4))
out['propulsion'] = dict(thrust_each_full_N=Tf, thrust_pair_N=2*Tf, frontal_cm2=Af, frontal_centroid_z=cf[1], plan_cm2=Ap, plan_centroid_x=cp[0], heave_arm_mm=arm, heave_moment_full_Nmm=2*Tf*arm,
    hover_pitch_dry_deg=heave(N0, N0), hover_pitch_wet_deg=heave(Nw, Nw), vertical_cap_N=v15, vertical_cap_speed_fraction=np.sqrt(v15/(2*Tf)), surge_cap_N=s15, surge_cap_speed_fraction=min(1, np.sqrt(s15/(2*Tf))),
    speed_full_no_cable=speed(2*Tf, 0), speed_cap_no_cable=speed(s15, 0), cable_share_at_sub=fc, surge_cap_cable_N=s15c, speed_cap_cable=speed(s15c, LT/2), tether_pull_15deg_N=W*BG*np.sin(np.radians(15))/ZT, tether_pull_tip_N=W*BG/ZT, descent_at_cap=vheave(v15),
    shaft_1x_Hz_full=500*VN*.8/60, shaft_tau_MPa_4mm=16*(IS*(VN/VS)**2*VN*.8/(2*np.pi*500*VN*.8/60))*1e3/(np.pi*4**3), shaft_tau_30A_MPa_4mm=16*(9.549/500*30)*1e3/(np.pi*4**3))
fig, ax = plt.subplots(1, 2, figsize=(9.6, 3.9)); th = np.linspace(0, 90, 181)
ax[0].plot(th, W*BG*np.sin(np.radians(th)), color=BL, lw=2.2, label='righting moment'); ax[0].axhline(2*Tf*arm, color=RD, ls='--', label='both vertical thrusters, full'); ax[0].axhline(v15*arm, color=GN, ls='--', label='vertical thrust limited')
ax[0].set(xlabel='pitch angle, °', ylabel='moment, N·mm', title='Full vertical thrust can tip the sub'); ax[0].legend(frameon=False, fontsize=8, loc='lower right')
t = np.linspace(0, 2*Tf, 400); ax[1].plot(t, [heave(x, N0) for x in t], color=OR, lw=2.2, label='diving: nose down'); ax[1].plot(t, [surge(x) for x in t], color=BL, lw=2.2, label='ahead, slack tether: nose up'); ax[1].plot(t, [surge(x, fc) for x in t], color=RD, lw=2.2, label='ahead, 5 m of tether across the flow'); ax[1].axhline(15, color=GN, ls='--', lw=1); ax[1].text(2*Tf*.99, 10.5, '15° limit', ha='right', color=GN, fontsize=9)
ax[1].set(xlabel='thrust of the pair, N', ylabel='steady pitch, °', ylim=(0, 90), title='Pitch angle against thrust'); ax[1].set_ylim(0, 115); ax[1].set_yticks(range(0, 91, 15)); ax[1].legend(frameon=False, fontsize=8, loc='upper left')
fig.tight_layout(); fig.savefig(R+'/docs/analysis_stability.png'); plt.close(fig)

# ---------------------------------------------------------------- 4 electrical
RP = 3*.026/2+.020                                     # ohm: [A] 26 mOhm a cell with ageing, 3S2P, plus 20 mOhm of nickel, board, fuse and wire
HOT = dict(pi=2.6, eth=.45, cam=.7, esp=.6, sos=.1); BE = .80   # W [A] at 5 V, and buck efficiency
hotel = sum(HOT.values())/BE; E_use = 3*3.6*2*3.0*.8     # Wh, 80 % of 6 Ah
i4 = lambda d, V=VN: 4*I1(d, V)
F1 = 15.0; IBUD = 12.0; dcap4 = (IBUD/i4(1))**(1/3); dcap4f = (IBUD/i4(1, 12.6))**(1/3)
PROF = {'idle, computers only': (0, 0), 'slow search': (.5, .35), 'cruise': (.7, .45), 'at the 12 A limit': (dcap4, dcap4)}
run = {}
for n, (dh, dv) in PROF.items(): I = 2*I1(dh)+2*I1(dv)+hotel/VN; run[n] = dict(amps=I, minutes=E_use/(I*VN)*60, sag_V=I*RP)
rt, ct = .134, 52e-12; LTE = 10.                        # ohm/m 26 AWG, F/m [A], m
out['electrical'] = dict(hotel_W=hotel, pack_Wh_usable=E_use, pack_ohm=RP, one_full_A=I1(1), four_full_nominal_A=i4(1), four_full_charged_A=i4(1, 12.6), sag_four_full_V=i4(1)*RP, cap4_nominal=dcap4, cap4_charged=dcap4f, profiles=run,
    stall_est_A=[VN/(r+RP) for r in (.4, .15)], tether=dict(loop_ohm=2*rt*LTE, cap_nF=ct*LTE*1e9, tau_us=(470+50)*ct*LTE*1e6, bit_us_57600=1e6/57600, tau_pct_of_bit=100*(470+50)*ct*LTE*57600, eth_dB_10m=.26*LTE, eth_budget_dB=24.0, max_m_serial=.1/57600/((470+50)*ct)))
fig, ax = plt.subplots(1, 2, figsize=(9.6, 3.9)); d = np.linspace(0, 1, 200)
for V, c in ((12.6, RD), (11.1, OR)): ax[0].plot(d*100, i4(d, V)+hotel/V, color=c, lw=2.2, label='four thrusters, %.1f V pack'%V)
ax[0].plot(d*100, 2*I1(d)+hotel/VN, color=BL, lw=2.2, label='two thrusters, 11.1 V pack'); ax[0].axhline(15, color=GY, ls='--'); ax[0].text(1, 15.4, 'F1 fuse, 15 A', color=GY, fontsize=9); ax[0].axhline(20, color='k', ls='--'); ax[0].text(1, 20.4, 'protection board, 20 A', fontsize=9)
ax[0].set(xlabel='motor speed, % of full', ylabel='pack current, A', title='All four at full power is over the fuse'); ax[0].set_ylim(0, 42); ax[0].legend(frameon=False, fontsize=8, loc='upper left')
b = ax[1].barh(list(run), [r['minutes'] for r in run.values()], color=[GN, BL, BL, OR]); ax[1].set_xscale('log'); ax[1].set_xlim(8, 2500); ax[1].grid(axis='y', visible=False)
for i, r in enumerate(run.values()): ax[1].text(r['minutes']*1.08, i, '%.0f min, %.1f A'%(r['minutes'], r['amps']), va='center', fontsize=9)
ax[1].set(xlabel='minutes, 80 % of the pack (log scale)', title='Run time'); fig.tight_layout(); fig.savefig(R+'/docs/analysis_power.png'); plt.close(fig)

# ---------------------------------------------------------------- 5 thermal, two nodes: internals+air, and battery
A_t = np.pi*.0889*.240; A_e = 2*np.pi*.0445**2; cov = .154/.240*.40      # the foam saddle covers the top 40 % of the tube over 154 mm
A = A_t*(1-cov)+A_e; HI = 9.0; KW = .19/.00635                          # W/m2K inside, convection plus radiation [A]; acrylic wall
U = lambda ho: 1/(1/HI+1/KW+1/ho); UA = {'water': A*U(300.), 'air': A*U(9.)}
CE, CB, GB = .097*1150+.178*900+.103*900+.1*1400, .325*950, .055*9                           # J/K inside prints, boards, end metal, inner tube wall; cells; W/K battery to hull air
def sim(I, amb, T0, med, mins, sun=0.):
    qe = hotel+.045*max(I-hotel/VN, 0)*VN+sun; qb = I*I*3*.026/2; dt = 5.; T = np.array([T0, T0], float); o = [T.copy()]
    for _ in range(int(mins*60/dt)):
        f = GB*(T[1]-T[0]); T = T+dt*np.array([(qe+f-UA[med]*(T[0]-amb))/CE, (qb-f)/CB]); o.append(T.copy())
    return np.array(o), qe+qb
steady = lambda qt, amb, med: amb+qt/UA[med]
i0 = hotel/VN; SUN = .0889*.240*800*.5                                   # W [A] half of 800 W/m2 on the tube's side view turns to heat inside
cr = run['cruise']; mx = run['at the 12 A limit']
S = {'water 25 °C, idle': (i0, 25, 25, 'water', 120, 0), 'water 25 °C, cruise': (cr['amps'], 25, 25, 'water', min(120, cr['minutes']), 0), 'water 25 °C, 12 A limit': (mx['amps'], 25, 25, 'water', mx['minutes'], 0),
     'bench 25 °C, idle, shade': (i0, 25, 25, 'air', 120, 0), 'bench 30 °C, idle, in the sun': (i0, 30, 30, 'air', 120, SUN)}
th = {}; fig, ax = plt.subplots(figsize=(8, 4.1))
for (n, a), c in zip(S.items(), (GN, BL, OR, GY, RD)):
    o, qt = sim(*a); t = np.arange(len(o))*5/60; ax.plot(t, o[:, 0], color=c, lw=2.2, label=n); hit = np.where(o[:, 0] >= 50)[0]
    th[n] = dict(heat_W=qt, end_min=float(t[-1]), air_end=o[-1, 0], cell_end=o[-1, 1], steady=steady(qt, a[1], a[3]), minutes_to_50=float(t[hit[0]]) if len(hit) else None)
ax.axhline(55, color='k', ls='--', lw=1); ax.text(119, 55.8, 'PLA starts to soften, about 55 °C', fontsize=9, ha='right'); ax.axhline(50, color=RD, ls=':', lw=1); ax.text(119, 50.8, 'firmware stops the thrusters, 50 °C', fontsize=9, color=RD, ha='right')
ax.set(xlabel='minutes with the hull closed', ylabel='average inside temperature, °C', xlim=(0, 120), ylim=(20, 108)); ax.set_title('Water cools the hull; sun on the bench does not', loc='left', weight='bold'); ax.legend(frameon=False, fontsize=8, loc='upper left', ncol=2); fig.tight_layout(); fig.savefig(R+'/docs/analysis_thermal.png'); plt.close(fig)
out['thermal'] = dict(UA_W_per_K=UA, sun_W=SUN, cases=th)

# ---------------------------------------------------------------- 6 side plate, results of side_plate_fea.py
sp = {}
for s in ('5', '4'):
    f = H+'/side_plate_fea_%smm.json'%s
    if os.path.exists(f): sp[s] = json.load(open(f))
out['side_plate'] = sp
json.dump(out, open(H+'/engineering_analysis.json', 'w'), indent=1, default=float)
if __name__ == '__main__': print(json.dumps(out, indent=1, default=lambda x: float(x)))
