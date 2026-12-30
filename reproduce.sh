#!/bin/bash
# Reproduces results/RESULTS.md. Needs: python3 with qiskit>=2.0 and rustworkx (pip install qiskit rustworkx),
# and the QUBIKOS repository cloned next to this one: git clone https://github.com/UCLA-VAST/qubikos ../qubikos
set -e; cd "$(dirname "$0")"
Q=${QUBIKOS:-../qubikos}/examples/Eagle
mkdir -p out
for k in 5 10 15 20; do for i in 0 1 2 3 4 5 6 7 8 9; do
  n=Eagle_${k}_4000_${i}
  python3 src/segroute2.py $Q/$n.qasm $Q/coupling.txt out/$n.qasm | tail -1
  python3 -I src/check_routed.py $Q/$n.qasm out/$n.qasm $Q/coupling.txt
done; done
