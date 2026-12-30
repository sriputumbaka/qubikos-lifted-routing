# Lifted embedding for QUBIKOS-style routing

Date: 2026-12-30. Status: working prototype, results on the 40 shipped IBM Eagle instances in RESULTS.md.

## The observation

A QUBIKOS circuit (Ping, Lin, Tan, Cong, DAC 2025, arXiv:2502.08839) is a chain of k+1 segments. Within a segment every two-qubit gate is native under one fixed layout; between segments exactly one SWAP on a coupler changes the layout. The 4,000-gate Eagle instances touch only 147 to 172 distinct qubit pairs against 142 couplers, so the whole circuit is almost a subgraph of the chip. SABRE-type routers never see this: they score single SWAPs by distance.

## The construction

1. Segmentation. Scan the two-qubit gates in order and take the longest prefix whose interaction graph embeds in the coupling graph (non-induced subgraph isomorphism, VF2 from rustworkx; exponential then binary search). Repeat from the end of that prefix. This gives segments S_0 ... S_m with m close to k.
2. Lifting. If S_{j+1} is native under the layout of S_j composed with one physical SWAP, then the SWAP exchanges two program qubits a, b, and relabelling a <-> b in S_{j+1} and every later segment makes S_{j+1} native under the *same* layout as S_j. So the union of all relabelled segment graphs, plus one edge {a, b} per boundary, must embed in the device as a single static graph.
3. Search. Depth-first over the boundaries: at boundary j, the candidate pairs are the endpoints of the segment's edges that are new to the running union, paired with each other, with any qubit already in the union, or with one fresh (so far idle) label. A candidate is kept if the enlarged union still embeds (one VF2 call). A boundary whose new edges already embed needs no SWAP. If the search fails within a call budget, the router falls back to a segment-by-segment transition search (explicit one- and two-SWAP tries, then token swapping to a fresh embedding).
4. Output. One VF2 embedding of the final union gives the initial layout. Each boundary's SWAP is on the coupler joining the images of its pair; each gate is emitted on the images of its relabelled qubits. Nothing is ever simulated: the embedding is the proof that every gate is native.

If the search succeeds, the number of SWAPs equals the number of boundaries that needed one, which on every solved instance equals the planted optimum.

## Verification

check_routed.py is independent of the router and of Qiskit and rustworkx. It reads the original circuit, the routed circuit and the coupling list, replays the routed gates on physical qubits while tracking which program qubit sits where, and accepts only if every gate is on a coupler and the cx sequence on program qubits reproduces the original exactly, in order and orientation. SWAPs only permute, so for cx-only circuits this is an exact equivalence check up to the final permutation.

## What this does not do

- It is built for circuits that are long native stretches with rare layout changes. On MQT Bench circuits it gives zero SWAPs on ghz, wstate and a hardware-efficient VQE ansatz (SabreLayout: 9 to 15) and one SWAP on graphstate_50 (SabreLayout 48), but on qft, qaoa, ae and grover the fallback is not competitive and currently crashes. A production router would use lifting as a layout stage in front of SABRE, not instead of it.
- It does not prove optimality for circuits whose planted count is unknown.
- Prior art: github.com/Masominia/Qubit-Router-SWAP-Gates ("swapless", public 2026-11-23, MIT, no paper) reports the planted minimum on 159 of 160 QUBIKOS circuits over all four devices using progress-ranked SWAPs, VF2 re-embedding repair and beam search, with a median of 108 s per Eagle circuit. quspect (arXiv:2611.22315) reports 2.51x on 60 instances. The lifting construction here is different (one static embedding found by relabelling, no beam search) and runs in seconds to about two minutes per Eagle circuit on one core.

## Files

- src/segroute.py: parsing, segmentation, v1 transition search, QASM writer.
- src/segroute2.py: lifted router (class Lifted), falls back to v1.
- src/check_routed.py: independent checker (plain Python).
- src/baseline.py, src/baseline3.py: LightSabre baselines (1 trial at level 0; SabreLayout 200 layout and swap trials, 4 iterations).
- src/make_table.py: builds RESULTS.md from the run outputs.
