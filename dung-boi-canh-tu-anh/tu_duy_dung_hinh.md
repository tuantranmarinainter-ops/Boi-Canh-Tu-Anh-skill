# Tư duy dựng hình (người dùng duyệt 07/12/2026)

Đọc trước khi viết script dựng bất cứ vật nào từ ảnh. Luật riêng của từng công cụ nằm ở SKILL.md của skill đó.

## 1. Phân loại vật TRƯỚC khi dựng
Ghi một dòng cho mỗi vật chính vào `bang_do.md`, rồi mới chọn hình.

| Loại | Nhận ra | Cách dựng |
|---|---|---|
| Đồng trục | xoay quanh trục đứng nhìn không đổi: chai, bình, chân đèn, cột tiện | một đường biên rồi xoay (tiện / Lathe); không chồng nhiều trụ, cầu |
| Đối xứng | hai nửa soi gương: ghế, tủ, mặt tiền, thú bông | dựng một nửa rồi lật (xem mục 5) |
| Đa khối, lệch | nhiều bộ phận không theo trục chung | tách bộ phận, đo từng bộ phận, ghi bộ phận nào gắn vào đâu |

## 2. Đọc điểm biến dạng
Điểm biến dạng là chỗ đường biên đổi hướng: eo, vai, gờ, mép loe, chỗ gãy mái.
- Liệt kê các điểm này (cao bao nhiêu, rộng bao nhiêu) trước khi dựng.
- Đọc đúng các điểm này quan trọng hơn chọn kỹ thuật dựng. Thiếu một điểm thì hình sai dáng dù lưới đẹp.

## 3. Hai ảnh lệch tỉ lệ
Cùng một kích thước mà hai ảnh cho hai số khác nhau: lấy giá trị giữa, ghi `cach_do` ngay dòng đó trong bảng đo
(ví dụ `cach_do: giữa của ảnh 1 = 4,2 và ảnh 3 = 4,8`) và nói rõ đó là số tự chọn. Không âm thầm chọn một ảnh.

## 4. Phóng to từng vùng ảnh ngay lần đầu
Cắt ảnh gốc thành các vùng (mái, cửa, chân, mặt bàn…), phóng to từng vùng và đọc chi tiết nhỏ trước khi dựng,
không đợi người dùng chỉ. Giao agent phụ xem thì dặn nó đọc theo từng vùng.

## 5. Kiểm hướng trước khi lật hoặc đổi dấu x
Trước khi Mirror hay nhân x với −1: chọn một chi tiết chỉ có một bên (tay nắm, ống khói, chữ biển), ghi nó nằm bên
trái hay phải TRONG ẢNH, rồi kiểm trên bản chụp cùng góc. Nhớ: máy ở z âm nhìn về +z thì +X nằm bên TRÁI ảnh.

## 6. Vòng học: chỉ sai → ghi → duyệt
- Người dùng chỉ một chỗ sai: sửa, rồi ghi một dòng vào "Lỗi đã gặp" của skill đang dùng (sai gì, nhận ra bằng gì).
- Lỗi lặp lại ở nhiều skill hoặc nhiều vật: đề xuất nâng thành luật trong file này.
- Chỉ thêm hay đổi luật ở file này sau khi người dùng duyệt. Giữ file dưới 40 dòng: thêm luật thì gộp hoặc bỏ luật cũ.
