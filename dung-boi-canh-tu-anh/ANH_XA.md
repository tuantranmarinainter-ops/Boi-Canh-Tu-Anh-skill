# Ánh xạ `dungboicanh.md` (Roblox) → three.js

**Luật:** `S:/3JS Studio/docs/dungboicanh.md` đang chạy tốt trong Roblox, **KHÔNG sửa**. Khi dựng three.js: đọc md nguyên văn,
làm đúng từng mục, chỉ thay "công cụ Roblox" bằng "công cụ three.js" theo bảng dưới. Chỗ nào bảng không nói thì làm y như md.

## Mục 0. Đồ dựng sẵn
| Roblox | three.js |
|---|---|
| Không nạp GLB; nét là do ghép tay nhiều khối (E5) | Giống vậy: ghép khối bằng `tools/boi_canh/dung_canh.py`. GLB/đồ có mẫu 3D đi qua `tinh` + `dao_cu_3d.js` của tập, không qua skill này |

## Mục 1. Công cụ
| Roblox | three.js |
|---|---|
| `execute_luau` (Edit, studio_id) | viết script Python gọi `Canh(...)`, chạy `python -I -X utf8 <script>`; ghi bối cảnh bằng `ghi(C.xuat(), <canh.json>, <KHOÁ>)` |
| `screen_capture` (camera_position, look_at, FOV 70) | `xem_canh.py <canh.json> <KHOÁ> <ra> --may x,y,z,tx,ty,tz,fov` (hoặc `--goc ...`) |
| `local E=require(ServerStorage.E5:Clone())` | `from dung_canh import Canh; E = Canh('<tên>', ox=<X>)` (không có cache, không cần Clone) |
| `E.B(name,x0,x1,y0,y1,z0,z1,hex,mat)` | `E.B(ten,x0,x1,y0,y1,z0,z1,hex,vl,loai)`, **cùng thứ tự x, y, z** |
| `E.Cy(name,cx,cz,y0,y1,diam,hex,mat)` | `E.Cy(ten,cx,cz,y0,y1,diam,hex,vl,loai)` |
| `E.Bar(name,ax,ay,az,bx,by,bz,thick,hex,mat)` | `E.Bar(ten,ax,ay,az,bx,by,bz,day,hex,vl,loai)` |
| `E.cur = folder; E.ox = X` | `Canh(ten, ox=X)`; mỗi cảnh một khoá trong `canh.json` (≙ một folder trong Workspace) |
| `Instance.new("Part")` riêng để xoay / Ball / Neon / PointLight (hàm `mk`) | xoay: `E.HopXoay(ten,tam,co,xoay)`; Ball: `E.Cau(...)`; Neon + PointLight: `E.Neon(...)` (tự thêm đèn vào `den`) |
| Mỗi cảnh cách nhau 200 stud trục X; tên bộ phận rõ | giữ nguyên: `ox` cách nhau 200, tên khối rõ (`khe-lom`, `nap`, `ban-le`…) |
| Hàm v3 `E.Van, Dai, Thung, Rao, Thong3, Xich, Neon, NapMo` | cùng tên, cùng tham số: `E.Van, E.Dai, E.Thung, E.Rao, E.Thong3, E.Xich, E.Neon, E.NapMo` |

Thêm cho three.js (Roblox không cần): tham số `loai` ∈ `nen | cung | vat | xa` (nền / khung chính / đồ phụ / nền xa). Cổng 6 lớp đếm theo `loai`, nên đồ phụ phải để `vat`, nền xa phải để `xa`.

## Mục 2. Quy trình (đo → bảng đo → khung → chi tiết → chụp)
Giữ nguyên. Đo bằng máy (mục 10) hay lưới 5% chọn như md. Bảng đo ghi `bang_do.md` như md.

## Mục 3. Chi tiết làm nên độ nét: vật liệu
| Roblox `Enum.Material` | `vl` three.js |
|---|---|
| WoodPlanks | `van_go` |
| Wood | `go` |
| Metal | `kim_loai` |
| CorrodedMetal | `gi` |
| Slate | `da` |
| Glass (Transparency 0.35) | `vl='kinh', trong=.35` |
| Grass | `co` |
| Ground | `dat` |
| Neon (+ PointLight) | `E.Neon(...)` hoặc `sang=True` + `vl='neon'` |
| SmoothPlastic | `nhua` |
Trăng = `E.Cau('trang', ..., 'cfe1ff', 'neon', 'xa', sang=True)`. Luật "khối sáng đặt SAU khối tối thì bị che" vẫn đúng y như md.

## Mục 4. Tiêu chí đạt
Giữ nguyên. Máy kiểm thêm bằng `cong_dat.py` (6 lớp đếm từ dữ liệu + trôi + độ tin). Mắt vẫn kiểm "ở cận 10–18 stud thấy vân/đường nét".

## Mục 5. Chụp so sánh
| Roblox | three.js |
|---|---|
| góc `truoc, sau, phai, trai, tren-xuong, thang-mat, duoi-len` + 2–3 cận | `--goc truoc,sau,phai,trai,tren,thang,duoi,can`; cận 10–18 stud thì đặt `--may` |
| Folder không có GetBoundingBox → tính hộp bao, bỏ nền lớn | `xem_canh.hop_bao` tự bỏ `nen` và `xa`; máy cách tâm 1,3× cạnh lớn nhất |
| Ẩn tường/trần bằng `LocalTransparencyModifier`, đọc/lưu/khôi phục | `--an tuong-sau,tran` (chỉ ẩn khi chụp, không đổi dữ liệu, không cần khôi phục) |
| Chụp tuần tự (song song bị timeout) | một lệnh `xem_canh.py` chụp mọi góc tuần tự trong một trình duyệt |
| Tối: ClockTime 0, Brightness 1.5, Ambient (105,125,185), Exposure 1 · Ngày: ClockTime 14, Brightness 3 | `--sang dem` (nền 141a2c, ánh trời 697db9) · `--sang ngay` |
| **Đổi Lighting là đổi toàn Studio, không để agent đổi** | three.js không có trạng thái chung: mỗi lần chụp tự chọn `--sang`. Luật "không đổi Lighting" không cần nữa |
| `ghep.py <góc>` → ảnh so sánh | `cong_dat.py` → `<KHOÁ>_luoi.jpg` (gốc \| dựng, ~800px) |

## Mục 6. Giao agent
Giữ nguyên (Sonnet, tối đa 3, điền đủ id/X/khoá vào đề). Thay "không save_place" bằng **"chỉ ghi canh.json nháp của mình, không ghi đè `tap/nguon/canh.json` của tập"**. Bỏ "không đổi Lighting" (xem mục 5).

## Mục 7. Kết quả tham chiếu
Chỉ để tra lại. Mẫu tháp nước `mau-thap-nuoc-v3.lua` là **tham khảo cách dựng**, không cần dịch.

## Mục 8. Thời gian và chi phí
Giữ nguyên. Riêng phần chạy lệnh nhanh hơn Studio: chụp 3–4 góc khoảng 2–3 s. Phần đắt vẫn là đo và nghĩ.

## Mục 9. Bộ công cụ + mẫu đề bài agent
Dùng mẫu đề bài của md, thay các chữ sau:
- "trong Roblox Studio" → "trong three.js (dữ liệu canh.json)";
- "Dựng trong Workspace.Ep5T_v3[<id>] (folder mới…)" → "Dựng vào khoá `<KHOÁ>` của `<canh.json nháp>`, ox=<X>";
- "Dùng hàm E5 (…)" → "Dùng `tools/boi_canh/dung_canh.py` (cùng tên hàm)";
- "Không đổi Lighting, không save_place" → "Không ghi đè canh.json của tập";
- "Chụp (tuần tự, FOV 70) … → output/ep5t-v3/<id>/" → "`xem_canh.py … --goc truoc,cheo,can --may <cận>` → `<thư mục ra>/`".

## Mục 10. Đo bằng máy (cầu màu)
| Roblox | three.js |
|---|---|
| Ảnh dẫn Studio 9:16 có cầu Neon màu thuần + `dap_an.json` | `cau_mau.py dan <canh.json> <KHOÁ> <ra> --may ... --diem "ten:x,y,z" ...` → `dan.png` + `dap_an.json` (tự chặn cầu ngoài khung, bị che, trùng màu Neon của cảnh) |
| Đề Codex nêu máy + % từng cầu + luật bất biến | giữ nguyên (lấy số từ `dap_an.json`) |
| Lấy ảnh GỐC trong `~/.codex/generated_images/` | giữ nguyên |
| `do_troi_codex.py dap_an.json <ảnh gốc>` | giữ nguyên (quy ước máy three.js trùng Roblox). Dùng được 6–7 cầu, không cần 8 |
| `troi_canh.py <studio> <codex>` | giữ nguyên, hoặc `cong_dat.py` (có thêm độ tin) |
| `paintover.lua _G.PO_DIEM(cf,fov,x,y,sau)` bắn tia ra 3D | `cau_mau.py tia <canh.json> <KHOÁ> --may ... --xy x,y` (chạm khối hoặc sàn y=0) |
Đối chứng 04/12 (tháp nước three.js, máy cách 125 stud, 6 cầu): tự đo lệch TB 0,23%, max 0,63%.

## Thêm cho three.js: độ tin của phép đo trôi
Ảnh dựng khác hẳn ảnh gốc (sai góc máy) thì optical flow vẫn có thể ra số nhỏ (đối chứng 04/12: 0,71%). `cong_dat.py` nắn ảnh theo flow rồi đo tương quan: dưới 0,6 thì coi là KHÔNG ĐO ĐƯỢC (không đạt). Cùng góc ra 0,99, góc khác ra 0,08.

## Thêm cho three.js: cổng chế độ lưới chấm bằng bóng (chốt 04/12)
Ảnh bất kỳ (ảnh vẽ, ảnh mạng) khác phong cách với cảnh khối: optical flow vô dụng (lâu đài: độ tin 0,07). `cong_dat.py --che-do luoi` chấm bằng **bóng**: IoU ≥ 0,75 và đường chân trời mái lệch trung vị ≤ 5%. Lâu đài 1 ảnh mặt trước: IoU 0,80, 4,1% → ĐẠT (agent Haiku chấm mắt 7/10).
