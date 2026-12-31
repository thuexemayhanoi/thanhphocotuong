#!/bin/bash
# quaynha.sh CTxx … : quay từng cảnh ngay trên máy này, dừng giữa chừng thì lần sau làm tiếp; đủ cảnh thì ghép
cd /home/claude/thanhphocotuong; D=/home/claude/gh; mkdir -p $D/r
for c in $@; do mkdir -p $D/$c
for f in san_xuat/canh/$c/*.json; do n=$(basename $f .json); [ -d $D/$c/$n ] && continue; rm -rf $D/r/$c/$n
bash /tmp/run.sh scripts/tap.py quay $c --canh $((10#$n)) --ra $D/r --w 540 --h 960 --spp 4 >/tmp/nha_$c$n.log 2>&1 || { echo "$c/$n lỗi" >>/tmp/nha_loi; continue; }
python3 - $D/r/$c/$n <<'P'
import glob,os,sys
from PIL import Image
for f in glob.glob(sys.argv[1]+'/*.png'): Image.open(f).convert('RGB').save(f[:-4]+'.jpg',quality=94,subsampling=0); os.remove(f)
P
mv $D/r/$c/$n $D/$c/$n; echo "$(date +%H:%M) $c/$n" >>/tmp/nha_ds; done
[ -f $D/$c/$c.mp4 ] || { bash scripts/phu/xong.sh $c 0 >/tmp/xong_$c.log 2>&1; echo $c >>/tmp/xong_ds; }; done
