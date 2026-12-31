# Checkpoint

Sinh tự động bởi `scripts/lap_matrix.py`. Nhánh làm việc: `production/ky-quoc-60`.

**Kế hoạch 1210 · đã tạo 1058 · PASS 827 · HOLD 231 · còn thiếu 152**

| Nhóm | Kế hoạch | Đã tạo | PASS | HOLD | Còn thiếu |
|---|---:|---:|---:|---:|---:|
| Nhân vật 3D | 50 | 50 | 50 | 0 | 0 |
| Bối cảnh 3D | 80 | 80 | 79 | 1 | 0 |
| Trang phục và giáp trụ | 100 | 46 | 45 | 1 | 54 |
| Vũ khí, chiến xa, chiến mã | 70 | 70 | 67 | 3 | 0 |
| Đạo cụ sinh hoạt | 180 | 180 | 174 | 6 | 0 |
| Kiến trúc, nhà cửa | 100 | 52 | 52 | 0 | 48 |
| Chuyển động cơ thể | 120 | 120 | 100 | 20 | 0 |
| Võ thuật, chiến đấu | 100 | 50 | 43 | 7 | 50 |
| Biểu cảm khuôn mặt | 60 | 60 | 56 | 4 | 0 |
| Khẩu hình | 20 | 20 | 20 | 0 | 0 |
| Camera điện ảnh | 50 | 50 | 49 | 1 | 0 |
| Kỹ xảo VFX | 100 | 100 | 92 | 8 | 0 |
| Âm thanh SFX | 120 | 120 | 0 | 120 | 0 |
| Nhạc nền nguyên bản | 40 | 40 | 0 | 40 | 0 |
| Giọng đọc TTS | 20 | 20 | 0 | 20 | 0 |

PASS nghĩa là có ảnh kiểm trong `evidence/` và điểm từ 7 trở lên. Âm thanh, nhạc và giọng đọc đã đạt số đo nhưng chưa có người nghe nên giữ HOLD. Lý do từng món HOLD nằm ở `QA-REPORT.xlsx`.

## Clip mẫu
- CL01 Tiểu Tốt vừa đi vừa ăn bánh bao: 11.5 giây, -14.1 LUFS, đỉnh -1.8 dB, khung đen 0
- CL02 Mã Tiểu Thư bị gà con chặn chân: 12.0 giây, -14.0 LUFS, đỉnh -3.0 dB, khung đen 0
- CL03 Pháo Đại Ca tìm người làm ngòi: 12.5 giây, -13.9 LUFS, đỉnh -2.4 dB, khung đen 0
- CL04 Hai vị Tướng đối diện nhau: 12.5 giây, -14.0 LUFS, đỉnh -1.6 dB, khung đen 0
- CL05 Tiểu Tốt vượt sông lần đầu đi ngang: 12.5 giây, -14.3 LUFS, đỉnh -1.8 dB, khung đen 0

## Lệnh chạy tiếp
```bash
git checkout production/ky-quoc-60
python scripts/quay.py CL01 --ra out/CL01 --w 414 --h 736 --spp 7   # bỏ qua khung đã có
python scripts/lap_matrix.py
```
Việc kế tiếp: xem `ROADMAP.md`, mục Bản 0.2.
