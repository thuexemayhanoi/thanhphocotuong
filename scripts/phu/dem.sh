R=thuexemayhanoi/thanhphocotuong
for r in $@; do gh api --paginate "repos/$R/actions/runs/$r/jobs?per_page=100" --jq '.jobs[]|[.name,.status,(.conclusion//"-")]|@tsv' > /tmp/j$$; J=/tmp/j$$ python3 - $r <<'P'
import os,re,collections,sys
D=collections.defaultdict(lambda:[0,0]); S=collections.Counter()
for l in open(os.environ["J"]):
    n,s,c=l.rstrip().split('\t'); S[s+('/'+c if c!='-' else '')]+=1; t=re.search(r'quay \((CT\d\d)',n)
    if t: D[t[1]][1]+=1; D[t[1]][0]+=c=='success'
print(sys.argv[1],dict(S),{k:f'{a}/{b}' for k,(a,b) in D.items() if a<b or 1})
P
done
