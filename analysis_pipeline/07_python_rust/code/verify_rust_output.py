"""Run after compiling sps.rs; compare CLI output with Python float64 reference."""
import subprocess, sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import sps_core as s
exe=Path(sys.argv[1]) if len(sys.argv)>1 else Path('../sps_rust')
run=subprocess.run([str(exe)],capture_output=True,text=True,check=True)
actual={}
for line in run.stdout.splitlines():
    if '=' in line:
        k,v=line.split('=',1); actual[k]=np.array([float(t) for t in v.split(',')])
x=np.array([1.,2.,3.]); z=np.array([3.,1.,-1.]); h=np.array([1.,-1.,2.])
X=s.dft([1.,0.,-1.,0.])
expected={'ADD':s.add(x,z),'SUB':s.subtract(x,z),'MUL':s.multiply(x,z),
          'CONV':s.convolve_full(x,h),'FIR':s.fir_causal(x,[.5,.5]),
          'DFT_REAL':X.real,'DFT_IMAG':X.imag}
report=[]
for k,v in expected.items():
    if k not in actual: raise SystemExit(f'Missing Rust output: {k}')
    err=float(np.max(np.abs(actual[k]-v))) if len(v) else 0.0
    ok=bool(np.allclose(actual[k],v,rtol=1e-10,atol=1e-12))
    report.append((k,err,ok))
for k,e,ok in report: print(f'{k:10s} max_abs_error={e:.3e} status={"PASS" if ok else "FAIL"}')
if not all(x[2] for x in report): raise SystemExit(1)
print(f'OVERALL={len(report)} checks PASS')
