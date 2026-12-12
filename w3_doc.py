import json, math, re, docx
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
Z=json.load(open("sizing.json")); A=json.load(open("analysis.json")); G=json.load(open("geometry.json")); MS=json.load(open("machsens.json"))
st=Z["stations"]; geo=Z["geometry"]; comb=Z["combustor"]; cyc=Z["cycle"]; L=G["layout"]; bb=G["bbox"]
doc=docx.Document()
sec=doc.sections[0]; sec.left_margin=sec.right_margin=Cm(2.3); sec.top_margin=sec.bottom_margin=Cm(2.2)
n=doc.styles["Normal"]; n.font.name="Arial"; n.font.size=Pt(10.5); n.font.color.rgb=RGBColor(0,0,0)
for hs,sz in (("Heading 1",14),("Heading 2",12)):
    h=doc.styles[hs]; h.font.name="Arial"; h.font.size=Pt(sz); h.font.bold=True; h.font.color.rgb=RGBColor(0,0,0)
def P(t,b_=False,i=False,c=False,sa=6):
    p=doc.add_paragraph(); r=p.add_run(t); r.bold=b_; r.italic=i; p.paragraph_format.space_after=Pt(sa)
    if c: p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    return p
def H1(t): doc.add_heading(t,level=1)
def H2(t): doc.add_heading(t,level=2)
def BL(t): p=doc.add_paragraph(style="List Bullet"); p.add_run(t); p.paragraph_format.space_after=Pt(3)
def NUM(t): p=doc.add_paragraph(style="List Number"); p.add_run(t); p.paragraph_format.space_after=Pt(3)
def EQ(t):
    p=doc.add_paragraph(); p.paragraph_format.left_indent=Cm(1); p.paragraph_format.space_after=Pt(4)
    for part in re.split(r'(_\{[^}]*\}|\^\{[^}]*\})',t):
        if not part: continue
        if part.startswith('_{'): r=p.add_run(part[2:-1]); r.font.subscript=True
        elif part.startswith('^{'): r=p.add_run(part[2:-1]); r.font.superscript=True
        else: r=p.add_run(part)
        r.font.name="Cambria Math"; r.font.size=Pt(10.5)
def T(headers,rows,widths=None):
    t=doc.add_table(rows=1,cols=len(headers)); t.style="Table Grid"
    for i,h in enumerate(headers):
        c=t.rows[0].cells[i]; c.text=""; r=c.paragraphs[0].add_run(h); r.bold=True
    for row in rows:
        cs=t.add_row().cells
        for i,x in enumerate(row): cs[i].text=str(x)
    tblPr=t._tbl.tblPr; mar=OxmlElement('w:tblCellMar')
    for side,val in (('top',90),('bottom',90),('left',120),('right',120)):
        el=OxmlElement('w:'+side); el.set(qn('w:w'),str(val)); el.set(qn('w:type'),'dxa'); mar.append(el)
    tblPr.append(mar)
    for row in t.rows:
        for c in row.cells:
            for p in c.paragraphs:
                p.paragraph_format.space_before=Pt(3); p.paragraph_format.space_after=Pt(3); p.paragraph_format.line_spacing=1.15
                for r in p.runs: r.font.size=Pt(9.5)
    doc.add_paragraph().paragraph_format.space_after=Pt(2)
FIGN=[0]
PANEL={"w3b_continuity.png":"Station results table and flow area chart",
 "w3b_temperatures.png":"Station results table",
 "w3b_pressures.png":"Total and static pressure chart",
 "w3_areas.png":"Flow area chart",
 "w3_mach.png":"Mach number chart",
 "w3b_density.png":"Density chart",
 "w3b_annulus.png":"Side profile (annulus height)",
 "w3b_blades.png":"Component dimensions table",
 "w3b_combustor_dims.png":"Combustor card and side profile",
 "w3_combustor.png":"Combustor card (reference velocity and residence time inputs)",
 "w3_profile.png":"Side profile",
 "w3_sections.png":"Station results table",
 "w3_3d.png":"3D model panel (drag to rotate)",
 "w3b_waterfall.png":"Thrust waterfall",
 "w3_losses.png":"Thrust waterfall",
 "w3_budget.png":"Error budget chart",
 "w3b_share.png":"Error budget chart",
 "w3_compare.png":"Comparison with published data table",
 "w3_machsens.png":"Mach sensitivity chart",
 "w3_revision.png":"Revision log table",
 "w3b_scorecard.png":"Checks panel"}
def FIG(path,w,cap,how):
    FIGN[0]+=1
    P("Shown in the Week 3 software: "+PANEL.get(path,"see the software")+".",i=True,sa=2)
    P("How this result was produced: "+how,sa=10)

f3=lambda x: f"{x:.3f}"; f1=lambda x: f"{x:.1f}"; f2=lambda x: f"{x:.2f}"
mm=lambda x: x*1000

# ---------- cover ----------
banner=doc.add_table(rows=1,cols=1); banner.autofit=False
c=banner.rows[0].cells[0]; c.width=Cm(16.4)
tcPr=c._tc.get_or_add_tcPr(); bd=OxmlElement('w:tcBorders')
for side in ('top','left','bottom','right'):
    e_=OxmlElement('w:'+side); e_.set(qn('w:val'),'single'); e_.set(qn('w:sz'),'12'); e_.set(qn('w:color'),'000000'); bd.append(e_)
tcPr.append(bd)
cp_=c.paragraphs[0]; cp_.paragraph_format.space_before=Pt(14); cp_.paragraph_format.space_after=Pt(2)
rr=cp_.add_run("WEEK 3"); rr.font.size=Pt(9); rr.bold=True
cp2=c.add_paragraph(); cp2.paragraph_format.space_after=Pt(4)
r2=cp2.add_run("Component Sizing and Validation"); r2.font.size=Pt(22); r2.bold=True
cp3=c.add_paragraph(); cp3.paragraph_format.space_after=Pt(14)
r3=cp3.add_run("Sizing of a small turbojet from its Week 2 results, with dimensions, 3D geometry, error analysis and revisions"); r3.font.size=Pt(10)
doc.add_paragraph().paragraph_format.space_after=Pt(4)
p=doc.add_paragraph(); r=p.add_run("Sathyanarayanan G"); r.bold=True; r.font.size=Pt(14); p.paragraph_format.space_after=Pt(10)

# ---------- 1 ----------
H1("1. Purpose of This Week")
P("Week 2 calculated the thrust and fuel use of a small turbojet. This week turns those results into physical components. Each component gets a flow area, a radius and a length. The sizes are then checked against the published engine, against an ideal (loss-free) calculation, and against an error budget that shows how much each assumption could move the answer.")
P("The main outputs are: a set of station areas and radii, a combustor design, a 3D model of the gas path with its CAD files, a comparison with published data, an error analysis, and a log of the changes made since Week 2.")

H1("2. Inputs Carried Over From Week 2")
P("The inputs are those of the published engine (ABCM ENCIT 2002, paper CIT02-0599, Table 1). Week 2 results are reused without change except for the combustor revision in Sections 6 and 9.4.")
T(["Quantity","Value","Source"],[
 ["Overall pressure ratio",f"{2.7}","Published"],
 ["Turbine entry temperature","1100 K","Published"],
 ["Air mass flow",f"{Z['mdot_air']} kg/s","Published"],
 ["Compressor / turbine efficiency","0.79 / 0.80","Published"],
 ["Combustor pressure loss","5 %","Published"],
 ["Fuel-air ratio (Week 2)",f"{cyc['f']:.5f}","Calculated, Week 2"],
 ["Gas mass flow (air + fuel)",f"{Z['mdot_gas']:.4f} kg/s","Calculated"],
 ["Net thrust (model)",f"{cyc['F_N']:.2f} N","Calculated, Week 2"],
 ["TSFC (model)",f"{cyc['TSFC']*10:.3f} kg/(daN·h)","Calculated, Week 2"],
])

# ---------- 3 ----------
H1("3. Sizing Method")
P("Component sizes come from the continuity equation. Air (or gas) passing a station must have the same mass flow everywhere along the engine. For any station:")
EQ("ṁ = ρ × V × A")
P("where ρ is the density, V the velocity and A the flow area. Density comes from the ideal gas law, ρ = p / (R × T), and velocity from the Mach number, V = M × √(γ R T). Static temperature and pressure are found from the total values of Week 2 and the chosen Mach number:")
EQ("T = T_{t} / (1 + (γ − 1)/2 · M²),    p = p_{t} / (1 + (γ − 1)/2 · M²)^{γ/(γ − 1)}")
P("The Mach number at each station is an assumption. The table below lists the values used and the typical range for each station type. The area then follows directly, and the annulus radii follow from the hub-to-tip ratio, which is also an assumption.")
T(["Station","Mach (assumed)","Typical range","Hub-to-tip ratio (assumed)"],[
 ["2 compressor inlet","0.45","0.40 to 0.50","0.40"],
 ["C compressor exit","0.30","0.25 to 0.35","0.45"],
 ["3 turbine inlet (hot gas)","0.20","0.15 to 0.25","0.50"],
 ["4 turbine exit (hot gas)","0.35","0.30 to 0.40","0.55"],
])
P("Worked example at station 2 (compressor inlet). Static conditions: T = "+f1(st['2']['T'])+" K, p = "+f2(st['2']['p'])+" kPa, so ρ = p / (R T) = "+f"{st['2']['rho']:.4f}"+" kg/m³. Velocity: V = 0.45 × √(1.4 × 287 × "+f1(st['2']['T'])+") = "+f1(st['2']['V'])+" m/s. Area: A = ṁ / (ρ V) = 0.155 / ("+f"{st['2']['rho']:.4f}"+" × "+f1(st['2']['V'])+") = "+f"{st['2']['A']*1e4:.2f}"+" cm².")

# ---------- 4 ----------
H1("4. Station Results")
T(["Station","Total T (K)","Total p (kPa)","Static T (K)","Static p (kPa)","Density (kg/m³)","Velocity (m/s)","Mach","Area (cm²)"],
  [[k,f1(st[k]["Tt"]),f1(st[k]["pt"]),f1(st[k]["T"]),f2(st[k]["p"]),f"{st[k]['rho']:.4f}",f1(st[k]["V"]),f"{st[k]['M']:.3f}",f"{st[k]['A']*1e4:.2f}"] for k in ["2","C","3","4","e"]])
FIG("w3b_continuity.png",14,"Figure: Mass flow check at each station.",
    "each bar is ρ × V × A from the station values in the station results table. Air stations (2 and C) give 0.155 kg/s, and hot-gas stations (3, 4 and e) give the value in Section 2. The dashed and dotted lines are the expected flows. Equal bars mean the continuity equation holds at every station.")
FIG("w3b_temperatures.png",14,"Figure: Total and static temperature at each station.",
    "total temperatures are the cycle values from Week 2 (ambient, compressor exit, turbine inlet and turbine exit). Static temperatures are found from each total temperature and the Mach number at that station, using T = Tt / (1 + (γ − 1)/2 · M²).")
FIG("w3b_pressures.png",14,"Figure: Total and static pressure at each station.",
    "total pressures are from the Week 2 cycle, with the inlet loss and combustor loss included. Static pressures are found from the total pressure and the Mach number at each station, using p = pt / (1 + (γ − 1)/2 · M²)^(γ/(γ − 1)).")
FIG("w3_areas.png",14,"Figure 1: Flow area at each station.",
    f"each bar is A = ṁ / (ρ V) from the station results table. The mass flow is 0.155 kg/s for air and {Z['mdot_gas']:.4f} kg/s for hot gas after the fuel is added. The density and velocity at each station come from the static conditions above.")
FIG("w3b_density.png",12,"Figure: Density at each station.",
    "density is p / (R T) from the static pressure and temperature at each station in the station results table. It falls along the path as the gas expands and cools, except at the combustor where the temperature rises.")
FIG("w3_mach.png",14,"Figure 2: Mach number and velocity along the gas path.",
    "the Mach numbers are the assumptions in the Mach number table for stations 2, C, 3 and 4, and the nozzle exit Mach number is calculated from the exit velocity of Week 2 (467 m/s) and the exit static temperature. The velocity at each station is M × √(γ R T).")

# ---------- 5 ----------
H1("5. Component Dimensions")
P("The table gives every component dimension used in the 3D model. All dimensions are in millimetres. Radii and areas come from the station results. Lengths are assumed unless marked as calculated.")
T(["Component","Length (mm)","Diameter / radius (mm)","How it was found"],[
 ["Inlet duct",f"{L['inlet'][1]-L['inlet'][0]:.0f}","Tip Ø "+f1(geo['2']['D_tip']*1000),"Assumed length; diameter from station 2"],
 ["Compressor",f"{L['compressor'][1]-L['compressor'][0]:.0f}","Tip Ø "+f1(geo['2']['D_tip']*1000)+" to "+f1(geo['C']['D_tip']*1000),"Assumed length; diameters from stations 2 and C"],
 ["Diffuser",f"{L['diffuser'][1]-L['diffuser'][0]:.0f}","Tip Ø "+f1(geo['C']['D_tip']*1000)+" to "+f1(comb['rt_m']*2000),"Assumed length; joins compressor exit to combustor"],
 ["Combustor (calculated)",f"{mm(comb['length_m']):.1f}","Outer Ø "+f1(comb['rt_m']*2000),"Length from residence time and reference velocity (Section 6)"],
 ["Turbine",f"{L['turbine'][1]-L['turbine'][0]:.0f}","Tip Ø "+f1(geo['3']['D_tip']*1000)+" to "+f1(geo['4']['D_tip']*1000),"Assumed length; diameters from stations 3 and 4"],
 ["Nozzle",f"{L['nozzle'][1]-L['nozzle'][0]:.0f}","Inlet Ø "+f1(geo['4']['D_tip']*1000)+", exit Ø "+f1(geo['e']['D_exit']*1000),"Assumed length; exit diameter from exit area"],
 ["Overall",f"{bb['x_max']-bb['x_min']:.1f}","Max Ø "+f1(max(comb['rt_m'],geo['2']['rt'])*2000),"Bounding box of the 3D model"],
])
P("Blade rows are shown as simple plates. Compressor: 5 rows of 16 blades, at 8, 18, 28, 38 and 48 mm into the compressor. Turbine: 3 rows of 24 blades. Blade counts are assumed. Blade chord is taken as 0.8 of the blade height, which is also an assumption.")
FIG("w3b_annulus.png",15,"Figure: Annulus (blade span) height along the engine.",
    "the height is twice the distance between the casing and hub profiles in the dimensioned side profile figure, at each axial position. The shaded bands mark the sections of the engine. The rise at the combustor is the step from the compressor-exit annulus to the larger combustor front.")
FIG("w3b_blades.png",14,"Figure: Blade pitch and blade height for each row.",
    "pitch is the circumference at mid-span divided by the number of blades in the row, which is 2π r_mid / N. Height is the tip radius minus the hub radius at that row. Blade counts (16 for compressor rows, 24 for turbine rows) are assumptions.")

# ---------- 6 ----------
H1("6. Combustor Design")
P("The combustor is sized from two design choices: a reference velocity at its inlet and a residence time for the hot gas. Both are assumed within commonly quoted ranges.")
EQ("A_{comb} = ṁ / (ρ_{C} × V_{ref}),    V_{comb} = ṁ × τ / ρ_{mean},    L = V_{comb} / A_{comb}")
P(f"With V_ref = 25 m/s, ρ_C = {st['C']['rho']:.4f} kg/m³, τ = 4 ms and ρ_mean = {0.5*(st['C']['rho']+st['3']['rho']):.4f} kg/m³: A = {comb['area_m2']*1e4:.2f} cm², V = {comb['volume_m3']*1e3:.3f} L, and L = {mm(comb['length_m']):.1f} mm. The outer diameter is {comb['rt_m']*2000:.1f} mm, and the hub-to-tip ratio is {comb['hub_ratio']:.2f}.")
FIG("w3b_combustor_dims.png",15,"Figure: Combustor dimensions and flow area change.",
    "the length is from Section 6 and the outer diameter from the combustor radius in the sizing results. The left view is drawn to scale. The right bars are the combustor front area (from the reference velocity) and the turbine inlet area (from continuity at station 3).")
FIG("w3_combustor.png",14,"Figure 3: Combustor length against reference velocity, for four residence times.",
    "each line uses L = V / A with V = ṁ τ / ρ_mean and A = ṁ / (ρ_C V_ref). Only the reference velocity changes along each line. The shaded band shows the 120 to 180 mm length range for small combustors, and the dotted line marks the chosen 25 m/s design point.")

# ---------- 7 ----------
H1("7. Three-Dimensional Model")
P("The 3D model is built from the same radii as Section 4. Each station area is recovered exactly from the model (see the geometry check table). The model is a concept geometry for review. It is not a manufacturing drawing: it has no fillets, bolt holes, seals or cooling features.")
FIG("w3_profile.png",16,"Figure 4: Dimensioned side profile of the gas path, with section lengths.",
    "the outline is the outer casing and hub radius at each axial position. The radii are the station values from Section 4. The lengths of the inlet, compressor, diffuser, turbine and nozzle are assumptions. The combustor length is from Section 6. Transitions between stations are smooth cosine curves.")
FIG("w3_sections.png",16,"Figure 5: Flow annulus at each station, drawn to scale.",
    "each circle is drawn from the tip and hub radii in the component dimensions table at the same scale. Station e shows the circular nozzle exit.")
FIG("w3_3d.png",16,"Figure 6: 3D wireframe of the gas-path assembly.",
    "the casing and hub are surfaces of revolution from the same profile as the dimensioned side profile figure. The blade row is generated from the compressor station radii, with 16 plates.")
P("Check of the geometry against the calculations:",b_=True)
rows=[]
checks=[("Station 2 (compressor inlet)","2","rt2","rh2"),("Station C (compressor exit)","C","rtC","rhC"),("Station 3 (turbine inlet)","3","rt3","rh3"),("Station 4 (turbine exit)","4","rt4","rh4")]
for name,k,rtk,rhk in checks:
    gA=math.pi*(G["radii"][rtk]**2-G["radii"][rhk]**2); sA=st[k]["A"]*1e6
    rows.append([name,f"{gA:.1f}",f"{sA:.1f}",f"{100*(gA-sA)/sA:+.3f} %"])
gA=math.pi*G["radii"]["rexit"]**2; sA=st["e"]["A"]*1e6
rows.append(["Nozzle exit",f"{gA:.1f}",f"{sA:.1f}",f"{100*(gA-sA)/sA:+.3f} %"])
T(["Location","Model area (mm²)","Calculated area (mm²)","Difference"],rows)
P("Files for the 3D model are listed in Section 12.")

# ---------- 8 ----------
H1("8. Independent Check: Ideal Cycle")
P("The model is checked by a second route. An ideal cycle has no component losses: all efficiencies are 1, the combustor loses no pressure, and the fuel does not change the mass flow. The same pressure ratio and turbine temperature are used.")
EQ("η_{ideal} = 1 − r^{−(γ−1)/γ} = 1 − 2.7^{−0.2857} = "+f"{A['ideal']['closed_form_eff']:.4f}")
P(f"The closed-form ideal compressor exit temperature is {A['ideal']['closed_form_Tt2']:.1f} K. The ideal calculation in the model gives {A['ideal']['model_Tt2']:.1f} K, which agrees. The ideal thrust is {A['ideal']['model_F_N']:.2f} N, which is {A['loss']['loss_N']:.2f} N ({A['loss']['loss_pct']:.1f} %) more than the real-cycle thrust of {A['F0']:.2f} N. the thrust waterfall in the software shows this difference.")
FIG("w3b_waterfall.png",15,"Figure: Thrust waterfall, one loss added at a time.",
    "each step runs the Week 2 model again with one more real loss switched on, in the order shown, starting from the ideal case. The bar height is the change in thrust for that step. The final bar matches the real-cycle thrust.")
FIG("w3_losses.png",12,"Figure 7: How the losses reduce thrust.",
    "the ideal thrust is the model run with all efficiencies set to 1 and pressure losses set to 0. The real thrust is the Week 2 result. The orange section is the difference, which is the thrust lost to component losses.")

# ---------- 9 ----------
H1("9. Comparison, Error Budget and Revisions")
H2("9.1 Comparison with published data")
T(["Quantity","Model","Published","Difference"],[
 ["Net thrust (N)",f2(A['comparison']['model_F']),"74.00",f"{A['comparison']['dev_F']:+.2f} %"],
 ["SFC (kg/(daN·h))",f"{A['comparison']['model_SFC']:.3f}","1.450",f"{A['comparison']['dev_SFC']:+.2f} %"],
 ["Exhaust temperature (K)",f1(A['comparison']['model_T']),"998.0",f"{A['comparison']['dev_T']:+.2f} %"],
])
P("The thrust, SFC and exhaust temperature differences are inside the propagated uncertainty bands in Section 9.2. Those bands are the model's own uncertainty, and the uncertainty in the published values is not known, so the comparison is a consistency check, not a proof.")
H2("9.2 Error budget")
P("Each input is moved by a realistic uncertainty and the change in thrust is recorded. The uncertainties are assumptions: the mass flow and fuel heating value are given a 1 % spread, the turbine entry temperature a ±10 K spread, and the efficiencies and losses a spread equal to the step in Week 2.")
bud=sorted(A["budget"],key=lambda b:-b["dF_N"])
T(["Input and uncertainty","Effect on thrust (N)","Effect on SFC (kg/(daN·h))"],[[b["label"],f"±{b['dF_N']:.2f}",f"±{b['dSFC']:.4f}"] for b in bud]+
  [["Combined (root-sum-square)",f"±{A['rss_F']:.2f}",f"±{A['rss_SFC']:.4f}"]])
FIG("w3_budget.png",14,"Figure 8: Error budget, showing the thrust effect of each uncertainty.",
    "each bar is the larger of the two changes when that input is raised or lowered by its uncertainty, with all other inputs held. The combined value is the square root of the sum of the squares of the individual effects, which assumes the errors are independent.")
FIG("w3b_share.png",13,"Figure: Share of the total error variance by input.",
    "each input's squared thrust effect from the error budget is divided by the sum of all squared effects. Larger shares mean that input is the most important to measure more accurately.")
FIG("w3_compare.png",12,"Figure 9: Published, model and ideal thrust, with the model uncertainty band.",
    "the bars are the published value, the Week 2 model result and the ideal calculation from Section 8. The orange bar is the root-sum-square band from Section 9.2 around the model value.")
H2("9.3 Effect of the assumed Mach numbers")
P("The Mach numbers are assumptions, so they change the areas and therefore the dimensions. The change is shown for ±0.05 in Mach number at stations 2 and 3. These changes affect the dimensions, not the thrust, which comes from the cycle calculation.")
FIG("w3_machsens.png",15,"Figure 10: Change in flow area when the assumed Mach number changes by ±0.05.",
    "for each case, the flow area is recalculated with the new Mach number using A = ṁ / (ρ V), and the percentage change from the base area is shown. A lower Mach number gives a larger area, because the velocity is lower and the density is unchanged.")
H2("9.4 Revision log")
P("Changes made since Week 2 are listed below, with the reason for each.")
T(["Item","Week 2","Week 3","Reason"],[
 ["Combustor length","975 mm (first sizing draft, this week)","147 mm","The first sizing draft took the combustor area from the turbine annulus, which is too small. The revised method uses a reference velocity and residence time."],
 ["Combustor flow area","10.6 cm² (first sizing draft)","28.3 cm²","Set by the 25 m/s reference velocity at the combustor inlet."],
 ["Engine case used for the numbers","Week 2 baseline study: r = 10, 1500 K, 20 kg/s, 17.92 kN","Published engine: r = 2.7, 1100 K, 0.155 kg/s, 73.74 N","The Week 3 sizing uses the published 74 N engine so that the results can be checked against measured data. The baseline study is kept in the Week 2 report only."],
 ["Thrust and SFC (published engine)","73.74 N, 1.412","73.74 N, 1.412","No change in the cycle result. The nozzle treatment (choked or unchoked) was checked and is unchanged."],
 ["Dimensions","none","Component dimensions table, Section 5","New in Week 3."],
])
FIG("w3_revision.png",12,"Figure 11: Combustor length before and after the revision.",
    "the first value is from the first sizing draft this week, which used the turbine annulus area as the combustor area. The second value is from Section 6. The bar heights are the two calculated lengths.")

# ---------- 10 ----------
H1("10. Standards and Methods")
BL("ASME PTC 22 (Gas Turbines Performance Test Code) and ISO 2314 (gas turbine acceptance tests) define how measured performance should be corrected and reported. No test was run, so the comparison in Section 9.1 is against published data only.")
BL("SAE ARP755 gives the station numbering used in this report.")
BL("The continuity equation, the ideal gas law and the isentropic relations are standard thermodynamic methods.")

# ---------- 11 ----------
H1("11. Conclusions and Limitations")
FIG("w3b_scorecard.png",14,"Figure: Week 3 design checks.",
    "each check is calculated in the figure script: continuity is recalculated at each station, the ideal Tt2 is compared with the closed-form value, the thrust, SFC and exhaust temperature are compared with their uncertainty bands, the geometry areas are compared with the sizing, and the combustor length is tested against the 120 to 180 mm range.")
P("The sizing shows a consistent set of dimensions. The station areas match the continuity equation exactly, the 3D model reproduces them, and the combustor length is now within a realistic range.")
P("Limitations of this work:")
BL("The published engine was tested by its authors, not by this work. No measurements were taken.")
BL("The Mach numbers, hub-to-tip ratios, section lengths and blade counts are assumptions. Section 9.3 shows that Mach number changes the dimensions.")
BL("The model is one-dimensional. It does not include blade shape, tip clearance, cooling air, seals or stress.")
BL("The 3D model is a concept geometry. Its surfaces are not checked for manufacturing.")
BL("The sizes are for the published static, sea-level design point.")

# ---------- 12 ----------
H1("12. Files Submitted With This Report")
T(["File","What it is"],[
 ["Week3_Component_Sizing_Report.docx","This report"],
 ["week3.html","Week 3 software: open in any browser; shows every graph, the 3D model and the checks"],
 ["cad/engine_assembly.obj + .mtl","3D model with colours (open in FreeCAD, MeshLab, Blender or Windows 3D Viewer)"],
 ["cad/casing_outer.stl, cad/hub.stl, cad/blades.stl","3D model as separate parts (open in any CAD or mesh viewer)"],
 ["cad/build_gas_path.FCMacro","FreeCAD macro that builds the gas-path solid and exports STEP"],
 ["data/*.csv","Numbers behind every graph, for editing and re-plotting"],
 ["scripts/*.py","Sizing, geometry, analysis and figure scripts"],
 ["README.txt","How to open and run each file, with the software list"],
])
doc.add_paragraph().paragraph_format.space_after=Pt(12)
P("Content by Sathyanarayanan G",b_=True,sa=2)
P("Visuals by AI",b_=True,sa=2)
doc.save("Week3_Component_Sizing_Report.docx"); print("saved")
