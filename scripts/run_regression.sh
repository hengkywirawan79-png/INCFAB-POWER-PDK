#!/usr/bin/env sh
set -eu
if ! command -v ngspice >/dev/null 2>&1; then
  echo "ERROR: ngspice is required. Install ngspice and retry." >&2
  exit 127
fi
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
cd "$ROOT"
for netlist in testbenches/dc_transfer.cir testbenches/dc_output.cir testbenches/switching_inductive.cir testbenches/double_pulse.cir testbenches/pmos002_ngspice_reference.cir; do
  echo "==> Running $netlist"
  ngspice -b "$netlist"
done
echo "INCFAB Power PDK smoke tests completed. This is not device qualification."
