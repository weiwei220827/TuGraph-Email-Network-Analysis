#!/bin/bash
cd "$(dirname "$0")/.."
export T="$PWD/runtime/usr/local"
export LD_LIBRARY_PATH="$T/lib64/lgraph:$PWD/runtime/usr/lib/x86_64-linux-gnu"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4
exec taskset -c 4-7 "$T/bin/lgraph_server" -c 03*/server.json -d run
