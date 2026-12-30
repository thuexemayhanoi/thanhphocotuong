#!/bin/bash
# Gom ảnh kiểm (PNG tạm) thành JPG trong evidence/. bash scripts/gom_bangchung.sh <thư mục nv> <bc> <mon> <cd> <bs> <cm> <kx> <tr>
set -e; E=evidence; mkdir -p $E/{nhan-vat,boi-canh,mon,chuyen-dong,bieu-cam,camera,ky-xao,trang-phuc}; f="ffmpeg -nostdin -loglevel error -y"
for p in $1/*_truoc.png; do k=$(basename $p _truoc.png); $f -i $1/${k}_truoc.png -i $1/${k}_nghieng34.png -i $1/${k}_ben.png -i $1/${k}_sau.png -i $1/${k}_dien.png -filter_complex hstack=5 -q:v 4 $E/nhan-vat/$k.jpg; done
for q in "$2 boi-canh" "$3 mon" "$5 bieu-cam" "$8 trang-phuc"; do set -- "$@"; d=${q% *}; for p in $d/*.png; do $f -i $p -q:v 4 $E/${q#* }/$(basename $p .png).jpg; done; done
for p in $4/*_0.png; do k=$(basename $p _0.png); $f -i $4/${k}_%d.png -vf tile=5x1 -frames:v 1 -q:v 4 $E/chuyen-dong/$k.jpg; done
for q in "$6 camera" "$7 ky-xao"; do d=${q% *}; for p in $d/*_0.png; do k=$(basename $p _0.png); $f -i $d/${k}_%d.png -vf tile=2x1 -frames:v 1 -q:v 4 $E/${q#* }/$k.jpg; done; done
