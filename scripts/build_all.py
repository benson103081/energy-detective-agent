"""Build both editions from source. Run on Windows with Office installed."""
import os
from pathlib import Path
import subprocess
import sys

root=Path(__file__).resolve().parents[1]
os.chdir(root)
os.environ['PYTHONUTF8']='1'
def python(script,*args):
    subprocess.run([sys.executable,'-X','utf8',script,*args],check=True)

for script in ['scripts/build_deliverables.py','scripts/outline.py','scripts/finish_slides.py','scripts/record.py','scripts/deck.py']:
    python(script)
subprocess.run(['powershell.exe','-NoProfile','-Command',
                "$ErrorActionPreference='Stop'; & ./scripts/voice.ps1; & ./scripts/office.ps1 -WordFiles @('Proposal','Report','Script') -Presentations @('Final','Proposal')"],check=True)
python('scripts/export_analysis.py')
python('scripts/film.py')
python('scripts/verify_deliverables.py','--frames')
