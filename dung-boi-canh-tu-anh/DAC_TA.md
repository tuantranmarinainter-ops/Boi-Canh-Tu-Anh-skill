# Đặc tả dữ liệu bối cảnh mở rộng (04/12/2026)

Dạng gốc: `<tập>/tap/nguon/canh.json` = `{khoá: {ten, goc:[x,0], hop:[x0,x1,z0,z1], khoi:[...], mark, truc, phia_z}}`.
Người đọc hiện có: `tools/phim/thu_vai.py` (`boi_canh`, `canh_cua`), `chup_3d.py`, `phat_thu.py`, `layout.py`, `luat_ngam.py`…

## Một khối
`[ten, loai, x0, x1, y0, y1, z0, z1, hex, them?]`
- 9 phần tử đầu **giữ nguyên dạng cũ**: hộp bao trục, y là chiều cao, `loai` ∈ `nen | cung | vat | xa`.
- `them` (tuỳ chọn) chỉ bộ vẽ mới đọc (`tools/boi_canh/xem_canh.py`):
  - `hinh`: `hop` (mặc định) · `tru` (trụ đứng nội tiếp hộp; hộp x≠z thì tiết diện elip) · `cau` (hộp không vuông thì thành elipxoit nội tiếp hộp) · `thanh` (`a`, `b`, `day`; `tron: true` = thanh tròn đường kính `day`) · `hop_xoay` (`tam`, `co`, `xoay` rad, Euler XYZ) · `tien` (`bien`: [[r, y], …] y tuyệt đối, xoay quanh trục đứng qua tâm hộp) · `vong` (xuyến) · `luoi` (lưới Catmull-Clark)
  - `vl`: `go, van_go, kim_loai, gi, da, kinh, co, dat, nhua, neon`
  - `sang`: true (tự phát sáng) · `trong`: 0..1 (độ trong)
- Mức đèn cảnh: `den: [{p:[x,y,z], mau, tam, do}]`.

## Hình `vong`, `luoi` (07/12/2026, vẽ bởi `tools/hinh_chung/hinh.js`)
- `vong`: `tam` [x,y,z] (tâm vòng, toạ độ thế giới), `R` (bán kính tới tâm ống), `day` (đường kính ống), `truc` `x|y|z` (trục của vòng; `y` = nằm ngang), `cung` (độ, mặc định 360; nhỏ hơn thì hai đầu ống được bịt), `tu` (góc bắt đầu, độ). 0° theo trục: `y` = +X (90° = −Z) · `x` = +Y (90° = +Z) · `z` = +X (90° = +Y). Hộp bao ôm đúng đoạn cung.
  Dựng: `C.Vong(ten, cx, cy, cz, R, day, truc='y', cung=360, hex_, vl, loai, bac, tu=0)`.
- `luoi`: `dinh` [[x,y,z]] (khung thô, toạ độ thế giới), `mat` [[chỉ số đỉnh…]] (tứ giác hoặc đa giác; lưới kín, mặt quay ra ngoài), `cap` 0..3 (số nấc chia Catmull-Clark, mặc định 2). Hộp bao = hộp của mặt SAU khi chia.
  Dựng: `C.Luoi(ten, dinh, mat, cap=2, hex_, vl, loai, bac)`; gối / đệm: `C.Goi(ten, x0,x1,y0,y1,z0,z1, hex_, vl, loai, bac, cap=2, mep=.06, truc='y')` (vừa đúng hộp; `mep` 0,06 = gối phồng giữa, mép mỏng; 0,9 = đệm bo tròn; `truc` = trục bề dày, `'y'` thì đáy bẹt hơn mặt trên). Lốp + vành: cho vành LỒNG vào lốp 1–3 cm (`R_vành + day_vành/2 > R_lốp - day_lốp/2`), đừng để chạm đúng mép.
- Hai hình này không theo bậc làm mềm (đã tròn sẵn).
- Số mặt: trụ và thanh tròn 24..48 (nền `xa`: 10..16); vòng: quanh ống 16..32, dọc vòng 48..96 cho cả vòng (nền `xa`: 8 và 24). `tools/lam_mem/bac.py` phải khớp `hinh.js`.

## Xếp lặp và ráp nối (`dung_canh.Canh`)
Tham số khối `a`, `b` nhận: khối trả về từ hàm dựng, tên khối (cả nhóm `ten` và `ten-*`), hoặc danh sách.
- `xep_hang(a, n, (dx,dy,dz))`: thành hàng n cái; bản sao thêm đuôi `-1`, `-2`…
- `xep_vong(a, n, (x,y,z), truc='y', goc=360)`: nhân quanh tâm theo trục (nan bánh xe, chân bàn, cánh quạt). Không ghi được thì báo lỗi: vòng bị lệch trục, vật tiện bị nghiêng, trụ / cầu dẹt quay góc lẻ.
- `dat_len(a, b, khe=0)`: đáy a = đỉnh b + khe.
- `dan_vao(a, b, mat='+x'|'-x'|'+y'|'-y'|'+z'|'-z', khe=0)`: dán a vào mặt đó của b.
- `canh_giua(a, b, truc='xz')`: trùng tâm trên các trục đã chọn.
- `tinh_tien(a, dx, dy, dz)`: dời (kèm `a/b/tam/dinh/bien`). Đèn của `Neon` không dời theo.

## Mục giao diện trang xem (tuỳ chọn, 04/12/2026: Nhà của Gà R6)
Chỉ `xem_canh.py --html` đọc; bộ vẽ cũ bỏ qua. Cảnh không có các mục này thì trang như cũ.
- `nhom: [{ten, tt:[tiền tố], bat?}]`: nút bật/tắt nhóm khối theo tiền tố tên (`Roof`, `UpperFloor`…; khớp `ten == t` hoặc `ten` bắt đầu `t-`).
- `may: [{nhom, ten, p:[x,y,z], t:[x,y,z], fov, an?:[tiền tố]}]`: góc máy đặt sẵn, gom nút theo `nhom`; mỗi nhóm có nút "Tờ khung" (ghép các góc thành 1 PNG, vẽ thẳng từ cảnh).
- `mat_bang: [{ten, hop:[x0,x1,z0,z1], an:[tiền tố]}]`: mặt bằng trực giao nhìn từ trên (mép dưới = +Z = mặt tiền).
- `bong: true`: đổ bóng trong trang xem. `dau`: chỉ số góc mở trang.
- CLI: `--dat "<nhóm|tên|*>"` chụp góc đặt sẵn, `--mat-bang` chụp mặt bằng, `--html … --kiem` bấm thử mọi nút bằng playwright và in lỗi JS.

## Tương thích ngược
- Bộ vẽ cũ (`c.hop` trong `chup_3d.py`, `phat_thu.py`, `thu_vai.py`) bỏ qua phần tử thứ 10, vẽ hộp bao. Trụ thành hộp vuông là chấp nhận được.
- `vong`, `luoi` vẽ đúng ở `xem_canh.py`, `choi_canh.py`, trang map (`tools/the_gioi/may.js`) và trang làm mượt (`tools/lam_muot_3js`). Thử vai / phát thử (`tools/phim`), `xuat_lua.py` và các bộ vẽ cũ còn ra hộp bao; đường sang Roblox (`xuat_lo.py`) bỏ qua hai hình này. `Canh.xuat(hop_cu=True)` tách `vong` thành chuỗi lập phương như thanh.
- Thanh xiên mà vẽ thành hộp bao thì ra khối to sai: xuất bằng `Canh.xuat(hop_cu=True)` để tách thanh thành chuỗi lập phương nhỏ.
- Tool che máy / vùng cấm dùng hộp bao: vẫn đúng (hơi dư với thanh xiên).

## Việc còn để sau (ngoài skill)
- Cho 3 bộ vẽ cũ đọc `them` (hình, vật liệu, đèn): sửa `thu_vai.boi_canh` (giữ phần tử thứ 10 khi đẩy vào `ra['hop']`) và JS `c.hop.forEach` ở `chup_3d.py`, `phat_thu.py`, `thu_vai.py`. Đây là code chung nên cần phiên giữ các file đó làm.
- Lối ra Lua E5 cho Roblox (bước 6 kế hoạch).


## Mục cho game `choi_canh.py` (tuỳ chọn, 04/12/2026: Nhà của Gà R6)
- `cua`: `[{ten, lo:[x0,x1,y0,y1,z0,z1], la?:[tiền tố khối cánh có sẵn], doi?:1, mau?}]`. `lo` = ô cửa hết bề dày tường (cạnh mỏng = hướng tường). Có `la` thì các khối đó thành cánh quay quanh bản lề (2 cánh nếu `doi`), không thì game tự tạo cánh gỗ. Cửa đóng là khối đặc, mở thì đi qua.
- `an_choi`: `[tiền tố]` khối ẩn hẳn trong game (vd Gà mẫu đo tỉ lệ).
- Va chạm: khối `nen`/`cung`/`vat`, trừ `hinh: hop_xoay` và tên có `tham`. Người cao 5,4, nửa rộng 0,9, tự bước lên bậc ≤ 1,05. Ô cửa phải cao ≥ 5,5 và lối trước/sau cửa trống ≥ 2 stud (Nhà Gà R6: đã dời bàn ăn, bàn hiên, cửa phòng sau trái, nâng cửa ban công cho lọt).

## Bậc làm mềm (07/12/2026)
- Trường khối `bac` (trong `them`): `sac | vat | gon | mem | dap`. Không ghi thì `Canh.xuat` tự gán theo `tools/lam_mem/bac_lam_mem.json` (luật theo tên, vật liệu, tiền tố; `tru_ten`/`tru_loai` loại trừ). Cấp cảnh: `bac_ghi_de` (ghi đè theo tên/tiền tố) và `he_so` (nhân bán kính bo), do Claude ghi trong script dựng qua `C.xuat(..., bac_ghi_de={...}, he_so=...)` (không sửa tay canh.json, dựng lại sẽ mất) sau khi người dùng dán cấu hình từ nút copy trên trang xem.
- Hàm dựng nhận `bac=`; `dap` nhận thêm `ru=` (độ rủ mép), `che=`, `dong=`. `world.json` mang `bac, ru, che, dong`; Roblox chỉ mang `bac`.
- Luật: mái, xà, đòn tay nhô ra, ống khói giữ `vat` (có thể thành `sac` do mặt dính §5.4; muốn vát thì `bac_ghi_de`); bo to ở đó là xấu nhất.
- Tuyết mái dốc dùng kiểu lai: dải `dap` dày, `ru` lớn ở mép hiên, đầu hồi, nóc, mũ ống khói + đốm elipxoit `cau` thưa ghi tay `bac: 'mem'`, chừa ngói lộ. Không phủ cả mặt mái bằng một tấm `dap` hay nhiều tấm chữ nhật (như gạch trắng dán). Mép cuộn `dap` = 0,45 × dày.
