"""hang.py LAN CTxx CTyy : xếp hàng quay trên GitHub, bỏ qua cảnh đã có trong /home/claude/gh"""
import json,sys,glob,os
l,a,b=int(sys.argv[1]),int(sys.argv[2][2:]),int(sys.argv[3][2:]); T=[f'CT{i}' for i in range(a,b+1)]; bo={}; n=0
for t in T:
    for f in sorted(glob.glob(f'san_xuat/canh/{t}/*.json')):
        k=int(f[-7:-5])
        if os.path.isdir(f'/home/claude/gh/{t}/{k:02d}'): bo.setdefault(t,[]).append(k)
        else: n+=1
assert 0<n<=250,n; json.dump(dict(tap=T,bo=bo,lan=l),open('san_xuat/hang.json','w')); print(n,'cảnh',bo)
