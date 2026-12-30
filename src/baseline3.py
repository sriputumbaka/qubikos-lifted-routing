import re, time, os, ast
os.environ["RAYON_NUM_THREADS"]="2"
from qiskit import QuantumCircuit
from qiskit.transpiler import CouplingMap, PassManager
from qiskit.transpiler.passes import SabreLayout
txt=open("qubikos/examples/Eagle/coupling.txt").read()
edges=ast.literal_eval(re.search(r"coupling=(\[.*\])",txt,re.S).group(1))
cm=CouplingMap(couplinglist=edges+[(b,a) for a,b in edges])
TR=200
out=open(f"baseline_eagle_sabrelayout_trials{TR}.txt","w")
for k in (5,10,15,20):
  tot=0
  for i in range(10):
    f=f"qubikos/examples/Eagle/Eagle_{k}_4000_{i}.qasm"
    qc=QuantumCircuit.from_qasm_str(open(f).read().replace("qreg[127];","qreg q[127];"))
    pm=PassManager([SabreLayout(cm,seed=0,layout_trials=TR,max_iterations=4,swap_trials=TR)])
    t0=time.time(); tc=pm.run(qc); dt=time.time()-t0
    sw=tc.count_ops().get("swap",0); tot+=sw
    line=f"k={k} i={i} swaps={sw} ratio={sw/k:.1f} time={dt:.1f}s"; print(line,flush=True); out.write(line+"\n"); out.flush()
  line=f"k={k} MEAN ratio={tot/10/k:.2f}"; print(line,flush=True); out.write(line+"\n"); out.flush()
