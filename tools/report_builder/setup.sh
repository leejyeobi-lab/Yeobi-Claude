#!/usr/bin/env bash
# 리포트 빌더 1회 설치: 파이썬 차트 라이브러리, 한글 폰트, Playwright(Chromium)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
CACHE="$HERE/.cache"; mkdir -p "$CACHE/fonts"

python3 -m pip install --quiet matplotlib pillow numpy

# HTML용 웹폰트 (Noto Sans KR, @fontsource)
if [ ! -f "$CACHE/fonts/package/400.css" ]; then
  (cd "$CACHE/fonts" && npm pack --silent @fontsource/noto-sans-kr >/dev/null && tar xzf fontsource-noto-sans-kr-*.tgz)
fi

# 차트(matplotlib)용 TTF (Noto Sans KR Regular/Bold)
mkdir -p "$HOME/.fonts"
for u in PbyxFmXiEBPT4ITbgNA5Cgms3VYcOA-vvnIzzg01eLQ PbyxFmXiEBPT4ITbgNA5Cgms3VYcOA-vvnIzzuoyeLQ; do
  [ -f "$HOME/.fonts/NotoSansKR-$u.ttf" ] || curl -fsSL -o "$HOME/.fonts/NotoSansKR-$u.ttf" "https://fonts.gstatic.com/s/notosanskr/v40/$u.ttf"
done
fc-cache -f >/dev/null 2>&1 || true
rm -rf "$HOME/.cache/matplotlib" 2>/dev/null || true

# Playwright: 이미 쓸 수 있으면 건너뜀
if ! (cd "$HERE" && node -e "require('playwright')" 2>/dev/null); then
  (cd "$HERE" && npm install --silent --no-save playwright && npx playwright install chromium)
fi
echo "setup ok"
