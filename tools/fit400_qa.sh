#!/bin/bash
# dùng: tools/fit400_qa.sh P04 …  Đạt khi: <400 OK, dur bằng nhau, audio_same OK, decode_errors 0, SSIM All ≥ 0.985.
# kiểm bản nén: < 400 MiB, thời lượng = gốc, giải mã hết không lỗi, gói tiếng y hệt gốc, SSIM hình so với gốc
cd /home/user/su-viet-2d
for fid in "$@"; do
  src=out/films/$fid/$fid.mp4; dst=out/gui50/fit/$fid.mp4
  sz=$(stat -c %s $dst); d1=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $src); d2=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $dst)
  a1=$(ffmpeg -v error -i $src -map 0:a -c copy -f md5 - ); a2=$(ffmpeg -v error -i $dst -map 0:a -c copy -f md5 -)
  err=$(ffmpeg -v error -i $dst -f null - 2>&1 | wc -l)
  ssim=$(ffmpeg -v info -i $dst -i $src -lavfi "[0:v][1:v]ssim" -f null - 2>&1 | grep -o "All:[0-9.]*" | tail -1)
  echo "$fid  $((sz/1048576)) MiB (<400: $([ $sz -lt 419430400 ] && echo OK || echo FAIL))  dur $d1 → $d2  audio_same: $([ "$a1" = "$a2" ] && echo OK || echo FAIL)  decode_errors: $err  SSIM $ssim"
done
