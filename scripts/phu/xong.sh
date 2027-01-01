#!/bin/bash
# xong.sh CTxx RUN : tải cảnh từ GitHub, làm bìa, ghép, tờ xem nhanh
set -e; c=$1; r=$2; D=/home/claude/gh/$c; mkdir -p $D; cd /home/claude/thanhphocotuong
for f in san_xuat/canh/$c/*.json; do n=$(basename $f .json); [ -d $D/$n ] && continue; t=$(mktemp -d); gh run download $r -R thuexemayhanoi/thanhphocotuong -n k-$c-$((10#$n)) -D $t; mv $t/$c/$n $D/; done
[ -f san_xuat/phim/$c/$c.jpg ] || bash /tmp/run.sh scripts/tap.py bia $c --ra /home/claude/gh | grep bìa
bash /tmp/run.sh scripts/tap.py ghep $c --ra /home/claude/gh | tail -3
ffmpeg -v error -y -i $D/$c.mp4 -vf "fps=1/2.7,scale=170:-1,tile=15x4" -frames:v 1 /tmp/s_$c.jpg; ls -la $D/$c.mp4
python3 scripts/phu/soi.py $c
