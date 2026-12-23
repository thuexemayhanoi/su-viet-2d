#!/bin/bash
# Lưu bản H.265 (out/archive/"Pxx - <ten>.mp4", đã ĐẠT archive_h265.sh) vào repo riêng tư thuexemayhanoi/luuphim, nhánh claude/luu-phim.
# Mỗi phim: phim/Pxx/"Pxx - <ten>.mp4.part00..NN" (90 MB, GitHub chặn file >100 MB) + .sha256 của file đầy đủ.
# Ghép lại: Windows  copy /b "Pxx - ....mp4.part*" "Pxx.mp4"   ·   Mac/Linux  cat *.part* > Pxx.mp4
# dùng: tools/push_luuphim.sh [--xoa-archive] P01 P02 …   (clone tạm, chỉ tải thư mục của phim đang lưu → ít tốn ổ)
cd "$(dirname "$0")/.." || exit 1
XOA=0; [ "$1" = "--xoa-archive" ] && { XOA=1; shift; }
URL=https://github.com/thuexemayhanoi/luuphim; BR=claude/luu-phim; LP=$(mktemp -d)/luuphim
for fid in "$@"; do
  f=$(ls out/archive/"$fid - "*.mp4 2>/dev/null | head -1); [ -n "$f" ] || { echo "$fid THIẾU bản archive"; continue; }
  name=$(basename "$f")
  rm -rf "$LP"; git clone -q --depth 1 --filter=blob:none --no-checkout -b $BR $URL "$LP" || { echo "$fid LỖI clone"; continue; }
  ( cd "$LP" && git sparse-checkout set --no-cone "/phim/$fid/" && git checkout -q $BR ) || { echo "$fid LỖI checkout"; continue; }
  ( cd "$LP" && git rm -rq --ignore-unmatch "phim/$fid" ; mkdir -p "phim/$fid" )
  split -b 90M -d -a 2 "$f" "$LP/phim/$fid/$name.part"
  ( cd "$(dirname "$f")" && sha256sum "$name" ) > "$LP/phim/$fid/$name.sha256"
  ok=0
  for t in 1 2 3 4 5; do
    ( cd "$LP" && git add -A "phim/$fid" && { git diff --cached --quiet || git commit -q -m "$fid – ${name%.mp4} (H.265, cắt phần 90 MB)"; } ) || break
    if ( cd "$LP" && git push -q origin $BR 2>/dev/null ); then ok=1; break; fi
    sleep $((t*7)); ( cd "$LP" && git fetch -q --depth 1 origin $BR && git reset -q --mixed FETCH_HEAD )
  done
  if [ $ok = 1 ] && [ "$(cd "$LP" && git ls-remote origin refs/heads/$BR | cut -f1)" = "$(cd "$LP" && git rev-parse HEAD)" ]; then
    echo "$fid ĐÃ LƯU $(ls "$LP/phim/$fid" | grep -c part) phần, $(( $(stat -c %s "$f")/1048576 )) MiB, sha $(cut -c1-12 "$LP/phim/$fid/$name.sha256"), commit $(cd "$LP" && git rev-parse --short HEAD)"
    [ $XOA = 1 ] && rm -f "$f"
  else echo "$fid LỖI push"; fi
  rm -rf "$LP"
done
