import re,glob,collections
k_of=lambda f: int(re.search(r"Eagle_(\d+)_4000_(\d+)",f).group(1))
i_of=lambda f: int(re.search(r"Eagle_(\d+)_4000_(\d+)",f).group(2))
ours={}; 
for f in glob.glob("final_k*.txt"):
    for l in open(f):
        m=re.search(r"(Eagle_\d+_4000_\d+)\.qasm swaps=(\d+).*mode=(\S+).*time=([\d.]+)s",l)
        if m: ours[m.group(1)]=(int(m.group(2)),m.group(3),float(m.group(4)))
chk={}
for f in glob.glob("finalchk_k*.txt"):
    for l in open(f):
        m=re.search(r"(Eagle_\d+_4000_\d+)\.qasm swaps=(\d+) cx=(\d+) (OK|FAIL.*)",l)
        if m: chk[m.group(1)]=(int(m.group(2)),int(m.group(3)),m.group(4))
def readbase(path):
    d={}
    for l in open(path):
        m=re.match(r"k=(\d+) i=(\d+) swaps=(\d+)",l)
        if m: d[f"Eagle_{m.group(1)}_4000_{m.group(2)}"]=int(m.group(3))
    return d
b1=readbase("baseline_eagle_trials20.txt"); b200=readbase("baseline_eagle_sabrelayout_trials200.txt")
rows=[]; print("| instance | planted optimum | ours (swaps) | checker | time s | LightSabre 1 trial | SabreLayout 200 trials |")
print("|---|---|---|---|---|---|---|")
tot=collections.defaultdict(int); n=collections.defaultdict(int)
for k in (5,10,15,20):
    for i in range(10):
        key=f"Eagle_{k}_4000_{i}"
        o=ours.get(key); c=chk.get(key)
        oc=f"{o[0]}" if o else "running"
        cc=("OK" if c and c[2]=="OK" and c[0]==o[0] and c[1]==4000 else (c[2] if c else "-")) if o else "-"
        print(f"| {key} | {k} | {oc} | {cc} | {o[2]:.0f} | {b1.get(key,'')} | {b200.get(key,'')} |" if o else f"| {key} | {k} | running | - | - | {b1.get(key,'')} | {b200.get(key,'')} |")
        if o: tot[k]+=o[0]; n[k]+=1
print()
for k in (5,10,15,20):
    if n[k]: print(f"k={k}: {n[k]} done, total swaps {tot[k]} vs optimum {k*n[k]} (ratio {tot[k]/(k*n[k]):.2f}); LightSabre 1-trial mean ratio {sum(b1[f'Eagle_{k}_4000_{i}'] for i in range(10))/10/k:.0f}x; 200-trial {sum(b200[f'Eagle_{k}_4000_{i}'] for i in range(10))/10/k:.0f}x")
