# đăng theo danh sách "được phép" /tmp/duoc, mỗi dòng một tập
cd /home/claude/thanhphocotuong; touch /tmp/duoc
while :; do for c in $(cat /tmp/duoc); do grep -A3 "\"$c\"" san_xuat/lich.json | grep -q 'video_id": "' || { [ -f /tmp/dang_$c.hong ] && continue; bash scripts/phu/dang.sh $c /home/claude/gh/$c/$c.mp4 >/tmp/dang_$c.out 2>&1; grep -A3 "\"$c\"" san_xuat/lich.json | grep -q 'video_id": "' || touch /tmp/dang_$c.hong; }; done; sleep 15; done
