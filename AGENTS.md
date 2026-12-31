# Quy tắc làm việc trong repo

## Nguyên tắc cố định
- Phong cách: hoạt hình 3D chibi cổ trang, khối bo góc, vật liệu PBR. Không đội quân cờ lên đầu. Giữ nhận diện 50 nhân vật trong `nhan-vat/`, không thiết kế lại khi chưa được duyệt.
- Không ghi đè hay xóa ảnh gốc trong `nhan-vat/`.
- Không sửa các repo nguồn. Kho xalo2097 cấm chuyển tệp sang kênh khác, kho cotuong-clip có thông báo bản quyền riêng, nên ở đây mọi tài sản được dựng mới bằng mã.
- Không commit khóa bí mật, model giọng đọc, cache, khung hình render (`out/`, `*.png` tạm).
- Không thuê GPU, không gọi API trả phí. Render bằng Cycles trên CPU.
- Một mã tài sản là một thiết kế riêng. Đổi màu hay đổi tên không tính là tài sản mới.
- Không ghi PASS khi thiếu ảnh kiểm. Âm thanh chưa có người nghe thì giữ HOLD dù số đo đạt.

## Tiếng (chủ kênh yêu cầu 31/12/2026)
- Lời luôn đứng trước, nhạc nền phải nhỏ. `scripts/ghep.py` đặt nhạc thấp hơn lời 24 dB khi có người nói và 15 dB khi nghỉ, đo ở dải tiếng nói; dưới 20 dB thì dừng, không xuất phim.
- Giọng theo công thức kênh bi-video: khoảng 5,08 chữ mỗi giây, nghỉ trong câu tối đa 0,26 giây, −15 LUFS. Chạy `python engine/am/giong.py` sau khi có WAV mới từ TTS. Bản gốc giữ ở `audio/thoai/goc/`.
- Tăng tốc tối đa 1,25 lần. Whisper nghe không ra lời thì đọc lại bằng seed khác, không tăng tốc thêm.
- Đổi tốc độ lời là phải quay lại các khung có người nói để khớp môi.
- Chỉ sửa tiếng, giữ hình: `python scripts/ghep.py CL01 --tieng 1`.

## Nơi đặt đồ
| Thư mục | Nội dung |
|---|---|
| `engine/kq/` | Nhân vật, xương, khuôn mặt, đạo cụ, kiến trúc, bối cảnh, chuyển động, máy quay, kỹ xảo, dựng phim |
| `engine/am/` | Tổng hợp SFX và nhạc |
| `characters/` | 50 nhân vật và 46 bộ đồ tách rời, GLB nén gzip |
| `audio/`, `music/` | SFX, giọng mẫu, thoại clip, nhạc nền, số đo |
| `environments/` | Bản đồ thành phố có tọa độ |
| `scripts/` | Lệnh kiểm, render, ghép; `scripts/kichban/` là kịch bản JSON |
| `evidence/` | Ảnh kiểm, số đo, clip mẫu, `diem.json` là điểm chấm bằng mắt |

Mã bối cảnh là `BC01`–`BC79`. Biểu cảm dùng cùng tiền tố trong kịch bản nhưng ở Matrix ghi `BC_01`–`BC_60`.

## Cài đặt
```bash
python3.13 -m venv ~/b3d && source ~/b3d/bin/activate && pip install bpy numpy scipy openpyxl
```
Cần thêm `ffmpeg`. Giọng đọc dùng VieNeu-TTS v3 Turbo (Apache-2.0) với giọng preset, không nhân bản giọng người thật.

## Lệnh chính
```bash
python scripts/qa_nhanvat.py --ds NV01 --ra out --glb 1        # 4 góc và dáng diễn
python scripts/qa_boicanh.py --ds BC01,TP --ra out             # bối cảnh, TP là toàn thành phố
python scripts/qa_mon.py --ds DC081,KT034 --ra out             # đạo cụ, binh khí, kiến trúc
python scripts/qa_chuyendong.py --ra evidence/chuyendong.json  # đo trượt chân, chui đất, giật
python scripts/qa_dien.py --loai kyxao --ra out                # chuyendong | bieucam | camera | kyxao
python scripts/tach_trangphuc.py --ra out --glb 1              # tách trang phục
python scripts/dung_am.py                                      # dựng lại SFX và nhạc
python scripts/quay.py CL01 --ra out/CL01 --w 414 --h 736 --spp 7   # chạy lại sẽ bỏ qua khung đã có
python scripts/ghep.py CL01 --khung out/CL01                   # ghép MP4, SRT, JPG, JSON SEO
python scripts/lap_matrix.py                                   # sinh lại Matrix, manifest, checkpoint
```

## Trước khi gộp vào main
1. `git fetch` và so `origin/main`, có thay đổi mới thì xem xung đột trước.
2. Chỉ gộp phần PASS, hoặc ghi rõ phần HOLD trong `CHECKPOINT.md`.
3. Chạy lại `lap_matrix.py` để số liệu khớp.
