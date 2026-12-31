#!/bin/bash
# tuan.sh: đăng lần lượt các tập đã duyệt trong /tmp/duoc (mỗi dòng một tập). Chỉ được chạy MỘT bản.
# Google báo hết lượt đăng trong ngày (HTTP 429, chưa mở phiên nên chưa có gì lên kênh) thì nghỉ tới 15:05 giờ VN rồi đăng lại.
cd /home/claude/thanhphocotuong; touch /tmp/duoc; exec 9>/tmp/tuan.khoa; flock -n 9 || { echo 'đã có một bản đang chạy'; exit 1; }
co() { python3 -c "import json,sys;sys.exit(0 if json.load(open('san_xuat/lich.json'))['$1']['video_id'] else 1)"; }
while :; do for c in $(cat /tmp/duoc); do [ $(date +%s) -lt $(cat /tmp/nghi_toi 2>/dev/null || echo 0) ] && break
co $c && continue; [ -f /tmp/dang_$c.hong ] && continue
bash scripts/phu/dang.sh $c /home/claude/gh/$c/$c.mp4 >/tmp/dang_$c.out 2>&1 9>&-; co $c && continue
if grep -q 'rateLimitExceeded' /tmp/dang_$c.out && grep -q 'Video Uploads per day\|Mở phiên đăng\|hiên đăng' /tmp/dang_$c.out; then
python3 -c "
import datetime as D;z=D.timezone(D.timedelta(hours=7));n=D.datetime.now(z);t=n.replace(hour=15,minute=5,second=0)
print(int((t if t>n else t+D.timedelta(days=1)).timestamp()))" >/tmp/nghi_toi; else touch /tmp/dang_$c.hong; fi
done; sleep 15; done
