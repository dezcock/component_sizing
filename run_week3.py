"""Rebuild the whole Week 3 package in order:
sizing -> geometry -> analysis -> figures -> report.
Needs: Python 3.8+, numpy, matplotlib, python-docx.
Run from the package folder:  python run_week3.py
"""
import subprocess, sys, os
steps = ["sizing.py", "geometry.py", "analysis.py", "w3figs.py", "w3figs2.py", "export_data.py", "w3_doc.py"]
here = os.path.dirname(os.path.abspath(__file__))
for s in steps:
    print("running", s)
    r = subprocess.run([sys.executable, os.path.join(here, s)], cwd=here)
    if r.returncode != 0:
        print("FAILED at", s); sys.exit(r.returncode)
import glob
for f in glob.glob(os.path.join(here, "*.png")):
    os.remove(f)
print("done. Report: Week3_Component_Sizing_Report.docx; software: week3.html; 3D files in cad/")
