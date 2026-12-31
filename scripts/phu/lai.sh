#!/bin/bash
# lai.sh CTxx RUN n [n2 …] : quay lại vài cảnh ngay trên máy này rồi ghép lại tập
c=$1; r=$2; shift 2; cd /home/claude/thanhphocotuong; D=/home/claude/gh; mkdir -p $D/r $D/cu
bash /tmp/run.sh scripts/tap.py dung $c | tail -1
for n in $@; do k=$(printf %02d $n); rm -rf $D/r/$c/$k
bash /tmp/run.sh scripts/tap.py quay $c --canh $n --ra $D/r --w 540 --h 960 --spp 4 >/tmp/lai_$c$k.log 2>&1
python3 - $D/r/$c/$k <<'P'
import glob,os,sys
from PIL import Image
for f in glob.glob(sys.argv[1]+'/*.png'): Image.open(f).convert('RGB').save(f[:-4]+'.jpg',quality=94,subsampling=0); os.remove(f)
P
a=$(ls $D/$c/$k | wc -l); b=$(ls $D/r/$c/$k | wc -l); [ $a = $b ] || { echo "cảnh $k lệch số khung $a/$b"; exit 1; }
rm -rf $D/cu/$c-$k; mv $D/$c/$k $D/cu/$c-$k; mv $D/r/$c/$k $D/$c/$k; done
rm -f $D/$c/$c.mp4; bash scripts/phu/xong.sh $c $r
