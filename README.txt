WEEK 3 PACKAGE: COMPONENT SIZING AND VALIDATION
================================================

WHAT IS IN THIS FOLDER
  Week3_Component_Sizing_Report.docx   The report (Word, editable, tables and explanations)
  week3.html                           The Week 3 software: open in any browser. Shows every graph,
                                       the 3D model, the checks, and downloads (OBJ, STL, CSV, STEP macro)
  cad/engine_assembly.obj + .mtl       3D model with colours (all parts together)
  cad/casing_outer.stl                 Casing surface, separate part
  cad/hub.stl                          Hub surface, separate part
  cad/blades.stl                       Blade plates, separate part
  cad/build_gas_path.FCMacro           FreeCAD macro: builds the gas-path solid and exports STEP
  data/*.csv                           Numbers behind every graph (editable)
  *.py                                 Calculation, geometry, figure and report scripts
  run_week3.py                         Rebuilds the whole package in order

SOFTWARE TO OPEN THE 3D FILES (all free)
  FreeCAD 0.21 or later (freecad.org)  Opens STL, OBJ and runs the STEP macro.
                                       Best for CAD work (STEP files).
  MeshLab (meshlab.net)                Opens STL and OBJ, measures distances.
  Blender (blender.org)                Opens STL and OBJ, renders images.
  Windows 3D Viewer                    Built into Windows 10 and 11; opens STL and OBJ.
  Autodesk Viewer (viewer.autodesk.com) Online, no install; opens STL, OBJ and STEP.

HOW TO USE THE SOFTWARE (week3.html)
  1. Double-click week3.html (or open it in Chrome, Edge or Firefox).
  2. Change any input on the left; all results, graphs and checks update.
  3. Drag the 3D view to rotate it.
  4. Use the Downloads buttons to save the OBJ, STL, CSV or FreeCAD macro files.
  No internet connection is needed.

HOW TO VIEW THE 3D MODEL
  1. Open FreeCAD, then File > Open, and choose cad/engine_assembly.obj.
  2. Or open cad/casing_outer.stl, cad/hub.stl and cad/blades.stl separately.
  3. Dimensions are in millimetres.

HOW TO CREATE THE STEP FILE (FreeCAD)
  1. Open FreeCAD.
  2. Macro > Macros..., choose cad/build_gas_path.FCMacro, then Execute.
  3. The file turbojet_gas_path.step is saved in the same folder as the macro.
  Note: the macro was written but not run in the environment where this package was built.
        If it fails, check the FreeCAD version and the error message in the Report View.

HOW TO REBUILD EVERYTHING
  Needs Python 3.8 or later with: numpy, matplotlib, python-docx
  pip install numpy matplotlib python-docx
  Run this from the package folder:
  python run_week3.py

WHAT THE NUMBERS COME FROM
  sizing.py       continuity (mdot = rho V A) at each station, with assumed Mach numbers
  geometry.py     radii from the sizing results, written to cad/ as STL and OBJ
  analysis.py     ideal-cycle check, error budget and comparison with published data
  w3figs.py       all figures in the report
  w3_doc.py       the Word report
  engine_verify.py  the Week 2 cycle model that the other scripts use
