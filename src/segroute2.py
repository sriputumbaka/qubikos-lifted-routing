"""Lifted-embedding router (v2). See segroute.py for I/O.
Idea: if segment j+1 is native under pi_j composed with one physical swap exchanging
program qubits (qa,qb), then relabel qa<->qb in segment j+1 and all later segments; the
union of all relabelled segment graphs (plus an edge qa-qb for each swap) must embed in the
device. A depth-first search over the swap pair at each boundary, pruned by VF2
embeddability of the running union, recovers the whole plan at once. Falls back to the
v1 transition search when no pair works at a boundary."""
import sys, time, collections
import rustworkx as rx
from segroute import load, Router, write_qasm

class Lifted(Router):
    id_order=False
    @property
    def maxdeg(self):
        if not hasattr(self,"_maxdeg"): self._maxdeg=max(len(a) for a in self.adj)
        return self._maxdeg
    def embeds_edges(self,E):
        # cheap necessary condition: no program node may need more neighbours than the device offers
        deg={}
        for a,b in E:
            deg[a]=deg.get(a,0)+1; deg[b]=deg.get(b,0)+1
        if deg and max(deg.values())>self.maxdeg: return None
        G=rx.PyGraph(); G.add_nodes_from(range(self.nq)); G.add_edges_from_no_data(sorted(E))
        used=sorted({q for e in E for q in e}); sub=G.subgraph(used)
        mp=next(rx.vf2_mapping(self.H,sub,subgraph=True,induced=False,call_limit=self.cl,id_order=self.id_order),None)
        return None if mp is None else {used[g]:h for h,g in mp.items()}
    def lift(self,gates,segs,budget=40000):
        segE=[{tuple(sorted(g)) for g in gates[s:e]} for s,e in segs]
        n=len(segs); calls=[0]
        def relabel(E,a,b):
            f=lambda q: b if q==a else a if q==b else q
            return {tuple(sorted((f(x),f(y)))) for x,y in E}
        def dfs(j,U,r,plan):
            # U: union edges so far; r: composed relabelling list [(a,b),...] applied in order
            if j==n: return plan
            E=segE[j]
            for a,b in r: E=relabel(E,a,b)
            if E<=U or self.embeds_edges(U|E) is not None and not (E-U):
                pass
            # option 0: no swap needed
            if not (E-U):
                return dfs(j+1,U,r,plan+[None])
            if self.embeds_edges(U|E) is not None:
                res=dfs(j+1,U|E,r,plan+[None])
                if res is not None: return res
            new=E-U
            ends=sorted({q for e in new for q in e})
            usedU=sorted({q for e in U for q in e})
            cands=[(a,b) for i,a in enumerate(ends) for b in ends[i+1:]]
            cands+=[(a,b) for a in ends for b in usedU if b not in ends]
            # swap with an idle qubit: relabel a to a fresh label (all fresh labels are equivalent)
            touched=set(usedU)|set(ends)|{q for e in E for q in e}
            fresh=[q for q in range(self.nq) if q not in touched]
            if fresh: cands+=[(a,fresh[0]) for a in ends]
            for a,b in cands:
                calls[0]+=1
                if calls[0]>budget: return None
                E2=relabel(E,a,b); U2=U|E2|{tuple(sorted((a,b)))}
                if self.embeds_edges(U2) is None: continue
                res=dfs(j+1,U2,r+[(a,b)],plan+[(a,b)])
                if res is not None: return res
            return None
        U0=segE[0]
        plan=dfs(1,set(U0),[],[None])
        return plan,calls[0]
    def route(self,gates):
        t0=time.time(); segs=self.segments(gates); tseg=time.time()-t0
        plan,calls=self.lift(gates,segs)
        if plan is None:
            # retry with VF2's other node ordering before giving up on lifting
            self.id_order=True; plan,calls=self.lift(gates,segs); self.id_order=False
        if plan is None:
            res=Router.route(self,gates); res["mode"]="v1-fallback"; res["time"]=time.time()-t0; return res
        # rebuild the union to get pi0
        segE=[{tuple(sorted(g)) for g in gates[s:e]} for s,e in segs]
        U=set(); r=[]
        def relabel(E,a,b):
            f=lambda q: b if q==a else a if q==b else q
            return {tuple(sorted((f(x),f(y)))) for x,y in E}
        for j,(s,e) in enumerate(segs):
            E=segE[j]
            for a,b in r: E=relabel(E,a,b)
            if plan[j] is not None:
                a,b=plan[j]; E=relabel(E,a,b); U|={tuple(sorted((a,b)))}; r.append((a,b))
            U|=E
        pi0=self.complete(self.embeds_edges(U))
        out=[]; nsw=0; trans=[]; r=[]
        def lab(q):
            for a,b in r:
                q=b if q==a else a if q==b else q
            return q
        for j,(s,e) in enumerate(segs):
            if plan[j] is not None:
                a,b=plan[j]; pa,pb=pi0[a],pi0[b]
                assert pb in self.adj[pa]
                out.append(("swap",pa,pb)); nsw+=1; trans.append(1); r.append((a,b))
            elif j>0: trans.append(0)
            for a,b in gates[s:e]:
                pa,pb=pi0[lab(a)],pi0[lab(b)]
                assert pb in self.adj[pa], f"seg {j} gate {a},{b} not native"
                out.append(("cx",pa,pb))
        return dict(swaps=nsw,segments=len(segs),transitions=trans,time=time.time()-t0,layout=pi0,ops=out,mode="lifted",vf2_calls=calls,tseg=tseg)

if __name__=="__main__":
    edges,N,nq,gates=load(sys.argv[1],sys.argv[2])
    r=Lifted(edges,N,nq); res=r.route(gates)
    write_qasm(sys.argv[3],res,N)
    print(f"{sys.argv[1]} swaps={res['swaps']} segments={res['segments']} mode={res['mode']} transitions={res['transitions']} time={res['time']:.1f}s")
