#!/bin/bash
# Nén bản lưu trữ H.265 cho từng phim (hình x265 CRF, tiếng giữ nguyên) rồi kiểm.
# dùng: tools/archive_h265.sh P01 P02 …   → out/archive/"Pxx - <ten>.mp4"
# Đạt khi: thời lượng bằng gốc, gói tiếng y hệt gốc, 0 lỗi giải mã, SSIM All ≥ 0.98. Không đạt CRF 24 thì thử lại CRF 21.
cd "$(dirname "$0")/.." || exit 1
mkdir -p out/archive
for fid in "$@"; do
  src=out/films/$fid/$fid.mp4
  [ -f "$src" ] || { echo "$fid THIẾU $src"; continue; }
  ten=$(python3 -c "import json;d=json.load(open('data/films.json',encoding='utf-8'));fl=d.get('films',d);fl=fl if isinstance(fl,list) else list(fl.values());print([f['ten'] for f in fl if f['id']=='$fid'][0])")
  dst="out/archive/$fid - $ten.mp4"
  for crf in 24 21; do
    ffmpeg -v error -y -i "$src" -map 0:v:0 -map 0:a:0 -c:v libx265 -preset medium -crf $crf -tag:v hvc1 -pix_fmt yuv420p \
      -x265-params log-level=error -c:a copy -map_metadata 0 -movflags +faststart "$dst" || { echo "$fid LỖI ffmpeg"; continue 2; }
    d1=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$src"); d2=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$dst")
    a1=$(ffmpeg -v error -i "$src" -map 0:a -c copy -f md5 -); a2=$(ffmpeg -v error -i "$dst" -map 0:a -c copy -f md5 -)
    err=$(ffmpeg -v error -i "$dst" -f null - 2>&1 | wc -l)
    ssim=$(ffmpeg -v info -i "$dst" -i "$src" -lavfi "[0:v][1:v]ssim" -f null - 2>&1 | grep -o "All:[0-9.]*" | tail -1 | cut -d: -f2)
    ok=$(python3 -c "print(abs($d1-$d2)<0.05 and '$a1'=='$a2' and $err==0 and float('${ssim:-0}')>=0.98)")
    echo "$fid crf$crf $(( $(stat -c %s "$dst") / 1048576 )) MiB (gốc $(( $(stat -c %s "$src") / 1048576 ))) dur $d1→$d2 audio_same $([ "$a1" = "$a2" ] && echo OK || echo FAIL) decode_err $err SSIM $ssim → $([ "$ok" = True ] && echo ĐẠT || echo KHÔNG_ĐẠT)"
    [ "$ok" = True ] && break
  done
done
