#!/bin/bash
# dùng: tools/fit400.sh P04 P07 …  → out/gui50/fit/Pxx.mp4 (bản để gửi qua chat, giới hạn 400 MiB). Không thay bản gốc out/films/Pxx/Pxx.mp4.
# nén lại luồng hình (x264 slow, 2 lượt) để file < 392 MiB; tiếng giữ nguyên (stream copy)
set -e
cd /home/user/su-viet-2d
for fid in "$@"; do
  src=out/films/$fid/$fid.mp4; od=out/gui50/fit; mkdir -p $od; dst=$od/$fid.mp4; lg=$od/${fid}_pass
  dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $src)
  abr=$(ffprobe -v error -select_streams a:0 -show_entries stream=bit_rate -of csv=p=0 $src)
  vk=$(python3 -c "print(int(392*8*1048576/$dur/1000 - $abr/1000 - 6))")
  echo "$(date -u +%H:%M:%S) $fid dur=$dur audio=$abr video_target=${vk}k"
  ffmpeg -v error -y -i $src -map 0:v:0 -c:v libx264 -preset slow -b:v ${vk}k -pass 1 -passlogfile $lg -an -f null /dev/null
  ffmpeg -v error -y -i $src -map 0:v:0 -map 0:a:0 -c:v libx264 -preset slow -b:v ${vk}k -pass 2 -passlogfile $lg \
     -pix_fmt yuv420p -profile:v high -c:a copy -map_metadata 0 -movflags +faststart $dst
  rm -f ${lg}*
  echo "$(date -u +%H:%M:%S) $fid xong $(( $(stat -c %s $dst) / 1048576 )) MiB"
done
