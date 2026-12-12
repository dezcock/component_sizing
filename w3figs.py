import json, math, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import geometry as GEO
Z=json.load(open("sizing.json")); A=json.load(open("analysis.json")); G=json.load(open("geometry.json"))
st=Z["stations"]; geo=Z["geometry"]; comb=Z["combustor"]
NAVY="#1F4E79"; BLUE="#2E75B6"; ORANGE="#C55A11"; AMBER="#F4A259"; STEEL="#9DC3E6"; GREY="#7F7F7F"; INK="#1B1F24"
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,"axes.edgecolor":"#9AA4B2","axes.labelcolor":INK,"xtick.color":"#5A6470","ytick.color":"#5A6470"})
def sp(ax):
    for s in ("top","right"): ax.spines[s].set_visible(False)
    ax.grid(alpha=.25,color="#D7DDE6")

# F1. dimensioned side profile of the gas path
o=GEO.profile_outer(); h=GEO.profile_hub()
fig,ax=plt.subplots(figsize=(10,4.2),dpi=220)
ax.fill_between(o[:,0],o[:,1],-o[:,1],color="#E8EEF5",zorder=0)
ax.fill_between(h[:,0],h[:,1],-h[:,1],color="#FFFFFF",zorder=1)
ax.plot(o[:,0],o[:,1],color=NAVY,lw=1.8); ax.plot(o[:,0],-o[:,1],color=NAVY,lw=1.8)
ax.plot(h[:,0],h[:,1],color=NAVY,lw=1.2); ax.plot(h[:,0],-h[:,1],color=NAVY,lw=1.2)
L=G["layout"]
for name,(a,b) in L.items():
    ax.axvline(a,color=GREY,lw=0.6,ls=":")
    ax.text((a+b)/2,-31,f"{name}\n{b-a:.0f} mm",ha="center",va="top",fontsize=8.5,color=INK)
for x_,lab,y in [(0,"0",21),(60,"2",21),(110,"C",17),(286.7,"3",27),(326.7,"4",28),(366.7,"e",19)]:
    ax.text(x_,y,lab,ha="center",fontsize=10,fontweight="bold",color=ORANGE if lab=="3" else NAVY)
ax.annotate("",xy=(0,40),xytext=(366.7,40),arrowprops=dict(arrowstyle="<->",color=GREY))
ax.text(183,42,f"overall length {366.7:.1f} mm",ha="center",fontsize=9,color=INK)
ax.annotate("",xy=(-8,-37.5),xytext=(-8,37.5),arrowprops=dict(arrowstyle="<->",color=GREY))
ax.text(-12,0,"75 mm\nmax OD",ha="right",va="center",fontsize=8.5,color=INK)
ax.set_xlim(-30,395); ax.set_ylim(-48,50); ax.set_aspect("equal")
ax.set_xlabel("Axial position (mm)"); ax.set_ylabel("Radius (mm)")
ax.set_title("Dimensioned side profile of the gas path",fontweight="bold",loc="left",color=INK)
sp(ax); fig.tight_layout(); fig.savefig("w3_profile.png"); plt.close(fig)

# F2. station flow areas
ks=["2","C","3","4","e"]; labels=["Compressor\ninlet (2)","Compressor\nexit (C)","Turbine\ninlet (3)","Turbine\nexit (4)","Nozzle\nexit (e)"]
areas=[st[k]["A"]*1e4 for k in ks]
fig,ax=plt.subplots(figsize=(8,3.8),dpi=220)
bars=ax.bar(labels,areas,color=[NAVY,BLUE,ORANGE,AMBER,STEEL],width=0.6)
for b_,v_ in zip(bars,areas): ax.text(b_.get_x()+b_.get_width()/2,v_+0.25,f"{v_:.2f} cm²",ha="center",fontsize=9)
ax.set_ylabel("Flow area (cm²)"); ax.set_title("Flow area at each station (from continuity)",fontweight="bold",loc="left",color=INK); sp(ax)
ax.set_ylim(0,max(areas)*1.2); fig.tight_layout(); fig.savefig("w3_areas.png"); plt.close(fig)

# F3. station cross sections (annulus drawings to scale)
fig,axs=plt.subplots(1,5,figsize=(11,2.9),dpi=220)
sec=[("2",geo["2"]["rt"],geo["2"]["rh"]),("C",geo["C"]["rt"],geo["C"]["rh"]),("3",geo["3"]["rt"],geo["3"]["rh"]),("4",geo["4"]["rt"],geo["4"]["rh"]),("e",geo["e"]["D_exit"]/2,0.0)]
for ax,(k,rt,rh) in zip(axs,sec):
    ax.set_aspect("equal"); ax.axis("off")
    ax.add_patch(Circle((0,0),rt*1000,fc="#E8EEF5",ec=NAVY,lw=1.5))
    if rh>0: ax.add_patch(Circle((0,0),rh*1000,fc="white",ec=NAVY,lw=1.2))
    ax.set_xlim(-30,30); ax.set_ylim(-30,30)
    ax.set_title(f"Station {k}",fontsize=10,fontweight="bold",color=INK)
    lab=f"tip Ø {2*rt*1000:.1f} mm" + (f"\nhub Ø {2*rh*1000:.1f} mm" if rh>0 else f"\nexit Ø {2*rt*1000:.1f} mm")
    ax.text(0,-29,lab,ha="center",va="top",fontsize=7.5,color=INK)
fig.suptitle("Flow annulus at each station (to scale, mm)",fontsize=11,fontweight="bold",x=0.02,ha="left",color=INK)
fig.tight_layout(rect=(0,0,1,0.93)); fig.savefig("w3_sections.png"); plt.close(fig)

# F4. Mach number and velocity along the path
ks=["2","C","3","4","e"]
M=[st[k]["M"] for k in ks]; V=[st[k]["V"] for k in ks]
fig,ax=plt.subplots(figsize=(8,3.6),dpi=220); ax2=ax.twinx()
ax.plot(labels,M,"o-",color=NAVY,lw=2.2,ms=7,label="Mach number")
ax2.plot(labels,V,"s--",color=ORANGE,lw=2.0,ms=6,label="Velocity (m/s)")
for x_,m_ in zip(labels,M): ax.annotate(f"{m_:.2f}",(x_,m_),xytext=(0,8),textcoords="offset points",ha="center",fontsize=9,color=NAVY)
ax.set_ylabel("Mach number",color=NAVY); ax2.set_ylabel("Velocity (m/s)",color=ORANGE)
ax.set_ylim(0,1.0); ax2.set_ylim(0,520)
ax.set_title("Mach number and velocity along the gas path",fontweight="bold",loc="left",color=INK); sp(ax)
fig.tight_layout(); fig.savefig("w3_mach.png"); plt.close(fig)

# F5. combustor design: length against reference velocity and residence time
mdot=Z["mdot_air"]; rhoC=st["C"]["rho"]
Vref=np.linspace(15,30,50); taus=[0.002,0.004,0.006,0.010]
fig,ax=plt.subplots(figsize=(8,3.9),dpi=220)
rho_mean=0.5*(st["C"]["rho"]+st["3"]["rho"])
for tau,col in zip(taus,[STEEL,BLUE,NAVY,ORANGE]):
    Lc=[(mdot*tau/rho_mean)/(mdot/(rhoC*v)) for v in Vref]
    ax.plot(Vref,np.array(Lc)*1000,color=col,lw=2,label=f"residence time {tau*1000:.0f} ms")
ax.axvline(25,color=GREY,ls=":",lw=1); ax.axhspan(120,180,color="#EEF3F8",zorder=0)
ax.text(25.3,300,"chosen: 25 m/s, 4 ms\n→ 147 mm",fontsize=8.5,color=INK)
ax.set_xlabel("Reference velocity at combustor inlet (m/s)"); ax.set_ylabel("Combustor length (mm)")
ax.set_title("Combustor length against design choices",fontweight="bold",loc="left",color=INK)
ax.legend(frameon=False,fontsize=8.5); sp(ax); fig.tight_layout(); fig.savefig("w3_combustor.png"); plt.close(fig)

# F6. error budget (tornado)
bud=sorted(A["budget"],key=lambda b:b["dF_N"])
fig,ax=plt.subplots(figsize=(8,4.2),dpi=220)
ax.barh([b["label"] for b in bud],[b["dF_N"] for b in bud],color=NAVY)
for i,b in enumerate(bud): ax.text(b["dF_N"]+0.03,i,f"±{b['dF_N']:.2f} N",va="center",fontsize=8.5)
ax.set_xlabel("Effect on thrust (N), one input at a time"); ax.set_title("Error budget: thrust change for each uncertainty",fontweight="bold",loc="left",color=INK)
ax.tick_params(axis="y",labelsize=8.5); sp(ax); fig.tight_layout(); fig.savefig("w3_budget.png"); plt.close(fig)

# F7. comparison: published, model, ideal, with propagated band
fig,ax=plt.subplots(figsize=(7.5,3.6),dpi=220)
cats=["Published\n(paper)","Model\n(real cycle)","Ideal\n(no losses)"]
vals=[A["comparison"]["pub_F"],A["F0"],A["ideal"]["model_F_N"]]
cols=[STEEL,NAVY,GREY]
ax.bar(cats,vals,color=cols,width=0.55)
ax.errorbar([1],[A["F0"]],yerr=[A["rss_F"]],fmt="none",ecolor=ORANGE,capsize=8,lw=2)
for i,v_ in enumerate(vals): ax.text(i,v_+2.5,f"{v_:.1f} N",ha="center",fontsize=9.5)
ax.text(1.32,A["F0"]-6,f"±{A['rss_F']:.1f} N\n(model band)",fontsize=8,color=ORANGE)
ax.set_ylabel("Net thrust (N)"); ax.set_ylim(0,115)
ax.set_title("Thrust: published, model and ideal cycle",fontweight="bold",loc="left",color=INK); sp(ax)
fig.tight_layout(); fig.savefig("w3_compare.png"); plt.close(fig)

# F8. loss breakdown: ideal to real thrust
fig,ax=plt.subplots(figsize=(7.5,3.4),dpi=220)
F_id=A["ideal"]["model_F_N"]; F_re=A["F0"]; loss=F_id-F_re
ax.bar(["Ideal cycle","Real cycle"],[F_id,0],color=GREY,width=0.5)
ax.bar(["Real cycle"],[F_re],color=NAVY,width=0.5)
ax.bar(["Real cycle"],[loss],bottom=[F_re],color=ORANGE,width=0.5,alpha=0.9)
ax.text(0,F_id+2,f"{F_id:.1f} N",ha="center",fontsize=9.5); ax.text(1,F_re/2,f"{F_re:.1f} N",ha="center",color="white",fontsize=9.5,fontweight="bold")
ax.text(1,F_re+loss/2,f"−{loss:.1f} N\nlosses",ha="center",va="center",fontsize=8.5,color="white",fontweight="bold")
ax.set_ylabel("Net thrust (N)"); ax.set_ylim(0,110)
ax.set_title("How the losses reduce thrust",fontweight="bold",loc="left",color=INK); sp(ax)
fig.tight_layout(); fig.savefig("w3_losses.png"); plt.close(fig)

# F9. sensitivity of dimensions to the assumed Mach numbers
import copy
base_M=dict(Z["assumed_mach"])
rows=[]
import engine_verify as ev
def area_for(M_,st_key):
    s=st[st_key]; return None
from math import sqrt
def A_for(Tt,pt,mdot,M_,gam,Rg):
    T=Tt/(1+(gam-1)/2*M_*M_); p=pt/(1+(gam-1)/2*M_*M_)**(gam/(gam-1)); rho=p*1000/(Rg*T); V=M_*sqrt(gam*Rg*T); return mdot/(rho*V)
Ra=287.0; Rg=285.3
for key,(Tt,pt,mdot,gam,R_) in {"2":(st["2"]["Tt"],st["2"]["pt"],Z["mdot_air"],1.4,Ra),"3":(st["3"]["Tt"],st["3"]["pt"],Z["mdot_gas"],1.33,Rg)}.items():
    base_A=A_for(Tt,pt,mdot,base_M[key],gam,R_)
    for dm in (-0.05,0.05):
        a_=A_for(Tt,pt,mdot,base_M[key]+dm,gam,R_)
        rows.append((f"station {key}, Mach {base_M[key]:.2f}{dm:+.2f}",100*(a_-base_A)/base_A))
fig,ax=plt.subplots(figsize=(9,3.6),dpi=220); fig.subplots_adjust(left=0.42,right=0.95)
ax.barh([r[0] for r in rows],[r[1] for r in rows],color=[NAVY if r[1]>0 else ORANGE for r in rows])
for i,r in enumerate(rows): ax.text(r[1]+(0.4 if r[1]>0 else -0.4),i,f"{r[1]:+.1f} %",va="center",ha="left" if r[1]>0 else "right",fontsize=8.5)
ax.axvline(0,color=INK,lw=0.8); ax.set_xlabel("Change in flow area (%)")
ax.set_title("How the assumed Mach numbers change the areas",fontweight="bold",loc="left",color=INK); sp(ax)
ax.set_xlim(-26,26); fig.savefig("w3_machsens.png"); plt.close(fig)
json.dump(rows,open("machsens.json","w"))

# F10. revision record: combustor length before and after
fig,ax=plt.subplots(figsize=(7.5,3.4),dpi=220)
ax.bar(["First sizing draft\n(turbine annulus area)","Revised method\n(reference velocity\nand residence time)"],[975.3,146.7],color=[GREY,NAVY],width=0.5)
ax.text(0,980,"975 mm",ha="center",fontsize=9.5); ax.text(1,152,"147 mm",ha="center",fontsize=9.5)
ax.set_ylabel("Combustor length (mm)"); ax.set_ylim(0,1100)
ax.set_title("Revision: combustor length corrected",fontweight="bold",loc="left",color=INK); sp(ax)
fig.tight_layout(); fig.savefig("w3_revision.png"); plt.close(fig)

# F11. 3D assembly view (wireframe of casing, hub and compressor blade row)
fig=plt.figure(figsize=(11,3.4),dpi=220); ax=fig.add_subplot(111,projection="3d")
def wire(prof,n_lines=12,color=NAVY,lw=0.6,alpha=0.8):
    th=np.linspace(0,2*math.pi,n_lines,endpoint=False)
    for a_ in th:
        ax.plot(prof[:,0],prof[:,1]*np.cos(a_),prof[:,1]*np.sin(a_),color=color,lw=lw,alpha=alpha)
    for x_,r_ in prof[::6]:
        t=np.linspace(0,2*math.pi,60); ax.plot([x_]*60,r_*np.cos(t),r_*np.sin(t),color=color,lw=lw*0.7,alpha=alpha*0.6)
wire(GEO.profile_outer(),n_lines=16,color=NAVY,lw=0.7)
wire(GEO.profile_hub(),n_lines=16,color="#7F7F7F",lw=0.7)
bl=GEO.blade_row(GEO.x_comp0+18,geo["2"]["rt"]*1000,geo["2"]["rh"]*1000,16,chord=0.8*(geo["2"]["rt"]-geo["2"]["rh"])*1000)
pc=Poly3DCollection([[ (p[0],p[1],p[2]) for p in t] for t in bl],facecolor=ORANGE,edgecolor="none",alpha=0.95)
ax.add_collection3d(pc)
ax.set_xlim(0,370); ax.set_ylim(-40,40); ax.set_zlim(-40,40)
ax.set_box_aspect((370,80,80)); ax.view_init(elev=18,azim=-70)
ax.set_axis_off()
ax.set_title("3D wireframe of the gas-path assembly (orange: compressor blade row)",fontweight="bold",fontsize=10)
fig.savefig("w3_3d.png",bbox_inches="tight"); plt.close(fig)
print("figures done")
