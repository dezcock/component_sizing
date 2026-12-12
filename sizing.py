"""Week 3 component sizing for the published 74 N design point.

Every flow area is found from continuity: A = mdot / (rho * V), with
rho = p / (R T) at each station and V set by a chosen Mach number.
Assumed values are marked. Outputs are saved to sizing.json.
"""
import json, math, copy
import engine_verify as ev

S = copy.deepcopy(ev.SPEC)
S.update(r=2.7, Tt3=1100.0, mdot=0.155, eta_c=0.79, eta_t=0.80, dp=0.05)
AMB = dict(M0=0.0, T0=288.15, p0=101.325)
x = ev.cycle(S["r"], **AMB, s=S)

R_a, g, cp = S["R"], S["g"], S["cp"]          # air
R_g = S["cpg"] * 1000 * (S["gg"] - 1) / S["gg"]  # hot gas, J/(kg K)
gg, cpg = S["gg"], S["cpg"]

def static(Tt, pt, M, gam, Rg):
    """Static T and p from total values and Mach number."""
    T = Tt / (1 + (gam - 1) / 2 * M * M)
    p = pt / (1 + (gam - 1) / 2 * M * M) ** (gam / (gam - 1))
    return T, p

def area_from_mach(mdot, Tt, pt, M, gam, Rg):
    T, p = static(Tt, pt, M, gam, Rg)
    rho = p * 1000 / (Rg * T)
    V = M * math.sqrt(gam * Rg * T)
    return mdot / (rho * V), T, p, rho, V

def annulus(A, hub_ratio):
    rt = math.sqrt(A / (math.pi * (1 - hub_ratio ** 2)))
    return rt, hub_ratio * rt

stations = {}
# Station 2: compressor inlet, axial Mach 0.45 (assumed: typical compressor face Mach)
mdot_a = S["mdot"]
A2, T2s, p2s, rho2, V2 = area_from_mach(mdot_a, x["Tt0"], x["pt2"], 0.45, g, R_a)
stations["2"] = dict(Tt=x["Tt0"], pt=x["pt2"], M=0.45, A=A2, T=T2s, p=p2s, rho=rho2, V=V2, gas="air")
# Station C: compressor exit, axial Mach 0.30 (assumed)
mdot_c = mdot_a
A_C, TCs, pCs, rhoC, VC = area_from_mach(mdot_c, x["Tt2"], x["pt2"] * S["r"], 0.30, g, R_a)
stations["C"] = dict(Tt=x["Tt2"], pt=x["pt2"] * S["r"], M=0.30, A=A_C, T=TCs, p=pCs, rho=rhoC, V=VC, gas="air")
# Station 3: combustor exit / turbine inlet, hot gas, axial Mach 0.20 (assumed)
mdot_g = mdot_a * (1 + x["f"])
A3, T3s, p3s, rho3, V3 = area_from_mach(mdot_g, S["Tt3"], x["pt3"], 0.20, gg, R_g)
stations["3"] = dict(Tt=S["Tt3"], pt=x["pt3"], M=0.20, A=A3, T=T3s, p=p3s, rho=rho3, V=V3, gas="hot")
# Station 4: turbine exit, axial Mach 0.35 (assumed)
A4, T4s, p4s, rho4, V4 = area_from_mach(mdot_g, x["Tt4"], x["pt4"], 0.35, gg, R_g)
stations["4"] = dict(Tt=x["Tt4"], pt=x["pt4"], M=0.35, A=A4, T=T4s, p=p4s, rho=rho4, V=V4, gas="hot")

# Nozzle exit (unchoked): exit static pressure = ambient, Mach from energy balance
Ve = x["Ve"]
Te_s = x["Tt4"] - Ve * Ve / (2 * cpg * 1000)
rho_e = AMB["p0"] * 1000 / (R_g * Te_s)
Ae = mdot_g / (rho_e * Ve)
Me = Ve / math.sqrt(gg * R_g * Te_s)
stations["e"] = dict(Tt=x["Tt4"], pt=x["pt4"], M=Me, A=Ae, T=Te_s, p=AMB["p0"], rho=rho_e, V=Ve, gas="hot")

# Combustor: reference velocity and residence time (both assumed)
#   reference velocity 25 m/s (typical combustor inlet range 15 to 30 m/s)
#   residence time 4 ms (commonly quoted range for small combustors)
V_ref = 25.0
tau = 0.004
A_comb = mdot_a / (rhoC * V_ref)                 # cross-section from reference velocity
rho_mean = 0.5 * (stations["C"]["rho"] + stations["3"]["rho"])
V_comb = mdot_a * tau / rho_mean                 # volume from residence time
L_comb = V_comb / A_comb
hub_comb = 0.60                                  # assumed hub/tip ratio of combustor annulus
rt_comb, rh_comb = annulus(A_comb, hub_comb)
A_ann_comb = A_comb

# Geometry from annulus area: hub-to-tip ratio 0.40 at compressor face (assumed)
geo = {}
for k in ["2", "C", "3", "4"]:
    hr = {"2": 0.40, "C": 0.45, "3": 0.50, "4": 0.55}[k]   # assumed hub/tip ratios
    rt, rh = annulus(stations[k]["A"], hr)
    geo[k] = dict(rt=rt, rh=rh, hub_ratio=hr, blade_height=rt - rh, D_tip=2 * rt, D_hub=2 * rh)
# Nozzle exit: circular, diameter from area
geo["e"] = dict(D_exit=2 * math.sqrt(Ae / math.pi))

out = dict(
    cycle=dict(F_N=x["F"]*1000, TSFC=x["TSFC"], f=x["f"], Wc=x["Wc"], Tt2=x["Tt2"], Tt4=x["Tt4"],
               pt2=x["pt2"], pt3=x["pt3"], pt4=x["pt4"], Ve=x["Ve"]),
    mdot_air=mdot_a, mdot_gas=mdot_g,
    stations=stations, geometry=geo,
    combustor=dict(tau_s=tau, V_ref_mps=V_ref, volume_m3=V_comb, area_m2=A_comb, length_m=L_comb, rt_m=rt_comb, rh_m=rh_comb, hub_ratio=hub_comb),
    assumed_mach={"2": 0.45, "C": 0.30, "3": 0.20, "4": 0.35},
    assumed_hub_ratio={"2": 0.40, "C": 0.45, "3": 0.50, "4": 0.55},
)
json.dump(out, open("sizing.json", "w"), indent=1)
if __name__ == "__main__":
    for k in ["2", "C", "3", "4", "e"]:
        s_ = stations[k]
        print(f"station {k:>2}: T={s_['T']:7.1f} K  p={s_['p']:7.2f} kPa  rho={s_['rho']:.4f} kg/m3  V={s_['V']:7.1f} m/s  M={s_['M']:.3f}  A={s_['A']*1e4:9.2f} cm2")
    print("geometry:", {k:{a:round(b*1000,1) for a,b in v.items() if a not in ('hub_ratio',)} for k,v in geo.items() if k!='e'}, "(mm)")
    print(f"nozzle exit diameter: {geo['e']['D_exit']*1000:.1f} mm")
    print(f"combustor: volume {V_comb*1e3:.2f} L, area {A_comb*1e4:.1f} cm2, length {L_comb*1000:.1f} mm, outer diameter {2*rt_comb*1000:.1f} mm")
