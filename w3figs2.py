import json, math, copy, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
import engine_verify as ev
import geometry as GEO
Z=json.load(open("sizing.json")); A=json.load(open("analysis.json")); G=json.load(open("geometry.json"))
st=Z["stations"]; geo=Z["geometry"]; comb=Z["combustor"]; L=G["layout"]
NAVY="#1F4E79"; BLUE="#2E75B6"; ORANGE="#C55A11"; AMBER="#F4A259"; STEEL="#9DC3E6"; GREY="#7F7F7F"; INK="#1B1F24"
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,"axes.edgecolor":"#9AA4B2","axes.labelcolor":INK,"xtick.color":"#5A6470","ytick.color":"#5A6470"})
def sp(ax):
    for s in ("top","right"): ax.spines[s].set_visible(False)
    ax.grid(alpha=.25,color="#D7DDE6")
ks=["2","C","3","4","e"]; labs=["2\ninlet","C\ncompressor exit","3\nturbine inlet","4\nturbine exit","e\nnozzle exit"]

# W1. mass flow continuity check at each station
mdots=[]
for k in ks:
    s=st[k]; gas = Z["mdot_air"] if k in ("2","C") else Z["mdot_gas"]
    mdots.append(s["rho"]*s["V"]*s["A"])  # rho*V*A in kg/s, from the station values
fig,ax=plt.subplots(figsize=(8,3.6),dpi=220)
ax.bar(labs,mdots,color=[NAVY,BLUE,ORANGE,AMBER,STEEL],width=0.55)
ax.axhline(Z["mdot_air"],color=GREY,ls="--",lw=1); ax.text(-0.4,Z["mdot_air"]-0.0035,"0.155 kg/s air",fontsize=8,color=GREY,ha="left")
ax.axhline(Z["mdot_gas"],color=GREY,ls=":",lw=1); ax.text(-0.4,Z["mdot_gas"]+0.0015,f"{Z['mdot_gas']:.4f} kg/s hot gas",fontsize=8,color=GREY,ha="left")
ax.set_ylim(0.14,0.17); ax.set_ylabel("ρ × V × A (kg/s)")
ax.set_title("Mass flow check: the same flow passes every station",fontweight="bold",loc="left",color=INK); sp(ax)
fig.tight_layout(); fig.savefig("w3b_continuity.png"); plt.close(fig)

# W2. total and static temperature through the stations
Tt=[st[k]["Tt"] for k in ks]; T=[st[k]["T"] for k in ks]
fig,ax=plt.subplots(figsize=(8,3.6),dpi=220); x=np.arange(len(ks)); w=0.36
ax.bar(x-w/2,Tt,w,color=NAVY,label="Total temperature"); ax.bar(x+w/2,T,w,color=STEEL,label="Static temperature")
for i in range(len(ks)): ax.text(x[i]-w/2,Tt[i]+15,f"{Tt[i]:.0f}",ha="center",fontsize=8); ax.text(x[i]+w/2,T[i]+15,f"{T[i]:.0f}",ha="center",fontsize=8)
ax.set_xticks(x); ax.set_xticklabels(labs); ax.set_ylabel("Temperature (K)"); ax.legend(frameon=False,fontsize=8.5,loc="upper left")
ax.set_ylim(0,1300); ax.set_title("Total and static temperature at each station",fontweight="bold",loc="left",color=INK); sp(ax)
fig.tight_layout(); fig.savefig("w3b_temperatures.png"); plt.close(fig)

# W3. total and static pressure through the stations
pt=[st[k]["pt"] for k in ks]; p=[st[k]["p"] for k in ks]
fig,ax=plt.subplots(figsize=(8,3.6),dpi=220)
ax.plot(labs,pt,"o-",color=NAVY,lw=2.2,ms=7,label="Total pressure")
ax.plot(labs,p,"s--",color=ORANGE,lw=2,ms=6,label="Static pressure")
for i in range(len(ks)): ax.annotate(f"{pt[i]:.0f}",(labs[i],pt[i]),xytext=(0,8),textcoords="offset points",ha="center",fontsize=8,color=NAVY)
ax.set_ylabel("Pressure (kPa)"); ax.legend(frameon=False,fontsize=8.5); ax.set_ylim(0,320)
ax.set_title("Pressure at each station",fontweight="bold",loc="left",color=INK); sp(ax)
fig.tight_layout(); fig.savefig("w3b_pressures.png"); plt.close(fig)

# W4. density along the path
rho=[st[k]["rho"] for k in ks]
fig,ax=plt.subplots(figsize=(8,3.4),dpi=220)
ax.bar(labs,rho,color=[NAVY,BLUE,ORANGE,AMBER,STEEL],width=0.55)
for i,v_ in enumerate(rho): ax.text(i,v_+0.05,f"{v_:.3f}",ha="center",fontsize=9)
ax.set_ylabel("Density (kg/m³)"); ax.set_ylim(0,2.6)
ax.set_title("Density at each station (ideal gas law, ρ = p / RT)",fontweight="bold",loc="left",color=INK); sp(ax)
fig.tight_layout(); fig.savefig("w3b_density.png"); plt.close(fig)

# W5. blade heights along the compressor and turbine (from the geometry profile)
o=GEO.profile_outer(); h=GEO.profile_hub()
H=(o[:,1]-h[:,1])*2
fig,ax=plt.subplots(figsize=(8.5,3.6),dpi=220)
ax.plot(o[:,0],H,color=NAVY,lw=2.2,label="Annulus height (blade span)")
for name,(a,b) in L.items(): ax.axvspan(a,b,color=["#F3F6FA","#E8EEF5","#FDF1E7","#F3F6FA","#FDF1E7","#E8EEF5"][list(L).index(name)],zorder=0); ax.text((a+b)/2,max(H)*1.05,name,ha="center",fontsize=8,color=INK)
ax.set_xlabel("Axial position (mm)"); ax.set_ylabel("Annulus height (mm)"); ax.set_ylim(0,max(H)*1.15)
ax.set_title("Annulus (blade span) height along the engine",fontweight="bold",loc="left",color=INK); sp(ax)
fig.tight_layout(); fig.savefig("w3b_annulus.png"); plt.close(fig)

# W6. blade pitch: spacing between blades at each row
rows=[("Compressor row 1",geo["2"]["rt"]*1000,geo["2"]["rh"]*1000,16),("Compressor row 3",0.5*(geo["2"]["rt"]+geo["C"]["rt"])*1000,0.5*(geo["2"]["rh"]+geo["C"]["rh"])*1000,16),
      ("Compressor row 5",geo["C"]["rt"]*1000,geo["C"]["rh"]*1000,16),("Turbine row 1",geo["3"]["rt"]*1000,geo["3"]["rh"]*1000,24),("Turbine row 3",geo["4"]["rt"]*1000,geo["4"]["rh"]*1000,24)]
pitch=[]; span=[]; names=[]
for nme,rt,rh,n in rows:
    rm=0.5*(rt+rh); pitch.append(2*math.pi*rm/n); span.append(rt-rh); names.append(nme)
fig,ax=plt.subplots(figsize=(8.5,3.6),dpi=220); x=np.arange(len(names)); w=0.36
ax.bar(x-w/2,pitch,w,color=NAVY,label="Pitch at mid-span (mm)")
ax.bar(x+w/2,span,w,color=ORANGE,label="Blade height (mm)")
for i in range(len(names)): ax.text(x[i]-w/2,pitch[i]+0.3,f"{pitch[i]:.1f}",ha="center",fontsize=8); ax.text(x[i]+w/2,span[i]+0.3,f"{span[i]:.1f}",ha="center",fontsize=8)
ax.set_xticks(x); ax.set_xticklabels(names,fontsize=8.5); ax.set_ylabel("mm"); ax.legend(frameon=False,fontsize=8.5)
ax.set_title("Blade pitch and height by row",fontweight="bold",loc="left",color=INK); sp(ax)
fig.tight_layout(); fig.savefig("w3b_blades.png"); plt.close(fig)

# W7. thrust loss waterfall: each loss switched on alone (from the model)
S=copy.deepcopy(ev.SPEC); S.update(r=2.7,Tt3=1100.0,mdot=0.155,eta_c=0.79,eta_t=0.80,dp=0.05)
AMB=dict(M0=0.0,T0=288.15,p0=101.325)
ideal=dict(S, eta_c=1.0, eta_t=1.0, eta_n=1.0, eta_m=1.0, eta_b=1.0, dp=0.0, inlet_rec=1.0)
F_id=ev.cycle(2.7,**AMB,s=ideal)["F"]*1000
steps=[("Compressor efficiency 0.79",dict(eta_c=0.79)),("Turbine efficiency 0.80",dict(eta_t=0.80)),
       ("Combustor pressure loss 5 %",dict(dp=0.05)),("Nozzle coefficient 0.97",dict(eta_n=0.97)),
       ("Mechanical efficiency 0.99",dict(eta_m=0.99)),("Inlet recovery 0.98",dict(inlet_rec=0.98)),("Combustion efficiency 0.99",dict(eta_b=0.99))]
cur=dict(ideal); vals=[F_id]; labs2=["Ideal"]; deltas=[]
prev=F_id
for lab,ch in steps:
    cur=dict(cur,**ch); F=ev.cycle(2.7,**AMB,s=cur)["F"]*1000
    deltas.append((lab,F-prev)); prev=F
F_final=prev
fig,ax=plt.subplots(figsize=(9,4),dpi=220)
xpos=0; ax.bar(xpos,F_id,color=GREY,width=0.6); ax.text(xpos,F_id+1,f"{F_id:.1f}",ha="center",fontsize=9)
run=F_id
for i,(lab,d_) in enumerate(deltas):
    xpos=i+1; bottom=run+d_ if d_<0 else run
    ax.bar(xpos,abs(d_),bottom=min(run,run+d_),color=ORANGE if d_<0 else BLUE,width=0.6)
    ax.text(xpos,max(run,run+d_)+0.8,f"{d_:+.2f}",ha="center",fontsize=8)
    run=run+d_
xpos=len(deltas)+1; ax.bar(xpos,F_final,color=NAVY,width=0.6); ax.text(xpos,F_final+1,f"{F_final:.2f}",ha="center",fontsize=9)
ax.set_xticks(range(len(deltas)+2)); short=["Compressor","Turbine","Combustor\nloss","Nozzle","Mechanical","Inlet\nrecovery","Combustion"]
ax.set_xticklabels(["Ideal"]+short+["Real"],fontsize=7.5)
ax.set_ylabel("Net thrust (N)"); ax.set_ylim(0,110)
ax.set_title("Thrust waterfall: each loss added in turn",fontweight="bold",loc="left",color=INK); sp(ax)
fig.tight_layout(); fig.savefig("w3b_waterfall.png"); plt.close(fig)
json.dump(dict(F_id=F_id,F_final=F_final,deltas=deltas),open("waterfall.json","w"),indent=1)

# W8. error budget share (squared contributions)
bud=A["budget"]; sq=[b["dF_N"]**2 for b in bud]; tot=sum(sq)
fig,ax=plt.subplots(figsize=(7,4.4),dpi=220)
order=np.argsort(sq)[::-1]
labels_=[bud[i]["label"].split(" (")[0] for i in order]; shares=[100*sq[i]/tot for i in order]
ax.barh(labels_[::-1],shares[::-1],color=NAVY)
for i,v_ in enumerate(shares[::-1]): ax.text(v_+0.5,i,f"{v_:.1f} %",va="center",fontsize=8.5)
ax.set_xlabel("Share of the total error variance (%)")
ax.set_title("Which uncertainty matters most (share of variance)",fontweight="bold",loc="left",color=INK); ax.tick_params(axis="y",labelsize=8.5); sp(ax)
fig.tight_layout(); fig.savefig("w3b_share.png"); plt.close(fig)

# W9. design-check scorecard (pass / margin)
cont_ok=all(abs(st[k]["rho"]*st[k]["V"]*st[k]["A"]-(Z["mdot_air"] if k in ("2","C") else Z["mdot_gas"]))<1e-6 for k in ks)
tt2_ok=abs(A["ideal"]["closed_form_Tt2"]-A["ideal"]["model_Tt2"])<0.1
rad=G["radii"]; geo_ok=all(abs(math.pi*(rad[a_]**2-rad[b_]**2)-st[k]["A"]*1e6)<1e-6*st[k]["A"]*1e6 for k,a_,b_ in [("2","rt2","rh2"),("C","rtC","rhC"),("3","rt3","rh3"),("4","rt4","rh4")]) and abs(math.pi*rad["rexit"]**2-st["e"]["A"]*1e6)<1e-6*st["e"]["A"]*1e6
checks=[("Continuity at every station",cont_ok),("Ideal closed-form Tt2 match",tt2_ok),("Thrust within model uncertainty",A["comparison"]["within_F_uncert"]),
        ("SFC within model uncertainty",A["comparison"]["within_SFC_uncert"]),("Exhaust T within 10 K",A["comparison"]["within_T_uncert"]),
        ("Geometry areas match sizing",geo_ok),("Combustor length 120 to 180 mm",120<=comb['length_m']*1000<=180)]
fig,ax=plt.subplots(figsize=(8,3.8),dpi=220)
names=[c[0] for c in checks]; ok=[1 if c[1] else 0 for c in checks]
ax.barh(names[::-1],[1]*len(names),color="#EEF3F8")
ax.barh(names[::-1],ok[::-1],color=[NAVY if o_ else ORANGE for o_ in ok[::-1]])
for i,o_ in enumerate(ok[::-1]): ax.text(0.5,i,"PASS" if o_ else "CHECK",ha="center",va="center",color="white",fontsize=8.5,fontweight="bold")
ax.set_xlim(0,1); ax.set_xticks([]); ax.tick_params(axis="y",labelsize=8.5)
ax.set_title("Design checks for Week 3",fontweight="bold",loc="left",color=INK)
for s in ("top","right","bottom","left"): ax.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig("w3b_scorecard.png"); plt.close(fig)

# W10. combustor cross-section drawing with dimensions
fig,(a1,a2)=plt.subplots(1,2,figsize=(9,3.6),dpi=220,gridspec_kw={"width_ratios":[1.6,1]})
Lc=comb["length_m"]*1000; rto=comb["rt_m"]*1000; rhc=comb["rh_m"]*1000; rt3=geo["3"]["rt"]*1000; rh3=geo["3"]["rh"]*1000
xs=np.linspace(0,Lc,50); ro=rto+(rt3-rto)*xs/Lc; ri=rhc+(rh3-rhc)*xs/Lc
a1.fill_between(xs,ro,-ro,color="#E8EEF5"); a1.fill_between(xs,ri,-ri,color="white")
a1.plot(xs,ro,color=NAVY,lw=1.6); a1.plot(xs,-ro,color=NAVY,lw=1.6); a1.plot(xs,ri,color=NAVY,lw=1.2); a1.plot(xs,-ri,color=NAVY,lw=1.2)
a1.annotate("",xy=(0,rto+4),xytext=(Lc,rto+4),arrowprops=dict(arrowstyle="<->",color=GREY))
a1.text(Lc/2,rto+6,f"length {Lc:.1f} mm",ha="center",fontsize=8.5)
a1.annotate("",xy=(-6,rto),xytext=(-6,-rto),arrowprops=dict(arrowstyle="<->",color=GREY)); a1.text(-8,0,f"Ø {2*rto:.1f} mm",ha="right",va="center",fontsize=8.5)
a1.set_aspect("equal"); a1.set_xlim(-30,Lc+10); a1.set_ylim(-rto-12,rto+12); a1.axis("off")
a1.set_title("Combustor annulus, side view (mm)",fontweight="bold",fontsize=10,color=INK)
A_c=comb["area_m2"]*1e6; A_3=st["3"]["A"]*1e6
a2.bar(["Combustor\nfront","Turbine\ninlet"],[A_c,A_3],color=[NAVY,ORANGE],width=0.5)
for i,v_ in enumerate([A_c,A_3]): a2.text(i,v_+30,f"{v_:.0f} mm²",ha="center",fontsize=8.5)
a2.set_ylabel("Flow area (mm²)"); a2.set_ylim(0,3400); sp(a2)
a2.set_title("Area reduces through the combustor",fontweight="bold",fontsize=10,color=INK)
fig.tight_layout(); fig.savefig("w3b_combustor_dims.png"); plt.close(fig)

print("W figures done", round(F_id,2), round(F_final,2))
