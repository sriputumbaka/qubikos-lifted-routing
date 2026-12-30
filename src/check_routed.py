"""Independent checker. No qiskit, no rustworkx.
Usage: python check_routed.py <original.qasm> <routed.qasm> <coupling.txt>
Replays the routed circuit on physical qubits, tracking which program qubit sits on
each physical qubit (start: the initial_layout header). Every cx must be on a coupling
edge and must equal, in order and orientation, the next cx of the original circuit on
program qubits; swaps only permute. Prints swap count and OK/FAIL."""
import re, ast, sys
orig, routed, coup = sys.argv[1:4]
edges=set()
for a,b in ast.literal_eval(re.search(r"coupling=(\[.*\])",open(coup).read(),re.S).group(1)):
    edges.add((a,b)); edges.add((b,a))
def gates(path):
    out=[]; layout=None
    for l in open(path):
        l=l.strip()
        m=re.match(r"//\s*initial_layout\s+(.*)",l)
        if m: layout={int(x.split(":")[0]):int(x.split(":")[1]) for x in m.group(1).split()}; continue
        m=re.match(r"(cx|swap)\s+q\[(\d+)\],\s*q\[(\d+)\];",l)
        if m: out.append((m.group(1),int(m.group(2)),int(m.group(3))))
    return out,layout
og,_=gates(orig); rg,layout=gates(routed)
assert layout is not None, "no initial_layout header"
assert all(o=="cx" for o,_,_ in og), "original must be cx-only"
phys_of_prog=dict(layout); prog_of_phys={p:q for q,p in layout.items()}
assert len(prog_of_phys)==len(phys_of_prog), "layout not injective"
nsw=0; j=0; ok=True; reason=""
for op,a,b in rg:
    if (a,b) not in edges: ok=False; reason=f"gate {op} {a},{b} not on a coupling edge"; break
    if op=="swap":
        nsw+=1
        qa,qb=prog_of_phys.get(a),prog_of_phys.get(b)
        prog_of_phys[a],prog_of_phys[b]=qb,qa
        if qa is not None: phys_of_prog[qa]=b
        if qb is not None: phys_of_prog[qb]=a
    else:
        if j>=len(og): ok=False; reason="routed has more cx than original"; break
        qa,qb=prog_of_phys.get(a),prog_of_phys.get(b)
        if (qa,qb)!=og[j][1:]: ok=False; reason=f"cx #{j}: routed acts on program ({qa},{qb}), original ({og[j][1]},{og[j][2]})"; break
        j+=1
if ok and j!=len(og): ok=False; reason=f"only {j}/{len(og)} original cx reproduced"
print(f"{routed} swaps={nsw} cx={j} {'OK' if ok else 'FAIL: '+reason}")
sys.exit(0 if ok else 1)
