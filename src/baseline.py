import sys, re, glob, time, os, ast
os.environ["RAYON_NUM_THREADS"]="2"
from qiskit import QuantumCircuit
from qiskit.transpiler import CouplingMap
from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager
txt=open("qubikos/examples/Eagle/coupling.txt").read()
m=re.search(r"coupling=(\[.*\])",txt,re.S); edges=ast.literal_eval(m.group(1))
cm=CouplingMap(couplinglist=edges+[(b,a) for a,b in edges])
trials=int(sys.argv[1]) if len(sys.argv)>1 else 20
out=open(f"baseline_eagle_trials{trials}.txt","w")
for k in (5,10,15,20):
  tot=0
  for i in range(10):
    f=f"qubikos/examples/Eagle/Eagle_{k}_4000_{i}.qasm"
    qc=QuantumCircuit.from_qasm_str(open(f).read().replace("qreg[127];","qreg q[127];"))
    pm=generate_preset_pass_manager(optimization_level=0,coupling_map=cm,basis_gates=["u3","cx","swap"],
        layout_method="sabre",routing_method="sabre",seed_transpiler=0)
    # raise trials like the paper (1000); we use fewer for time
    t0=time.time(); tc=pm.run(qc); dt=time.time()-t0
    sw=tc.count_ops().get("swap",0); tot+=sw
    line=f"k={k} i={i} swaps={sw} ratio={sw/k:.1f} time={dt:.1f}s"; print(line,flush=True); out.write(line+"\n")
  line=f"k={k} MEAN ratio={tot/10/k:.2f}"; print(line,flush=True); out.write(line+"\n")
out.close()
