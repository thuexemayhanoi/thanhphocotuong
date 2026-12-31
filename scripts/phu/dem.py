import sys,re;sys.path.insert(0,'scripts');import tap as T
for m in sys.argv[1:]:
    X=T.doc(m);n=[x for c in X['canh'] for x in c['nhip']];w=sum(len(re.findall(r'\w+',x['loi'])) for x in n if x['loi']);k=sum(1 for x in n if x['loi']);s=sum(x['dai'] or 0 for x in n)
    print(m,w,'chữ',k,'câu lặng',round(s,1),'≈ giây',round(w/4.85+k*.24+s+len(X['canh'])*.35,1), len(X['seo']['TIEUDE']), [ (x['so'],x['loi']) for x in n if x['loi'] and len(x['loi'])>95])
