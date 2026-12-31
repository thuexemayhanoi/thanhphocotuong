# them.py CTxx file : chèn các cảnh trong file; mỗi khối bắt đầu bằng "@n" = chèn trước cảnh thứ n (đánh số theo bản gốc)
import sys,re
p=f'/home/claude/thanhphocotuong/san_xuat/tap/{sys.argv[1]}.txt'; s=open(p).read(); q=re.split(r'(?m)^(?=CANH )',s)
K=re.split(r'(?m)^@(\d+)\s*$',open(sys.argv[2]).read())[1:]; D={}
for n,b in zip(K[::2],K[1::2]): D.setdefault(int(n),[]).append(b.strip()+'\n\n')
r=[q[0]]
for i,c in enumerate(q[1:],1): r+=D.get(i,[]); r.append(c.rstrip()+'\n\n')
r+=[x for n in D if n>len(q)-1 for x in D[n]]; open(p,'w').write(''.join(r).rstrip()+'\n')
