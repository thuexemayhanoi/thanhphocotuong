"""Thu lời cho một tập bằng VieNeu-TTS offline, nghe lại bằng Whisper, đọc lại tới khi rõ. ~/.vieneu-tts/venv/bin/python scripts/tap_giong.py CT01 [CT02 …]
Ra: audio/thoai/tap/<mã lời>.ogg, bảng nghe lại: audio/thoai/tap/nghe.json. Lời đã có thì bỏ qua, nên chạy lại chỉ đọc câu mới."""
import sys, os, json, re, unicodedata, difflib, subprocess, glob, tempfile
os.environ.setdefault('VIENEU_HOME', '/root/.vieneu-tts'); os.environ['HF_HOME'] = os.environ['VIENEU_HOME']+'/hf'; os.environ['HF_HUB_OFFLINE'] = '1'
import numpy as np, soundfile as sf
from vieneu import Vieneu
from faster_whisper import WhisperModel
G = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); PY = os.environ.get('B3D', '/home/claude/b3d/bin/python'); O = G+'/audio/thoai/tap'; os.makedirs(O+'/wav', exist_ok=True)
m = WhisperModel(glob.glob(os.environ['HF_HOME']+'/hub/models--Systran--faster-whisper-small/snapshots/*')[0], device='cpu', compute_type='int8', cpu_threads=2); tts = Vieneu(mode='v3turbo')
SO = 'không một hai ba bốn năm sáu bảy tám chín mười'.split()  # Whisper hay viết số bằng chữ số
def n(s): s = re.sub(r'\d+', lambda q: SO[int(q[0])] if int(q[0]) <= 10 else q[0], s.lower()); return re.findall(r'\w+', ''.join(c for c in unicodedata.normalize('NFD', s.replace('đ', 'd')) if unicodedata.category(c) != 'Mn'))
nghe = json.load(open(O+'/nghe.json')) if os.path.exists(O+'/nghe.json') else {}
for ma in sys.argv[1:]:
    L = [json.loads(l) for l in subprocess.run([PY, G+'/scripts/tap.py', 'loi', ma], capture_output=True, text=True, check=True).stdout.splitlines() if l.startswith('{')]; yeu = []
    for l in L:
        f = f"{O}/{l['id']}.ogg"
        if not os.path.exists(f):
            tot = (-1, None, '')
            with tempfile.TemporaryDirectory() as T:
                for seed, cham in ((3, 1), (7, 1), (19, 1), (31, .92), (43, .92)):
                    np.random.seed(seed); x = np.asarray(tts.infer(l['text'], voice=tts.get_preset_voice(l['voice']), apply_watermark=False, temperature=.7), np.float32); sf.write(T+'/g.wav', x, 48000, subtype='PCM_16'); subprocess.run([PY, G+'/engine/am/giong.py', '--tep', T+'/g.wav', T+'/r.wav', l['text'], l['voice'], str(l['cao']), str(cham)], check=True, capture_output=True)
                    t = ' '.join(s.text for s in m.transcribe(T+'/r.wav', language='vi', beam_size=5)[0]); d = difflib.SequenceMatcher(None, n(l['text']), n(t)).ratio()
                    if d > tot[0]+.01: tot = (d, open(T+'/r.wav', 'rb').read(), t)
                    if d >= (.88 if cham == 1 else .8): break
                open(T+'/c.wav', 'wb').write(tot[1]); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', T+'/c.wav', '-c:a', 'libvorbis', '-q:a', '4', f], check=True); w = f"{O}/wav/{l['id']}.wav"; os.path.exists(w) and os.remove(w)
            nghe[l['id']] = dict(tap=ma, loi=l['text'], giong=l['voice'], khop=round(tot[0], 2), may_nghe=tot[2].strip()); json.dump(nghe, open(O+'/nghe.json', 'w'), ensure_ascii=False, indent=1)
        q = nghe.get(l['id'], {}); (q.get('khop', 1) < .8) and yeu.append((q['khop'], l['text'], q['may_nghe']))
    print(ma, len(L), 'câu; máy nghe chưa rõ:', len(yeu), flush=True); [print('   ', *y, sep=' | ') for y in yeu]
