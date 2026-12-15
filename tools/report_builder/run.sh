#!/usr/bin/env bash
# 사용법: bash tools/report_builder/run.sh <보고서 폴더명> <출력 PDF 경로>
# 예:     bash tools/report_builder/run.sh fed2027 reports/20261215_Fed_2027_Outlook.pdf
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; ROOT="$(cd "$HERE/../.." && pwd)"
NAME="$1"; OUT_PDF="$(realpath -m "$2")"
CACHE="$HERE/.cache"; CH="$CACHE/charts/$NAME"; OUT="$CACHE/out/$NAME"
[ -f "$CACHE/fonts/package/400.css" ] || { echo "먼저 bash $HERE/setup.sh 실행"; exit 1; }
python3 -I "$HERE/$NAME/make_charts.py" "$ROOT/tools/jy-chart-kit" "$CH"
python3 -I "$HERE/$NAME/build.py" "$OUT" "$CACHE/fonts/package" "$CH"
(cd "$HERE" && node render.js "$OUT/report.html" "$OUT_PDF")
pdfinfo "$OUT_PDF" 2>/dev/null | grep Pages || true
echo "saved: $OUT_PDF"
