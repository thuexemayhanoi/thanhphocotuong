cd /home/claude/thanhphocotuong
for c in $1; do bash scripts/phu/xong.sh $c $2 >/tmp/xong_$c.log 2>&1; echo $c >>/tmp/xong_ds; done
