"""lay_giong.py RUN CTxx … : tải lời đã thu trên GitHub về audio/thoai/tap và gộp nghe.json"""
import sys, json, subprocess, tempfile, glob, os, shutil
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../audio/thoai/tap'); r = sys.argv[1]
for t in sys.argv[2:]:
    with tempfile.TemporaryDirectory() as T:
        if subprocess.run(['gh', 'run', 'download', r, '-R', 'thuexemayhanoi/thanhphocotuong', '-n', 'g-'+t, '-D', T], capture_output=True).returncode: print(t, 'chưa có'); continue
        for f in glob.glob(T+'/*.ogg'):
            if not os.path.exists(f'{O}/{os.path.basename(f)}'): shutil.copy(f, O)
        N = json.load(open(O+'/nghe.json')); M = json.load(open(T+'/nghe.json')); N.update({k: v for k, v in M.items() if k not in N}); json.dump(N, open(O+'/nghe.json', 'w'), ensure_ascii=False, indent=1)
        print(t, len(M), 'câu; dưới .8:', [(v['khop'], v['loi'], v['may_nghe']) for v in M.values() if v['khop'] < .7])
