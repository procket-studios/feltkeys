# makes ear-w.js (weights and compiled network) from p.pkl and ear.c
set -e; cd "$(dirname "$0")"
clang --target=wasm32 -O3 -ffast-math -fno-builtin -msimd128 -nostdlib -Wl,--no-entry,--export=weights,--export=input,--export=index,--export=output,--export=run -o ear.wasm ear.c
${PY:-python3} exp.py; echo "const EARB=\"$(base64 -w0 ear.wasm)\"" >> ear-w.js
