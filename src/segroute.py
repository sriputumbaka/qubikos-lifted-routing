"""Segment-wise embedding router for QUBIKOS-style circuits.
Usage: python segroute.py <qasm> <coupling.txt> <out_routed.qasm>
Finds maximal prefixes of the cx list whose interaction graph embeds in the device (VF2),
then moves between consecutive segment mappings with as few SWAPs as found
(0/1/2 explicit swap search, then token swapping to a fresh VF2 embedding).
Writes a routed QASM on physical qubits with explicit swap gates and a header
comment giving the initial layout (program qubit -> physical qubit)."""
import re, ast, sys, time, itertools, collections
import rustworkx as rx

def load(qasm_path, coupling_path):
    txt=open(coupling_path).read()
    edges=ast.literal_eval(re.search(r"coupling=(\[.*\])",txt,re.S).group(1))
    N=1+max(q for e in edges for q in e)
    src=open(qasm_path).read()
    nq=int(re.search(r"qreg(?: \w+)?\[(\d+)\];",src).group(1))
    gates=[]
    for l in src.splitlines():
        l=l.strip()
        if l.startswith("cx"):
            a,b=map(int,re.findall(r"q\[(\d+)\]",l)); gates.append((a,b))
        elif l and not l.startswith(("OPENQASM","include","qreg","creg","//")):
            raise SystemExit("unsupported line: "+l)
    return edges,N,nq,gates

class Router:
    def __init__(self,edges,N,nq,call_limit=5_000_000):
        self.N=N; self.nq=nq; self.edges=edges; self.cl=call_limit
        self.adj=[set() for _ in range(N)]
        for a,b in edges: self.adj[a].add(b); self.adj[b].add(a)
        self.H=rx.PyGraph(); self.H.add_nodes_from(range(N)); self.H.add_edges_from_no_data(edges)
    def igraph(self,gates):
        G=rx.PyGraph(); G.add_nodes_from(range(self.nq))
        G.add_edges_from_no_data(list({frozenset(g) for g in gates if g[0]!=g[1]} and {tuple(sorted(g)) for g in gates}))
        return G
    def embed(self,gates,maxsol=1):
        G=self.igraph(gates)
        # drop isolated program nodes so VF2 only places used qubits
        used=sorted({q for g in gates for q in g})
        sub=G.subgraph(used)  # nodes relabelled 0..len(used)-1 in order of `used`
        it=rx.vf2_mapping(self.H,sub,subgraph=True,induced=False,call_limit=self.cl,id_order=False)
        sols=[]
        for mp in it:
            sols.append({used[g]:h for h,g in mp.items()})
            if len(sols)>=maxsol: break
        return sols
    def native(self,gates,pi):
        adj=self.adj
        return all(pi[b] in adj[pi[a]] for a,b in gates)
    def segments(self,gates):
        segs=[]; pos=0; n=len(gates)
        while pos<n:
            lo=1; hi=1
            while pos+hi<=n and self.embed(gates[pos:pos+hi]): lo=hi; hi*=2
            hi=min(hi,n-pos)
            # binary search largest L in [lo,hi] that embeds
            while lo<hi:
                mid=(lo+hi+1)//2
                if self.embed(gates[pos:pos+mid]): lo=mid
                else: hi=mid-1
            segs.append((pos,pos+lo)); pos+=lo
        return segs
    def complete(self,partial):
        pi=dict(partial); free=[p for p in range(self.N) if p not in set(pi.values())]
        for q in range(self.nq):
            if q not in pi: pi[q]=free.pop()
        return pi
    def transition(self,pi,seg_gates):
        """Return (swap_list_on_physical_edges, new_pi)."""
        if self.native(seg_gates,pi): return [],pi
        inv={p:q for q,p in pi.items()}
        def apply(pi,e):
            a,b=e; pi2=dict(pi); qa=inv_of(pi).get(a); qb=inv_of(pi).get(b)
            if qa is not None: pi2[qa]=b
            if qb is not None: pi2[qb]=a
            return pi2
        def inv_of(pi): return {p:q for q,p in pi.items()}
        used=set(q for g in seg_gates for q in g)
        # 1 swap: only edges touching a used qubit's position matter
        cand=[e for e in self.edges if inv[e[0]] in used or inv[e[1]] in used]
        for e in cand:
            pi2=apply(pi,e)
            if self.native(seg_gates,pi2): return [e],pi2
        for e1 in cand:
            pi1=apply(pi,e1); inv1={p:q for q,p in pi1.items()}
            cand2=[e for e in self.edges if inv1[e[0]] in used or inv1[e[1]] in used]
            for e2 in cand2:
                if e2==e1: continue
                pi2=apply(pi1,e2)
                if self.native(seg_gates,pi2): return [e1,e2],pi2
        # fallback: fresh embeddings, pick the one closest by token swapping
        best=None
        for sol in self.embed(seg_gates,maxsol=300):
            # tokens: physical positions of used qubits now -> target positions
            mapping={pi[q]:sol[q] for q in sol}
            sw=rx.graph_token_swapper(self.H,mapping,trials=4,seed=0)
            if best is None or len(sw)<len(best[0]): best=(list(sw),sol)
        swaps,sol=best
        pi2=dict(pi)
        for e in swaps: pi2=apply(pi2,e)
        # sanity: used qubits must now sit at sol
        assert all(pi2[q]==sol[q] for q in sol), "token swapper mismatch"
        assert self.native(seg_gates,pi2)
        return swaps,pi2
    def route(self,gates):
        t0=time.time()
        segs=self.segments(gates)
        pi=self.complete(self.embed(gates[segs[0][0]:segs[0][1]])[0])
        pi0=dict(pi); out=[]; nswaps=0; trans=[]
        for si,(s,e) in enumerate(segs):
            if si>0:
                swaps,pi=self.transition(pi,gates[s:e]); nswaps+=len(swaps); trans.append(len(swaps))
                out.extend(("swap",a,b) for a,b in swaps)
            for a,b in gates[s:e]:
                assert pi[b] in self.adj[pi[a]]
                out.append(("cx",pi[a],pi[b]))
        return dict(swaps=nswaps,segments=len(segs),transitions=trans,time=time.time()-t0,layout=pi0,ops=out)

def write_qasm(path,res,N):
    with open(path,"w") as f:
        f.write("OPENQASM 2.0;\ninclude \"qelib1.inc\";\n")
        f.write("// initial_layout "+" ".join(f"{q}:{p}" for q,p in sorted(res['layout'].items()))+"\n")
        f.write(f"qreg q[{N}];\n")
        for op,a,b in res["ops"]: f.write(f"{op} q[{a}],q[{b}];\n")

if __name__=="__main__":
    edges,N,nq,gates=load(sys.argv[1],sys.argv[2])
    r=Router(edges,N,nq); res=r.route(gates)
    write_qasm(sys.argv[3],res,N)
    print(f"{sys.argv[1]} swaps={res['swaps']} segments={res['segments']} transitions={res['transitions']} time={res['time']:.1f}s")
