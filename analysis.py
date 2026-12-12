"""Week 3 analysis: independent check, error budget, comparison with published data."""
import json, math, copy
import engine_verify as ev
S0 = copy.deepcopy(ev.SPEC)
S0.update(r=2.7, Tt3=1100.0, mdot=0.155, eta_c=0.79, eta_t=0.80, dp=0.05)
AMB = dict(M0=0.0, T0=288.15, p0=101.325)
PUB_F, PUB_SFC, PUB_T = 74.0, 1.45, 998.0

base = ev.cycle(S0["r"], **AMB, s=S0)
F0 = base["F"] * 1000; SFC0 = base["TSFC"] * 10; T40 = base["Tt4"]

# 1. Independent check: ideal (loss-free) cycle, same pressure ratio and turbine temperature
ideal_s = dict(S0, eta_c=1.0, eta_t=1.0, eta_n=1.0, eta_m=1.0, eta_b=1.0, dp=0.0, inlet_rec=1.0)
ideal = ev.cycle(S0["r"], **AMB, s=ideal_s)
Fi = ideal["F"] * 1000; SFCi = ideal["TSFC"] * 10
# Closed-form ideal check (Brayton, no losses): net work and thrust from energy balance
g, cp = 1.4, 1.005
T0 = AMB["T0"]
Tt2i = T0 * S0["r"] ** ((g - 1) / g)
Wci = cp * (Tt2i - T0)
closed_Tt4 = S0["Tt3"] - Wci / (1.0 * 1.15)  # (1+f) ignored in closed form, shown as a simplification
ideal_check = dict(
    model_F_N=Fi, model_Tt4=ideal["Tt4"], model_Tt2=ideal["Tt2"],
    closed_form_Tt2=Tt2i, closed_form_Wc=Wci,
    closed_form_eff=1 - S0["r"] ** (-(g - 1) / g),
)
loss_effect = dict(ideal_F_N=Fi, real_F_N=F0, loss_N=Fi - F0, loss_pct=100 * (Fi - F0) / Fi)

# 2. Error budget: each input with a realistic measurement or assumption uncertainty
budget_inputs = [
    ("Air mass flow (±1 %)", "mdot", 0.01, "rel"),
    ("Turbine entry temperature (±10 K)", "Tt3", 10.0, "abs"),
    ("Compressor efficiency (±0.02)", "eta_c", 0.02, "abs"),
    ("Turbine efficiency (±0.02)", "eta_t", 0.02, "abs"),
    ("Nozzle coefficient (±0.02)", "eta_n", 0.02, "abs"),
    ("Combustor pressure loss (±0.01)", "dp", 0.01, "abs"),
    ("Mechanical efficiency (±0.01)", "eta_m", 0.01, "abs"),
    ("Inlet pressure recovery (±0.01)", "inlet_rec", 0.01, "abs"),
    ("Combustion efficiency (±0.01)", "eta_b", 0.01, "abs"),
    ("Fuel heating value (±1 %)", "LHV", 0.01, "rel"),
]
budget = []
for label, key, d, kind in budget_inputs:
    v0 = S0[key]
    dv = v0 * d if kind == "rel" else d
    up = ev.cycle(S0["r"], **AMB, s=dict(S0, **{key: v0 + dv}))
    dn = ev.cycle(S0["r"], **AMB, s=dict(S0, **{key: v0 - dv}))
    dF = max(abs(up["F"] * 1000 - F0), abs(dn["F"] * 1000 - F0))
    dS = max(abs(up["TSFC"] * 10 - SFC0), abs(dn["TSFC"] * 10 - SFC0))
    budget.append(dict(label=label, key=key, dF_N=dF, dSFC=dS))
rss_F = math.sqrt(sum(b["dF_N"] ** 2 for b in budget))
rss_S = math.sqrt(sum(b["dSFC"] ** 2 for b in budget))

# 3. Comparison with published data
comp = dict(
    model_F=F0, pub_F=PUB_F, dev_F=100 * (F0 - PUB_F) / PUB_F,
    model_SFC=SFC0, pub_SFC=PUB_SFC, dev_SFC=100 * (SFC0 - PUB_SFC) / PUB_SFC,
    model_T=T40, pub_T=PUB_T, dev_T=100 * (T40 - PUB_T) / PUB_T,
    within_F_uncert=abs(F0 - PUB_F) <= rss_F,
    within_SFC_uncert=abs(SFC0 - PUB_SFC) <= rss_S,
    within_T_uncert=abs(T40 - PUB_T) <= 10.0,
)
# 4. Robustness: published thrust inside the propagated band?
out = dict(F0=F0, SFC0=SFC0, T40=T40, ideal=ideal_check, loss=loss_effect,
           budget=budget, rss_F=rss_F, rss_SFC=rss_S, comparison=comp)
json.dump(out, open("analysis.json", "w"), indent=1)
if __name__ == "__main__":
    print(f"model F={F0:.2f} N, SFC={SFC0:.4f}, Tt4={T40:.1f} K")
    print(f"ideal (no losses) F={Fi:.2f} N, loss from real cycle = {loss_effect['loss_N']:.2f} N ({loss_effect['loss_pct']:.1f} %)")
    print(f"ideal closed-form Tt2={Tt2i:.1f} K (model {ideal['Tt2']:.1f}), ideal efficiency {ideal_check['closed_form_eff']:.4f}")
    for b in budget: print(f"  {b['label']:36s} dF=±{b['dF_N']:.3f} N   dSFC=±{b['dSFC']:.4f}")
    print(f"RSS thrust uncertainty ±{rss_F:.2f} N ({100*rss_F/F0:.1f} %), SFC ±{rss_S:.4f} ({100*rss_S/SFC0:.1f} %)")
    print("comparison:", {k:(round(v,3) if isinstance(v,float) else v) for k,v in comp.items()})
