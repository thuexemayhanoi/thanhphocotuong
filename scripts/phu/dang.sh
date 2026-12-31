#!/bin/bash
# dang.sh CTxx MP4 : chờ hàng đăng trống, hẹn giờ, chờ kết quả, ghi mã video
S=thuexemayhanoi/stickman-studio; c=$1; cd /home/claude/thanhphocotuong
grep -A3 "\"$c\"" san_xuat/lich.json | grep -q 'video_id": "' && { echo "$c đã có mã video, không đăng lại"; exit 0; }
while :; do
until [ "$(gh run list -R $S -L 10 --json status --jq '[.[]|select(.status!="completed")]|length')" = 0 ]; do sleep 20; done
python3 scripts/hen_gio.py $c --mp4 $2 --repo /home/claude/stickman-studio; k=$?
[ $k = 0 ] && break; [ $k = 3 ] || exit 1; sleep 30
done
sha=$(git -C /home/claude/stickman-studio rev-parse yt-test); sleep 15
r=$(gh run list -R $S -c $sha -L 1 --json databaseId --jq '.[0].databaseId'); echo "run $r"
until [ "$(gh run view $r -R $S --json status --jq .status)" = completed ]; do sleep 20; done
gh run view $r -R $S --log | grep -E "studio.youtube|ghi nhận|ảnh bìa|processed|❌|⚠|rror" | cut -c60-300 | tee /tmp/dang_$c.log
id=$(grep -oP 'youtube.com/video/\K[\w-]{11}' /tmp/dang_$c.log | head -1)
[ -n "$id" ] && python3 - $c $id <<'P'
import json,sys
p='san_xuat/lich.json'; L=json.load(open(p)); L[sys.argv[1]]['video_id']=sys.argv[2]; json.dump(L,open(p,'w'),indent=1); print(sys.argv[1], L[sys.argv[1]])
P
