# qubikos-lifted-routing

Exact-optimal SWAP routing of the 40 IBM Eagle instances of the QUBIKOS benchmark by lifting the circuit to one static subgraph embedding.

## Result

| planted optimum | instances | our SWAPs | optimum | LightSabre, 1 trial | SabreLayout, 200 trials |
|---|---|---|---|---|---|
| 5 | 10 | 50 | 50 | 660x | 391x |
| 10 | 10 | 100 | 100 | 459x | 286x |
| 15 | 10 | 150 | 150 | 344x | 198x |
| 20 | 10 | 200 | 200 | 315x | 169x |

Each of the 40 routed circuits was accepted by `src/check_routed.py`, a replay checker that uses neither the router nor Qiskit nor rustworkx. Per-instance numbers and times (0.2 s to 17.1 s on one core, median 0.9 s): `results/RESULTS.md`. Baseline columns are mean ratios on the same files with Qiskit 2.6.3 (level-0 preset with sabre layout and routing, seed 0; and `SabreLayout(layout_trials=200, swap_trials=200, max_iterations=4)`). The ML-SABRE paper (arXiv:2505.24169) reports 33.76x on this set.

## Idea

The shipped Eagle files have 4,000 two-qubit gates each; the QUBIKOS paper describes them with 3,000.

A QUBIKOS circuit (Ping, Lin, Tan, Cong, DAC 2025, arXiv:2502.08839) is a chain of segments, each native under one layout, with one SWAP between consecutive segments. If segment j+1 is native under segment j's layout composed with a SWAP that exchanges program qubits a and b, then relabelling a and b in all later segments makes the whole circuit native under a single layout, with one extra edge {a, b} per boundary. So the router:

1. splits the gate list into maximal prefixes whose interaction graph embeds in the coupling graph (VF2, non-induced);
2. searches depth-first over the swapped pair at each boundary, keeping a candidate only if the union of all relabelled segments so far still embeds;
3. reads the initial layout off one embedding of the final union and emits each boundary's SWAP on the coupler joining its pair.

The embedding is the proof that every emitted gate is native; nothing is simulated. Details and limits: `METHOD.md`.

## Limits

This is a layout construction for circuits that are long native stretches with rare layout changes, which is what QUBIKOS plants. On MQT Bench circuits it gives zero SWAPs on ghz, wstate and a hardware-efficient VQE ansatz and one on graphstate_50 (SabreLayout: 9 to 48), but on the other seven (ae, dj, grover, qaoa, qft, qftentangled, qpeexact) the fallback exits with an error and produces no routing. It is not a general router.

Prior work on this benchmark: [swapless](https://github.com/Masominia/Qubit-Router-SWAP-Gates) (repository created 23 November 2026 per the GitHub API; commits dated 1-7 February 2026; no paper) reports the planted minimum on 159 of 160 QUBIKOS circuits over four devices with a search-based router (progress-ranked SWAPs, re-embedding repair, beam search); on Eagle 502 SWAPs against 500 (39 of 40 optimal), median 107.9 s per circuit, with LightSABRE at 237.85x in the same table. quspect (arXiv:2611.22315, Table 10) reports 2.51x over 60 QUBIKOS instances on smaller devices. The construction here is different and complementary.

## Reproduce

```
pip install qiskit rustworkx
git clone https://github.com/UCLA-VAST/qubikos ../qubikos
./reproduce.sh
```

`src/baseline.py` and `src/baseline3.py` produce the two baseline columns.

## Files

- `src/segroute2.py`: the lifted router (`class Lifted`); `src/segroute.py`: parsing, segmentation, fallback transition search, QASM writer.
- `src/check_routed.py`: independent checker. Usage: `python3 -I src/check_routed.py original.qasm routed.qasm coupling.txt`.
- Routed circuits are not distributed, because the QUBIKOS repository states no licence; `reproduce.sh` regenerates all 40 into `out/` from a QUBIKOS checkout and checks each one.
- `results/`: per-instance table, raw router and checker output, baseline outputs.

MIT license.
