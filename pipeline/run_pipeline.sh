#!/usr/bin/env bash
# Re-runnable data pipeline for DMCA Atlas.
# Stage 1-7 read the public github/dmca clone (never committed here) and write
# intermediate files WITH notice text-derived fields into pipeline/work/ (git-ignored).
# Stage 8 writes only aggregated, text-free JSON into src/data/ (committed).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
SITE="$(cd "$HERE/.." && pwd)"
WORK="$HERE/work"
mkdir -p "$WORK"
DMCA_REPO="${DMCA_REPO:-$WORK/github-dmca}"
TRANSPARENCY_REPO="${TRANSPARENCY_REPO:-$WORK/github-transparency}"
if [ ! -d "$DMCA_REPO/.git" ]; then git clone --depth 1 https://github.com/github/dmca "$DMCA_REPO"; fi
if [ ! -d "$TRANSPARENCY_REPO/.git" ]; then git clone --depth 1 https://github.com/github/transparency "$TRANSPARENCY_REPO"; fi
if [ "${UPDATE:-0}" = "1" ]; then git -C "$DMCA_REPO" pull --ff-only; git -C "$TRANSPARENCY_REPO" pull --ff-only; fi
ln -sfn "$DMCA_REPO" "$WORK/repo"
ln -sfn "$TRANSPARENCY_REPO" "$WORK/transparency"
cd "$WORK"
export PYTHONPATH="$HERE"
echo "[1/8] parse file names";           python3 "$HERE/parse1.py"  > log_parse.txt
echo "[2/8] extract hints";              python3 "$HERE/extract.py" > log_extract.txt
echo "[3/8] normalize names";            python3 "$HERE/normalize.py" > log_normalize.txt
echo "[4/8] count repositories";         python3 "$HERE/urlcount.py" > log_urlcount.txt
echo "[5/8] candidate attribution";      python3 "$HERE/cand.py"  > log_cand.txt
echo "[6/8] merge rules";                python3 "$HERE/cand2.py" > log_cand2.txt
echo "[7/8] final attribution";          python3 "$HERE/rerank.py" > log_rerank.txt
echo "[8/8] build site data";            python3 "$HERE/build_site_data.py" "$SITE"
echo "done. Next: npm run build"
