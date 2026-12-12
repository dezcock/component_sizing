"""Write the CSV files behind every graph (editable) into data/."""
import json, csv, os, copy
import engine_verify as ev
os.makedirs("data", exist_ok=True)
Z=json.load(open("sizing.json")); A=json.load(open("analysis.json")); G=json.load(open("geometry.json")); MS=json.load(open("machsens.json"))
st=Z["stations"]; geo=Z["geometry"]
with open("data/station_results.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["station","total_T_K","total_p_kPa","static_T_K","static_p_kPa","density_kg_m3","velocity_m_s","mach","area_cm2"])
    for k in ["2","C","3","4","e"]:
        s=st[k]; w.writerow([k,round(s["Tt"],2),round(s["pt"],3),round(s["T"],2),round(s["p"],3),round(s["rho"],5),round(s["V"],2),round(s["M"],4),round(s["A"]*1e4,4)])
with open("data/geometry_radii.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["station","tip_radius_mm","hub_radius_mm","tip_diameter_mm","hub_diameter_mm","hub_to_tip"])
    for k in ["2","C","3","4"]:
        g=geo[k]; w.writerow([k,round(g["rt"]*1000,3),round(g["rh"]*1000,3),round(g["D_tip"]*1000,3),round(g["D_hub"]*1000,3),g["hub_ratio"]])
    w.writerow(["e (exit diameter)","","","",round(geo["e"]["D_exit"]*1000,3),""])
with open("data/error_budget.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["input_and_uncertainty","effect_on_thrust_N","effect_on_SFC_kg_daN_h"])
    for b in A["budget"]: w.writerow([b["label"],round(b["dF_N"],4),round(b["dSFC"],5)])
    w.writerow(["combined_RSS",round(A["rss_F"],4),round(A["rss_SFC"],5)])
c=A["comparison"]
with open("data/comparison.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["quantity","model","published","difference_percent"])
    w.writerow(["net_thrust_N",round(c["model_F"],3),c["pub_F"],round(c["dev_F"],3)])
    w.writerow(["SFC_kg_daN_h",round(c["model_SFC"],4),c["pub_SFC"],round(c["dev_SFC"],3)])
    w.writerow(["exhaust_T_K",round(c["model_T"],2),c["pub_T"],round(c["dev_T"],3)])
with open("data/mach_sensitivity.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["case","area_change_percent"])
    for name,v in MS: w.writerow([name,round(v,3)])
with open("data/combustor_design_sweep.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["reference_velocity_m_s","residence_time_ms","combustor_length_mm"])
    rho_mean=0.5*(st["C"]["rho"]+st["3"]["rho"]); rhoC=st["C"]["rho"]; mdot=Z["mdot_air"]
    for tau in [0.002,0.004,0.006,0.010]:
        for v in [15,20,25,30]:
            w.writerow([v,tau*1000,round((mdot*tau/rho_mean)/(mdot/(rhoC*v))*1000,2)])
S=copy.deepcopy(ev.SPEC); S.update(r=2.7,Tt3=1100.0,mdot=0.155,eta_c=0.79,eta_t=0.80,dp=0.05)
with open("data/pressure_ratio_sweep.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["pressure_ratio","thrust_N_static","SFC_kg_daN_h"])
    for r in [round(2.0+0.1*i,2) for i in range(21)]:
        x=ev.cycle(r,0.0,288.15,101.325,s=S); w.writerow([r,round(x["F"]*1000,3),round(x["TSFC"]*10,4)])
print("data written")
