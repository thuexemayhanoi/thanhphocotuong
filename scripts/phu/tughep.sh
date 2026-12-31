#!/bin/bash
# tughep.sh RUN … : cứ 5 phút xem các lượt quay, tập nào đủ cảnh thì tự tải và ghép (chưa đăng; đăng phải được duyệt vào /tmp/duoc)
cd /home/claude/thanhphocotuong; touch /tmp/xong_ds
while :; do for r in $@; do
for c in $(bash scripts/phu/dem.sh $r | grep -o "'CT[0-9]*': '[0-9]*/[0-9]*'" | tr -d "':" | awk '{split($2,a,"/"); if(a[1]==a[2]) print $1}'); do
grep -qx $c /tmp/xong_ds && continue; bash scripts/phu/xong.sh $c $r >/tmp/xong_$c.log 2>&1 && echo $c >>/tmp/xong_ds || echo "$(date +%H:%M) $c ghép lỗi" >>/tmp/ghep_loi; done; done; sleep 300; done
