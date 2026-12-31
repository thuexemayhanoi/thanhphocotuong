"""doi.py CTxx "chữ trong cảnh A" "chữ trong cảnh B" : dời cảnh chứa A lên ngay trước cảnh chứa B"""
import sys, re
p = f'/home/claude/thanhphocotuong/san_xuat/tap/{sys.argv[1]}.txt'; q = re.split(r'(?m)^(?=CANH )', open(p).read()); q = [x.rstrip()+'\n\n' for x in q]
a = [x for x in q if sys.argv[2] in x]; assert len(a) == 1, a; q.remove(a[0]); i = [k for k, x in enumerate(q) if sys.argv[3] in x]; assert len(i) == 1, i
q.insert(i[0], a[0]); open(p, 'w').write(''.join(q).rstrip()+'\n')
