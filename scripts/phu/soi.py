"""soi.py CTxx … : tìm khung máy quay chui vào vật (đen hoặc gần như một màu) mà QA khung đen bỏ sót vì quá ngắn"""
import sys,glob,json
import numpy as np
from PIL import Image
for e in sys.argv[1:]:
    for d in sorted(glob.glob(f'/home/claude/gh/{e}/[0-9][0-9]')):
        F=sorted(glob.glob(d+'/*.jpg'))[::3]; X=[]
        for f in F:
            im=Image.open(f); im.draft('L',(68,120)); a=np.asarray(im.convert('L').resize((34,60)),float)
            if a.std()<14 or a.mean()<14: X.append((int(f[-9:-4]),round(a.mean()),round(a.std())))
        if X:
            K=json.load(open(f'san_xuat/canh/{e}/{d[-2:]}.json')) if glob.glob(f'san_xuat/canh/{e}/{d[-2:]}.json') else json.load(open(glob.glob(f'san_xuat/canh/{e}/*{d[-2:]}.json')[0]))
            m=[q['ma'] for q in K['may'] if q['t'][0]*15<=X[0][0]<=q['t'][1]*15]
            print(e,d[-2:],K['boi_canh'],m,X[:4],len(X))
