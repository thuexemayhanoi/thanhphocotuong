"""Hẹn giờ một tập lên @kydaiphongvan qua máy đăng có sẵn ở thuexemayhanoi/stickman-studio, nhánh yt-test.
python scripts/hen_gio.py CT02 --mp4 <file.mp4> --repo <bản sao stickman-studio ở nhánh yt-test>
Không giữ khóa nào: workflow bên đó tự mở khóa đã mã hóa. Video lên ở chế độ riêng tư, YouTube tự công khai đúng giờ. Trùng tiêu đề thì máy đăng tự từ chối."""
import argparse, json, os, re, shutil, subprocess, sys, tempfile
from datetime import datetime, timedelta, timezone
G = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); p = argparse.ArgumentParser(); p.add_argument('ma'); p.add_argument('--mp4', required=True); p.add_argument('--repo', required=True); a = p.parse_args()
assert re.fullmatch(r'CT\d\d', a.ma); D = f'{G}/san_xuat/phim/{a.ma}'; S = json.load(open(f'{D}/{a.ma}.json')); Q = json.load(open(f'{D}/{a.ma}.qa.json')); L = json.load(open(G+'/san_xuat/lich.json'))[a.ma]
assert Q['dat_ky_thuat'], 'chưa đạt kiểm tra kỹ thuật'; assert not L.get('video_id'), f"đã đăng: {L['video_id']}"; assert os.path.getsize(a.mp4) < 98e6, 'file quá 98 MB'
when = datetime.fromisoformat(L['gio']); assert when > datetime.now(timezone.utc)+timedelta(hours=1), 'giờ hẹn đã qua hoặc quá sát'
git = lambda *c, d=a.repo: subprocess.run(['git', *c], cwd=d, check=True, capture_output=True, text=True).stdout.strip()
git('fetch', '-q', 'origin', 'yt-test'); git('checkout', '-q', 'yt-test'); git('merge', '-q', '--ff-only', 'origin/yt-test'); assert not git('status', '--porcelain'), 'bản sao còn thay đổi chưa lưu'
B = f'tt-{a.ma.lower()}'; url = git('remote', 'get-url', 'origin')
co_san = bool(git('ls-remote', '--heads', 'origin', B))  # lần trước đã đưa tệp tạm lên thì dùng lại, không ghi đè
with tempfile.TemporaryDirectory() as T:
    git('init', '-q', '-b', B, d=T); shutil.copy(a.mp4, f'{T}/{a.ma}.mp4'); shutil.copy(f'{D}/{a.ma}.jpg', f'{T}/{a.ma}.jpg'); git('add', '-A', d=T); git('-c', f"user.name={git('config', 'user.name')}", '-c', f"user.email={git('config', 'user.email')}", 'commit', '-qm', f'Tệp tạm để đăng {a.ma} Tiểu Tốt Giang Hồ', d=T); co_san or git('push', '-q', url, f'{B}:refs/heads/{B}', d=T)
R = dict(action='upload', channel='@kydaiphongvan', files_branch=B, items=[dict(clip=a.ma+'.mp4', thumbnail=a.ma+'.jpg', title=S['title'], description=S['description'], category=S['categoryId'], publishAt=L['gio'], tags=S['tags'], language='vi')])
json.dump(R, open(a.repo+'/yt_test/request.json', 'w'), ensure_ascii=False, indent=1); git('add', 'yt_test/request.json'); git('commit', '-qm', f"Kỳ Đài Phong Vân: đăng và hẹn {when:%H:%M %d/%m} Tiểu Tốt Giang Hồ {a.ma} (chủ kênh yêu cầu 31/12)"); 
try: git('push', '-q', 'origin', 'yt-test')
except subprocess.CalledProcessError: git('reset', '-q', '--hard', 'origin/yt-test'); print('Phiên khác vừa gửi lệnh trước, chờ rồi thử lại'); sys.exit(3)  # chỉ bỏ lệnh của mình, chưa lên mạng
print('Đã gửi lệnh đăng', a.ma, L['gio'], git('rev-parse', 'HEAD'))
