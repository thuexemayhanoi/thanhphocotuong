#!/bin/bash
# thay.sh CTxx RUN n… : quay sẵn vài cảnh tại máy (thay cho bản trên GitHub), rồi tải phần còn lại và ghép
c=$1; r=$2; shift 2; cd /home/claude/thanhphocotuong; D=/home/claude/gh; mkdir -p $D/$c $D/cu $D/r
bash /tmp/run.sh scripts/tap.py dung $c | tail -1
for n in $@; do k=$(printf %02d $n); rm -rf $D/r/$c/$k
bash /tmp/run.sh scripts/tap.py quay $c --canh $n --ra $D/r --w 540 --h 960 --spp 4 >/tmp/thay_$c$k.log 2>&1 || exit 1
python3 - $D/r/$c/$k san_xuat/canh/$c $k <<'P' || exit 1
import glob,os,sys,json
from PIL import Image
for f in glob.glob(sys.argv[1]+'/*.png'): Image.open(f).convert('RGB').save(f[:-4]+'.jpg',quality=94,subsampling=0); os.remove(f)
K=json.load(open([f for f in glob.glob(sys.argv[2]+'/*.json') if f[-7:-5]==sys.argv[3]][0])); n=len(os.listdir(sys.argv[1])); m=K['dai']*15; print(sys.argv[3],n,'khung /',m); sys.exit(abs(n-m)>2)
P
[ -d $D/$c/$k ] && { a=$(ls $D/$c/$k | wc -l); b=$(ls $D/r/$c/$k | wc -l); [ $a = $b ] || { echo "cảnh $k lệch $a/$b"; exit 1; }; rm -rf $D/cu/$c-$k; mv $D/$c/$k $D/cu/$c-$k; }
mv $D/r/$c/$k $D/$c/$k; done
rm -f $D/$c/$c.mp4; bash scripts/phu/xong.sh $c $r
