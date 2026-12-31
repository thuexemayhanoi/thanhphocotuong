# Sản xuất 60 tập

- `tap/CTxx.txt`: kịch bản quay (lời, động tác, biểu cảm, máy, đạo cụ, tiếng động, SEO). Đây là file nguồn duy nhất cần sửa.
- `canh/CTxx/nn.json`: cảnh quay, sinh từ kịch bản. Không sửa tay.
- `phim/CTxx/`: `CTxx.srt` phụ đề, `CTxx.jpg` ảnh bìa, `CTxx.json` tiêu đề, mô tả, từ khóa, hashtag, giờ đăng, `CTxx.qa.json` số đo. MP4 không để trong git.
- `lich.json`: lịch đăng 17:00 mỗi ngày trên @kydaiphongvan và ID video sau khi đăng.
- `hang.json`: danh sách tập cần quay. Đổi file này rồi push là GitHub Actions quay (workflow chỉ có quyền đọc).

## Thứ tự làm một tập

1. Viết `tap/CTxx.txt`.
2. `~/.vieneu-tts/venv/bin/python scripts/tap_giong.py CTxx` thu lời, máy tự nghe lại.
3. `python scripts/tap.py dung CTxx` chia cảnh. Tổng phải 160–175 giây.
4. Quay thử mỗi góc máy một khung, xem mắt, sửa kịch bản.
5. Đổi `hang.json`, push, đợi artifact `phim-CTxx`.
6. Xem phim, kiểm `CTxx.qa.json`, rồi mới hẹn giờ đăng.

## Cú pháp

```
CANH BC11 {nhac=NH005 troi=ngay}          bối cảnh, nhạc, trời
V NV01 -0.7 -2.7 0.25 CD021 BC02 {z=.3}   nhân vật: x y hướng động_tác biểu_cảm
NV01 CD028 BC13: Lời thoại {tùy chọn}     nói
KE: Lời kể {cam=MQ016 vai=NV01}           người dẫn chuyện
- 1.2 NV01 CD053 BC39 {tùy chọn}          diễn không lời, 1.2 giây
```

Tùy chọn: `cam` mã máy, `vai=NV01+NV15` ai trong khung, `goc` góc quay quanh nhân vật, `xa` hệ số xa gần, `lech=[x,y,z]`, `codinh=1` máy đứng yên, `cat=NV15` cắt sang người nghe, `NV15=CD028/BC13/-.4/@1.2` người kia phản ứng (hướng, trễ), `fx=KX011@NV01`, `sfx=SFX054:.5>.3` (to, trễ), `vat=TUI@x,y,z,k>trễ~x,y,z,giây` đạo cụ rơi hoặc lăn, `rung=0,.02`, `nghi` khoảng nghỉ sau câu. Hướng 0 là nhìn vào máy, dương là quay sang phải khung hình.
