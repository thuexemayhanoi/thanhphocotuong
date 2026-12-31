# xem thử: mỗi góc máy một khung giữa đoạn
import sys,json,glob,subprocess
ma=sys.argv[1]; W=[int(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 and sys.argv[2] else None
for f in sorted(glob.glob(f'san_xuat/canh/{ma}/*.json')):
    c=int(f[-7:-5]); 
    if W and c not in W: continue
    K=json.load(open(f)); k=sorted({int((m['t'][0]*.4+min(m['t'][1],K['dai'])*.6)*15) for m in K['may']})
    subprocess.run(['bash','/tmp/run.sh','scripts/tap.py','quay',ma,'--canh',str(c),'--khung',','.join(map(str,k)),'--ra',sys.argv[3] if len(sys.argv)>3 else '/home/claude/thu','--w','216','--h','384','--spp','3'])
