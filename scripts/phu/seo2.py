"""seo2.py: bản đề xuất tiêu đề lần 2 cho các tập đã lên YouTube mà tiêu đề chưa có "cờ tướng" → san_xuat/SEO-LAN-2.csv
Chưa áp dụng lên YouTube: quyền API đang có chỉ đăng và đọc, không sửa được video đã đăng."""
import json,csv
M={6:'Tượng cờ tướng khóc nhìn người yêu lấy chồng bên kia sông!',
8:'Xe cờ tướng chạy 30 năm không chịu rẽ, nhà ngay cạnh chưa về!',
9:'Tốt qua sông quên hành lý, không được lùi lại! Luật cờ tướng',
10:'Vua cờ tướng đổi chân với lính trốn họp, rồi kẹt ngoài cung!',
11:'Tướng không được ra khỏi cung, núi phải chạy tới! Cờ tướng',
12:'Một ngày duy nhất Tốt được đi lùi, ai cũng dùng sai! Cờ tướng',
13:'Tốt mua lậu một bước đi chéo ở chợ đêm! Luật cờ tướng',
14:'Tốt đi tới tận cùng bàn cờ tướng mới biết mình hết đường!',
15:'Bàn tay trên trời nhấc mất Tướng, triều đình loạn! Cờ tướng',
17:'Thua cờ tướng lật bàn, cả thành phố rơi lên trời!',
18:'Chơi lại 100 ván cờ tướng, Tốt thuộc lòng cả tương lai!',
19:'Ván cờ tướng bỏ quên nghìn năm, chủ nợ vẫn tính lãi!',
22:'Thuê bốn anh Mã khiêng kiệu, cô dâu bay lên trời! Cờ tướng',
24:'Dấu vó biến mất trước kho cà rốt! Mã cờ tướng đi thế nào?',
32:'Ai giẫm hình chữ X lên thảm của vua? Sĩ cờ tướng kêu oan!',
36:'Hai vua trùm chăn để khỏi thấy mặt nhau! Lộ mặt Tướng cờ tướng',
38:'Nghe hô Chiếu là vua chạy, hoá ra bán chiếu! Cờ tướng hài',
48:'Hai Xe cờ tướng nhường nhau tới mức nhện giăng đầy bánh!',
54:'Mã cờ tướng đang nhảy thì bị ai đó ăn trộm mất lượt!',
57:'Bước một bước, lật ra hoá Xe! Cờ úp khác cờ tướng chỗ nào?'}
L=json.load(open('san_xuat/lich.json')); R=[]
for n,h in M.items():
    c=f'CT{n:02d}'; J=json.load(open(f'san_xuat/phim/{c}/{c}.json')); t=f'{h} | Tiểu Tốt Giang Hồ Tập {n} #Shorts'
    assert len(t)<=100 and 'cờ tướng' in t.lower(),(n,len(t)); R.append([c,L[c]['video_id'],L[c]['gio'],J['title'],t,len(t)])
with open('san_xuat/SEO-LAN-2.csv','w',newline='',encoding='utf-8-sig') as f: w=csv.writer(f); w.writerow(['tap','video_id','gio_phat','tieu_de_dang_co','tieu_de_de_xuat','so_ky_tu']); w.writerows(R)
print(len(R),'tiêu đề')
