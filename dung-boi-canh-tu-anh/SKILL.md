---
name: dung-boi-canh-tu-anh
description: Dựng lại một bối cảnh từ 1 hoặc nhiều ảnh tham chiếu bằng code, chuẩn chi tiết "v3" của dungboicanh.md - ra dữ liệu canh.json cho three.js (thử vai, phát thử, storyboard), sang Roblox qua canh_sang_world.py rồi skill khoi-tho-sang-roblox (mặc định đủ vật liệu, Neon, đèn). Tự chọn đo bằng máy (ảnh có cầu màu + dap_an.json) hay đọc lưới 5% (ảnh bất kỳ), dựng khung + 6 lớp chi tiết, chụp đúng góc ảnh gốc rồi qua cổng đạt. Dùng khi người dùng nói "dựng bối cảnh từ ảnh", "dựng lại cảnh này", "dựng một công trình / một phòng theo ảnh", "dựng cảnh v3", khâu 3.2 bối cảnh. Nhiều khu → /xay-map-tu-anh.
---

# Dựng bối cảnh từ ảnh (three.js, chuẩn v3)

Nói tiếng Việt. Đo giờ + token: `python tools/buoc_timer.py <thư mục chạy> start|end "<việc>" --khau 3.2`.

## Luật gốc: KHÔNG sửa dungboicanh.md
Quy trình là `S:/3JS Studio/docs/dungboicanh.md` (đang chạy tốt trong Roblox). Bản chép nguyên văn: `tham_chieu/dungboicanh.md`.
**Đọc md đó trước, làm đúng từng mục**, chỉ thay công cụ Roblox bằng công cụ three.js theo `ANH_XA.md`. Không sửa md, không rút gọn md.
Mẫu `tham_chieu/mau-thap-nuoc-v3.lua` và `tham_chieu/e5-ham-v3.lua` chỉ để tham khảo cách dựng.

## Công cụ (trong `tools/` của skill)
| File | Khi nào | Ra gì |
|---|---|---|
| `dung_canh.py` | viết script dựng (≙ E5) | `Canh(ten, ox)` với B, Cy, Bar (`tron=True`: thanh tròn), Cau, Tien (vật tiện xoay), Vong (xuyến / cung: lốp, vành, quai, đai), Goi (gối, đệm tròn), Luoi (khung thô chia Catmull-Clark), HopXoay, Neon, Van, Dai, Thung, Rao, Thong3, Xich, NapMo; xếp / ráp: xep_vong, xep_hang, dat_len, dan_vao, canh_giua; `ghi(C.xuat(), canh.json, KHOÁ)` |
| `hinh.js` (nguồn `tools/hinh_chung/`) | `xem_canh.py` tự nhúng, không gọi tay | thư viện hình chung `window.HINH_CHUNG`: xuyến, chia Catmull-Clark, số mặt trụ; trình vẽ khác nhúng file này là vẽ được `vong`, `luoi` |
| `tao_trang_review.py` | trang review cuối việc (bước 8) | `index.html` + `xem3d.html` + `tex_mau.js` + `anh/` từ khuôn `mau_review/` và `review.json`; `--kiem` chạy cổng PC + điện thoại |
| `xem_canh.py` | chụp (≙ screen_capture) | PNG theo `--goc truoc,sau,phai,trai,cheo,tren,thang,duoi,can` hoặc `--may x,y,z,tx,ty,tz,fov`; `--sang ngay\|dem`; `--an` ẩn tường; `--dat <nhóm\|tên\|*>` góc đặt sẵn, `--mat-bang`; `--html <ra> --kiem` trang three r187 (`tools/three187.py`) với HUD chung đủ 6 thẻ: Máy (góc, mặt bằng) · Hiển thị (bật/tắt nhóm, khung lưới, lưới sàn) · Môi trường (nắng, trời, đèn, nền, sương) · Hậu kỳ (tone, phơi sáng, bloom) · Độ mềm · Lưu & xuất (PNG, tờ khung, preset); `--artifact` lấy three từ jsDelivr cho trang claude.ai (mục `nhom/may/mat_bang/bong` trong `DAC_TA.md`) |
| `dung_canh.noi()` | nới cảnh khi phòng chật (bước 3b) | `noi(c, s, [(tiền tố đồ, gốc)], bo=, san=, co_do=)`: s là số hoặc (sx, sy, sz); kết cấu, đèn, góc máy, mặt bằng, cửa phóng theo trục; đồ đạc dời theo rồi phóng ×co_do quanh gốc (mặc định 1 = giữ cỡ); ghi `c['noi']`, `c['co_do']` |
| `choi_canh.py` | game đi dạo trong cảnh (người Gà R6 thật) | `choi_canh.py <canh.json> <KHOÁ> <ra.html> [--anh-goc <thư mục ảnh tham chiếu>]`: WASD/Shift/Space, chuột xoay, V đổi 3 góc nhìn (ngôi 3, ngôi 1 POV, ngôi 2), cửa 3 chế độ (Tự mở · Phím E · Xuyên phòng = quả cầu bán kính trượt ẩn + đi xuyên khối), thẻ Ảnh gốc (toàn màn / cạnh nhau / chồng mờ); mục `cua`, `an_choi` trong `DAC_TA.md`; `kiem_choi()` giả lập phím để kiểm lối đi |
| `canh_sang_world.py` (ở `tools/xay_map/`) | sang Roblox (đường duy nhất, chốt 05/12) | `python -I -X utf8 tools/xay_map/canh_sang_world.py <canh.json> <world.json> [--tien-to XX]` rồi skill `khoi-tho-sang-roblox` (mặc định đủ vật liệu Roblox sẵn có, Neon, PointLight; `--tho` = chỉ khối thô; không upload texture). `xuat_lua.py` chỉ giữ để tra (khoi-tho import `vat_lieu()` từ nó), không dùng xuất nữa |
| `cau_mau.py dan` | ảnh dẫn có cầu màu (md mục 10) | `dan.png` + `dap_an.json`; tự chặn cầu ngoài khung / bị che / trùng màu |
| `cau_mau.py tia` | đổi điểm % ra 3D (≙ PO_DIEM) | điểm 3D tia chạm |
| `do_troi_codex.py` | đo cầu trên ảnh Codex gốc | lệch từng mốc, giải lại máy |
| `troi_canh.py` | trôi toàn cảnh | trung vị / P90 % |
| `cong_dat.py` | cổng cuối | trôi + độ tin (cầu) / bóng IoU + chân trời (lưới) + 6 lớp + xuyên sàn / khe chân + lưới gốc\|dựng ~800px + `<KHOÁ>_cong.md`; mã thoát 0 = ĐẠT |
Cần: Python + numpy, opencv, pillow, scipy, playwright (Edge/Chrome). Dạng dữ liệu: `DAC_TA.md`.

## Các bước
0. **Đọc `tu_duy_dung_hinh.md`** (cùng thư mục skill) trước khi viết script dựng: phân loại vật, điểm đổi dáng, hai ảnh lệch số, phóng to từng vùng, kiểm trái/phải, vòng học từ lỗi.
1. **Nhận ảnh, chọn cách đo** (md mục 2.1 + mục 10):
   - có `dap_an.json` / ảnh vẽ từ ảnh dẫn có cầu màu, máy đã biết → **đo bằng máy**: `do_troi_codex.py`, đổi % ra 3D bằng `cau_mau.py tia`. Ghi "cách đo: máy (~0,3%)".
   - ảnh bất kỳ → **lưới 5%**, một mốc tỉ lệ nêu rõ; Z lấy từ ảnh góc khác hoặc ghi "ước". Ghi "cách đo: lưới (~8%)".
   - Cần cảnh mới đo bằng máy: dựng khung thô → `cau_mau.py dan` → đưa Codex vẽ theo md mục 10 → đo.
2. **Bảng đo** `bang_do.md` (md mục 2.2): tên · x0..x1 · y0..y1 · z0..z1 · màu · vl · loai · "ước".
3. **Dựng khung** bằng script Python dùng `dung_canh.py` (md mục 2.3). Ghi vào canh.json **nháp** (không ghi đè `tap/nguon/canh.json` của tập khi chưa được duyệt). Đặt `loai` đúng: `nen`, `cung`, `vat` (đồ phụ), `xa` (nền xa).
3b. **Chụp đúng góc + đo độ chật, chật thì nới** (người dùng chốt 04/12/2026; làm NGAY sau dựng thô, TRƯỚC 6 lớp chi tiết):
   - **Ảnh tham chiếu do Codex/Sol vẽ (nội thất, nhà nhiều phòng): MẶC ĐỊNH NỚI** `noi(c, (1.5, 1.15, 1.5), giu, bo=<mái + cầu thang>, san=<các mức sàn>, co_do=1.2)` — ngang ×1,5, cao ×1,15, sâu ×1,5, đồ đạc ×1,2 (đồ/phòng 0,8; trần/sàn 0,77). Lý do: ảnh Codex vẽ phòng chật, dựng đúng số đo ảnh thì Gà không đi lại được. Chốt 04/12/2026 sau Nhà Gà R6: dò 10 phương án, chọn C2; bản dựng lại từ hình chiếu kỹ thuật của Sol bị loại, giữ bản nới. Nới xong vẫn chụp A/B và đo như dưới; chỉ đổi hệ số khi đo thấy lệch rõ;
   - chụp lại toàn bộ góc của ảnh tham chiếu (ngoại thất quanh nhà + từng phòng), mỗi khung một góc máy dò khớp + ảnh A/B cùng góc (xem bước 5);
   - đo trên cặp A/B: bề rộng tường ÷ đồ lớn (sofa, bàn, giường), trần ÷ cửa hoặc đồ lớn, cửa ÷ người; ra hệ số cho từng phòng và cả nhà;
   - phòng chật (hệ số > 1,1) thì nới bằng `noi(c, s, giu)` của `dung_canh.py`: phóng kết cấu ×s, giữ cỡ đồ đạc (giu = gốc khung từng đồ), rồi chạy lại kiểm số + chụp lại A/B. Nới lệch trục (vd ngang + sâu ×2, cao ×1,3): `bo=` bỏ mái dốc + cầu thang rồi dựng lại theo số mới (giữ dốc 28°, bậc ≤ 0,75), `san=` các mức sàn để đồ lẻ loai `vat` giữ cỡ và nằm đúng sàn;
   - nới đều cả 3 trục khi được, để góc mái và cầu thang giữ đúng dốc.
   **Vật tròn, vật mềm phải dùng đúng hàm**, không ghép nhiều khối hộp: bánh xe, vành, quai, gờ tròn → `C.Vong`; gối, đệm → `C.Goi`; chai, bình, chân tiện → `C.Tien`; ống, tay vịn → `C.Bar(..., tron=True)`; khối cong khác → `C.Luoi`. Nan, chân, đồ lặp quanh tâm hay theo hàng → `xep_vong`, `xep_hang`; đặt đồ lên / áp vào nhau → `dat_len`, `dan_vao` (chữ ký: `DAC_TA.md`).
4. **Thêm 6 lớp chi tiết** (md mục 3): lớp vật liệu, nét lặp, kết cấu chịu lực, ánh sáng (`Neon` đặt TRƯỚC khối tối), đồ phụ trong ảnh, nền xa.
   **Lớp vật liệu = Poly Haven, bắt buộc (người dùng chốt 08/12/2026, Tiệm len):** mọi mặt lớn có chất (ván, gỗ, ngói, đá, gạch, vải) khai báo `C.Tex(ten, '<tên Poly Haven>', xam=True, lap=…)` rồi `C.gan_tex(ten, <tiền tố>)`. Bộ hay dùng: `weathered_plank_siding` (ván đứng), `oak_veneer_01` (gỗ ngang), `grey_roof_tiles` (ngói, nhuộm theo hex), `rustic_stone_wall_02` (đá), `rough_linen` (vải, len). Màu trơn không vân thì chưa qua lớp vật liệu.
   **Vải, len, khăn, áo dùng `vl='vai'`, KHÔNG dùng `'co'`:** `co` là cỏ (Roblox Grass), bảng bậc không nhận ra là vải nên không làm mềm. Với `vai`, bảng bậc tự gán `mem`, Roblox ra Fabric. Mảnh hoa văn trên vải cũng không ghi `bac='sac'`. Vải mỏng thì thân dày ≥ 0,4 stud để bo mềm thấy được, và chia 3–4 nếp gấp khúc (`HopXoay` xoay ±12°) thay cho một tấm phẳng.
   **Thanh tròn dài (xà, đòn mái, cột tròn) dùng `luoi_thap.Bar(..., n=8)`**, không dùng `C.Bar(tron=True)` (24–48 mặt mỗi thanh).
   **Cỡ đồ trưng bày** (ma-nơ-canh trong tủ kính, khăn treo): đo theo cửa hoặc người trong ảnh. Không phóng to cho chấm viên dễ thấy: lần này ma-nơ-canh ×2,1 bị chê áo quá lớn.
5. **Chụp** (md mục 5): đúng góc ảnh gốc (máy đã biết hoặc giải từ cầu) + `truoc, cheo, can`. Lưu ảnh ra file, không đưa ảnh vào phiên chính; cần nhìn bằng mắt thì giao agent phụ Haiku xem và trả chữ.
   **Gửi ảnh cho người dùng xem trong lúc làm (người dùng chốt 08/12/2026):** mỗi lần có ảnh mới (lưới A/B từng vật đơn, lưới vật bổ sung, lưới phòng, ảnh sau mỗi vòng sửa) thì `SendUserFile` lưới ghép ngay lúc đó, kèm chú thích 1 dòng (tên + số tam giác + điểm chấm nếu có). Không đợi tới cuối mới gửi, không chỉ ghi đường dẫn.
   **Đúng góc là BẮT BUỘC (người dùng chốt 04/12/2026, Nhà Gà R6):** mỗi khung trong mỗi ảnh tham chiếu (tờ nhiều khung thì tách từng khung) phải có một góc máy dò khớp, ghi vào `may_khop.json` (`to, khung, hop_cat, may:[x,y,z,tx,ty,tz,fov], w, h, an, khop`), và một ảnh **A/B cùng góc** (A cắt từ tham chiếu, B chụp cảnh dựng, cùng tỉ lệ khung). Không lấy góc chung (truoc/cheo/góc phòng) thay góc ảnh gốc. Dò máy: đoán từ đường phối cảnh + mốc (cửa, góc tường, đồ lớn), chụp, so, chỉnh, tối đa 4 lần mỗi khung (giao agent phụ có nhìn ảnh). Chỉnh cả lúc dựng: đo bảng đo theo đúng góc này.
   **Kiểm độ rộng phòng khi đã cùng góc:** so tỉ lệ đồ lớn / bề rộng tường trong khung A và B; phòng dựng chật hơn ảnh (đồ chiếm nhiều khung hơn, máy phải lùi ra ngoài tường mới thấy đủ) thì nới kích thước phòng trước khi báo.
6. **Cổng** `cong_dat.py --goc <ảnh gốc> --dung <ảnh chụp cùng góc> --canh <canh.json> --khoa <KHOÁ> --ra <thư mục> --che-do cau|luoi`.
   ĐẠT khi đủ 6 lớp, **0 đồ xuyên sàn** (đồ `vat` lún > 0,03 stud; hở chân chỉ cảnh báo; đồ cố ý chôn như bụi cỏ, cọc thì script dựng ghi `c['cho_xuyen'] = [tiền tố]`) VÀ:
   - `--che-do cau`: trôi ≤ 1% VÀ độ tin ≥ 0,6 (độ tin thấp = sai góc máy: chụp lại đúng góc, không sửa cảnh);
   - `--che-do luoi` (ảnh bất kỳ, nền trơn): **bóng** IoU ≥ 0,75 VÀ chân trời mái lệch trung vị ≤ 5%. Trôi optical flow chỉ in tham khảo (ảnh vẽ khác phong cách thì độ tin thấp là bình thường; đối chứng lâu đài 04/12: flow độ tin 0,07, bóng IoU 0,80 / 4,1%, mắt chấm 7/10).
   - Ảnh gốc nền rối (không trơn): cổng bóng không dùng được → giao agent Haiku chấm bố cục bằng mắt từ lưới ghép.
   - Chụp ảnh cùng góc để chấm: ẩn nền, đường, nền xa bằng `--an` cho giống ảnh gốc.
7. **Báo** (md mục 8, bỏ vòng tự sửa): đường dẫn canh.json + ảnh A/B cùng góc từng khung + lưới, ≤ 5 dòng còn thiếu so với ảnh gốc. Chỉ sửa khi người dùng chỉ chỗ.
8. **Xong toàn bộ thì phải có artifact (người dùng chốt 08/12/2026):** sinh trang review bằng khuôn của skill (cùng kiểu trang Tiệm len: Tổng quan · 3D · Vật đơn · Phòng · Sửa đồ · Texture · Còn thiếu, thanh thẻ ở đáy trên điện thoại, nền tối):
   - điền `review.json` (khoá ghi ở đầu `tools/tao_trang_review.py`; mẫu đầy đủ `mau_review/review_mau.json`): tiêu đề = kết luận chính, KPI, điểm chấm, ảnh A/B vật đơn + phòng, món để tick sửa, ảnh cận cũ/mới, còn thiếu;
   - `python -I -X utf8 <skill>/tools/tao_trang_review.py <canh.json> <KHOÁ> <thư mục>/artifact --du-lieu review.json --kiem` (máy tự dựng xem3d.html, tex_mau.js, ô texture theo vl, nén ảnh sang anh/*.webp, ẩn thẻ không có dữ liệu, chạy cổng PC + điện thoại);
   - đăng `index.html` kèm `xem3d.html`, `tex_mau.js`, `anh/*` (lần sau đăng đè đúng link cũ). Việc chưa coi là xong khi chưa có link; mất kết nối artifact thì báo và đăng ngay khi nối lại.

## Lựa chọn: dựng một công trình bằng Blender (chỉ cho three.js)
Cần chất bề mặt thật (PBR, bevel, vòm) cho trang three.js thì dựng công trình như một khu của đường Blender. Xem `.claude/skills/xay-map-tu-anh/tham_chieu/duong_blender.md` và `tools/blender/API.md`, khu mẫu `tools/blender/khu_mau/banh_mi.py`. Vẫn bắt buộc chụp đúng góc + A/B (bước 5), kiểm chữ biển không ngược gương. Đường này ra GLB, không ra canh.json. Thử vai, phát thử và sang Roblox vẫn cần canh.json theo các bước trên.

## Bài học giữ nguyên từ md (hay sai)
- Thứ tự hộp là x, rồi y (cao), rồi z: đã nhầm y/z ra tường thay vì nền.
- Khối sáng đặt sau khối tối thì bị che.
- Lấy ảnh Codex GỐC, không lấy ảnh Codex tự vẽ đè cầu bằng PIL.
- Cầu màu không dùng trắng; tránh màu trùng Neon của cảnh (`cau_mau.py` tự báo).
- Đề giao agent điền đủ mọi `<...>` (đề trống đã hỏng 3 lần).

## Giới hạn
- Bộ vẽ phát thử / thử vai cũ chỉ vẽ hộp: hình trụ thành hộp vuông, chưa có vật liệu và đèn. Thanh xiên thì xuất `C.xuat(hop_cu=True)`.

## Bậc làm mềm (07/12/2026)
Mỗi khối có `bac`: `sac | vat | gon | mem | dap`, bảng ở `tools/lam_mem/bac_lam_mem.json`; `Canh.xuat` tự gán theo tên/vật liệu/tiền tố (`python -I -X utf8 tools/lam_mem/bac.py <canh.json> --dem` để đếm). Các hàm dựng nhận `bac=`; `dap` nhận thêm `ru=`, `che=`, `dong=`.
- **Luật bậc (ý người dùng):** mái, xà, đòn tay nhô ra, ống khói giữ `vat` (vát rất nhỏ) (có thể thành `sac` do mặt dính §5.4; muốn vát thì `bac_ghi_de`). Bo to ở những chỗ này là xấu nhất. Chỉ vải, len, gối, đồ ăn và đồ mềm tương tự (xem bảng) mới `mem`; đồ gỗ nội thất `gon`.
- **Tuyết trên mái dốc làm kiểu lai** (chấm mù khu TL, `map_moi/nui_mua_dong/thu_TL/A_boi_canh/phieu_v4.md`): dải `dap` dày, `ru` lớn ở mép hiên, đầu hồi, nóc, mũ ống khói; giữa mái là đốm elipxoit `cau` thưa, ghi tay `bac: 'mem'` (để không bị tự gán `dap`), chừa ngói lộ. KHÔNG phủ cả mặt mái bằng một tấm `dap` lớn hay nhiều tấm chữ nhật: trông như gạch trắng dán lên. Mép cuộn của `dap` nhỏ (0,45 × độ dày cục bộ), nhìn xa khó thấy.
- **Trang `xem_canh.py --html`, mục "Độ mềm":** thanh kéo hệ số, bật/tắt bậc, 9 nhóm, bấm khối đổi bậc, so trước/sau, đếm tam giác (chữ đỏ khi > 300 000). Nút copy cấu hình (`window.CAU_HINH_BAC()` → `{bac_ghi_de, he_so}`): người dùng dán cho Claude, Claude ghi vào `bac_ghi_de` cấp cảnh bằng cách đặt trong script dựng: `C.xuat(..., bac_ghi_de={'Vo-mai-tay': 'vat', 'Vo-mai-tay-gan*': 'vat'}, he_so=...)` (khoá tiền tố kết thúc `*`). KHÔNG sửa tay canh.json, vì dựng lại sẽ mất. `xay_map/gop_world.py` gán lại bậc theo `bac_ghi_de` khi gộp world. Trang không tự ghi file.
- `world.json` mang `bac, ru, che, dong`; Roblox chỉ mang `bac` và vẽ `dap` như `hop`/`hop_xoay`.
- **Tối ưu lưới (TL 172k → 75k tam giác, 07/12):** cầu vẽ theo cỡ, không cố định 24×16: 12–24 mặt ngang theo cạnh lớn nhất, mặt dọc giảm theo độ dẹt, nền xa (`loai: xa`) chỉ 12 mặt (`segCau` trong `xem_canh.py` phải khớp `so_mat_cau` trong `tools/lam_mem/bac.py`). Đồ mềm nhỏ hơn 4 cm chỉ bo 1 nấc (`mem.nho` trong bảng bậc). Sợi, đầu xà, chi tiết nhỏ hình cầu thì dựng bằng hộp vát (`hop_tam`) thay cho `dia`. Muốn biết khối nào tốn lưới thì bấm nút **Hiện lưới** trên trang `--html` và đếm bằng `bac.py --dem`.
- **Chọn hình theo giá tam giác (quán nướng 08/12: 243k → 65k, −73%, agent so trước/sau: không chỗ nào mất rõ).** Một mặt phẳng chỉ cần 2 tam giác. Giá đo trên trang `--html`: hộp `sac` 12 · `vat` 44 · `gon` 92 · `mem` 156 · thanh tròn / trụ `sac` 96 (trụ `gon`/`vat` 192) · cầu nhỏ 144 · `Tien` ≥ 250 · `Goi`/`Luoi` cap 1 = 960, **cap 2 = 3 840** · `Vong` (xuyến) nhỏ **1 600–2 300**. Luật:
- **Đồ tròn ít lưới: dùng `tools/luoi_thap.py`, bậc người dùng chốt 08/12/2026 = "Vừa, riêng cầu Mịn"** (quán nướng 64 828 → 52 208). Hàm chung (`C.Cau`, `C.Tien`, `C.Cy`, `C.Bar(tron=True)`) có số mặt tối thiểu cao, nên đồ tròn nhỏ đổi sang hàm cùng chữ ký: `LT.Cau(C, …)` cầu **cap 2 = 192** (cap 1 = 48 sần, cap 0 = 12 nhìn như hộp: không dùng) · `LT.Tien(C, …, n=8)` vật tiện 8 cạnh (đồ to như lò đất n=12) · `LT.Cy(C, …, n=8)` trụ đứng · `LT.Bar(C, …)` thanh tròn 6 cạnh (ống ngói, xiên, thanh ngang). Bậc 6 cạnh vẫn đọc tròn, 4 cạnh thì thành vuông. Bảng so 5 bậc (Gốc · Mịn · Vừa · Thô · Hộp) cho 7 loại đồ: `map_moi/quan_nuong/bac_giam.py` (ảnh đặc + lưới, thẻ "Bậc giảm" trên trang review); đổi bậc chốt thì chạy lại để người dùng xem. Chụp hàng đồ bằng máy ở −z nhìn +z thì +X nằm bên TRÁI ảnh, nên xếp bậc đầu ở x dương. Lưới tự viết (luoi cap 0, không qua `_kiem_luoi`) phải có pháp tuyến hướng ra ngoài; nếu không, mặt ngoài bị ẩn và đồ như mất thân (rổ, lò 08/12). Kiểm bằng số: tích vô hướng của (tâm mặt − tâm vật) với pháp tuyến phải > 0 cho mọi mặt.
- **Đồ mềm / bo cạnh ít lưới: bậc người dùng chốt 08/12/2026** (bảng 5 hàng × 4–6 trường hợp: `map_moi/quan_nuong/bac_mem.py`, thẻ "Bậc mềm" trên trang review; quán 52 296 → 48 844):
  - tấm võng (bạt, mái vải): `C.Luoi` lưới **8×2, cap 0** (128); không chia Catmull-Clark (16×3 chia 1 = 1 096); gợn sóng nhỏ bỏ;
  - đệm gần phẳng (nắp tủ bo, nệm mỏng): **hộp `C.B(..., bac='mem')`** (156), không dùng `C.Goi`;
  - gối, đệm phồng: `C.Goi(..., cap=0)` (240);
  - hộp gỗ bo (bàn: mặt + chân): `bac='vat'` cả mặt lẫn chân (220 cho 1 bàn), không `gon`/`mem`;
  - khối cong tự do (bao tải, túi): khung `C.Luoi` 2×2×2 **cap 1** (192).
- **Cách chốt bậc lưới với người dùng (08/12/2026, quán nướng: 243 476 → 48 844 tam giác qua 4 vòng):**
  - không tự chọn bậc rồi báo; dựng bảng so cùng một món ở nhiều bậc (`bac_giam.py` cho đồ tròn, `bac_mem.py` cho đồ mềm/bo cạnh), mỗi ô có ảnh đặc + ảnh lưới + số tam giác, thêm vào trang review một thẻ có ô tick + nút Chép lựa chọn (luật §8 `phong_cach.md` của /tao-artifact);
  - người dùng dán lựa chọn về thì áp vào script dựng, chạy lại `dem_luoi.py`, chụp lại A/B, giao agent `cham-ab` so trước/sau, ghi bậc đã chốt vào skill;
  - lưới thưa đi thì chi tiết chu kỳ ngắn biến mất: bạt có gợn `sin(16πu)` lấy mẫu ở 8 cột thì mọi đỉnh rơi đúng điểm 0, nên gợn sóng mất hẳn. Muốn giữ gợn thì số cột phải ≥ 2 × số gợn; không cần thì bỏ luôn số hạng đó cho rõ;
  - chỉ đổi đúng loại đồ người dùng chọn (chọn vát cho bàn thì chưa tự vát kệ, tủ); hỏi một câu nếu muốn áp rộng.
  - Mặt bàn, mặt ghế, kệ, tấm phẳng → hộp `vat` (44), không dùng `Goi`. Ghế đẩu cả ghế ≈ 92 (mặt 44 + 4 chân thanh vuông `sac` 12), trước đó 4 224 vì mặt `Goi` cap 2.
  - `Goi`/`Luoi` chỉ cho đồ mềm thật nhìn gần (gối, đệm, khăn, nắp bo lớn) và để **cap=1**; cap 2 chỉ khi một khối đứng giữa khung cận.
  - Vòng nhỏ (đốt tre, đai, bánh xe dưới ~0,3 stud) → `Cy` mỏng hoặc `Bar(tron=True)` ngắn (96) thay `Vong`; giữ `Vong` cho lốp, vành, quai to nhìn rõ độ cong.
  - Thanh mảnh (chân ghế, song vỉ, que) → `Bar` vuông `bac='sac'` (12). Giữ `tron=True` cho thanh quay cận (xiên trong tủ), và để `bac='sac'` để không nhân thêm vòng bo.
  - Đồ lặp nhiều (ngói ống) → 1 khối dài mỗi hàng/cột thay nhiều viên ngắn; lớp ngói vẫn đọc nhờ gờ ngang + đầu ngói. Lưới tự dựng (bạt, mái võng) giữ ô thưa (16×3) rồi chia 1 nấc.
  - Bóng đèn nhỏ giữ cầu (144): đổi sang hộp thì lộ vuông ở cận cảnh.
  - Đếm và chặn: `python -X utf8 .claude/skills/dung-boi-canh-tu-anh/tools/dem_luoi.py <trang.html> 30 --ngan 100000` (chạy từ gốc repo) in nhóm tốn nhất theo tên + loại hình; mã thoát 1 khi vượt ngưỡng. Sau khi giảm: chụp lại cùng góc, ghép lưới trước|sau, giao agent `cham-ab` chấm "giữ / hơi mất / mất rõ", rồi trả lại chi tiết ở chỗ hơi mất mà rẻ.
- **Biển chữ, khối dán ảnh (lỗi hay gặp: tên tiệm lật gương, lệch nửa biển):** khối có `tex` mà đi qua hộp bo thì UV phải theo quy ước BoxGeometry: gốc ở mép khối, mặt hướng −X/−Z đảo chiều u (đã sửa trong `geo()` của `xem_canh.py`, commit 3d0c5c7). Khối decal để hex `ffffff` cho ảnh không bị nhuộm màu. Kiểm sau mỗi lần đổi bộ vẽ: chụp cận biển bằng `--may` lúc bật làm mềm, đọc được chữ xuôi và nằm giữa biển; UV lúc bật và tắt làm mềm phải trùng nhau.

## Bài học đối chứng đồ vật lớp học (07/12/2026, `map_moi/doi_chung_lop_hoc/SO_SANH.md`)
Kết quả: A khớp 6,1 / đẹp 5,9; B khớp 5,3 / đẹp 5,7. Cả hai chấm mù cùng góc máy, mỗi bên một vòng.
- **Trục:** máy ở phía z âm nhìn về +z thì +X nằm bên TRÁI ảnh. Khi đặt vật theo ảnh phải lật trái/phải: x = −(px − tâm) × tỉ lệ. Ví dụ tay nắm nằm bên phải ảnh thì đặt ở x âm.
- **Màu:** `xem_canh.py` render tối khoảng 25% và lệch xanh. Lấy mẫu màu trên cặp A/B rồi nhân hex trước khi xuất (lần này nhân 1,32 / 1,22 / 1,10). Không sửa tay canh.json.
- **Ảnh cận cảnh (tay nắm, chốt, bát treo):** tính khoảng cách máy và fov từ cỡ thật của vật (ví dụ đế tay nắm 0,26 m chiếm 225 px). Tâm nhìn đặt theo vị trí vật trong khung. Không đoán.
- **Một khung chứa hai ảnh** (đèn trên, công tắc dưới): dùng 2 máy `Kxxa`/`Kxxb`, mỗi máy có hộp cắt riêng, rồi xếp chồng ảnh. `may_khop.json` ghi cả hai mục con.
- **Vật nhìn từ dưới lên (quạt trần):** thêm đèn bù nhẹ (`do` khoảng 0,4), nếu không mặt dưới cánh sẽ đen. Đèn mạnh hơn thì trần cháy sáng.
- **Ảnh chụp thật có nền:** `cong_dat --che-do luoi` cho IoU 0,2–0,4, vô nghĩa. Chấm bằng agent `cham-ab` trên lưới cùng góc.
- **Đồ cứng:** đặt tay `bac='vat'|'sac'` cho khung cửa, lá sách, khung nhôm, cánh quạt, máng đèn, mặt công tắc. Không được để bảng bậc tự gán: tên chứa `ban`, `ke`, `tu`, `hop-` sẽ thành `gon`. Lần này chấm viên không chê bo ở bên A.
- **Vật tròn xoay và ống (07/12):** chân đèn, bình, lọ, cột tiện, chân bàn tròn, nắm cửa → `C.Tien(ten, cx, cz, [[r, y], ...])` (biên từ dưới lên, y tuyệt đối, r = 0 ở hai đầu cho kín), không chồng nhiều `Cy`. Ống ngang, tay vịn, bóng tuýp, chân ghế ống → `C.Bar(..., tron=True)`. Sang Roblox: Tien thành trụ bán kính lớn nhất, thanh tròn thành Cylinder theo hướng a→b.
- **Còn yếu:** cánh quạt dày, góc cạnh, có khối nâu lạ. Đồ sau kính (cây, hành lang) dựng bằng khối xanh lá thì chấm viên coi là lỗi: nên để trống hoặc làm tường mờ.
- **Đường dẫn:** trong bản cài, `bac.py`, `bac_lam_mem.json` và `hinh_mem.js` nằm ở `tools/` của skill, không phải `tools/lam_mem/`.

## Vải, texture và vật liệu (08/12/2026, Tiệm len `map_moi/tiem_len`)
- **Vải mềm (khăn, rèm, thảm treo) dựng bằng một lưới `C.Luoi`**, không ghép hộp sọc + hộp thoi: hộp chồng lên tấm vải bị chấm là "xúc xích", "dán sticker" (5,5–6,5/10); một tấm lưới võng + nếp + gấu lệch ra 7/10. Hoa văn đặt bằng texture, không đặt bằng khối.
- **Texture vẽ bằng code** (`C.Tex(ten, 'tt:<mẫu>', lap=, mau=[...], so=)` rồi `C.gan_tex(ten, khối)`): `tt:tho_cam` (sọc, thoi lồng, zigzag; `lap` = bề ngang khăn để 1 ô phủ cả khăn), `tt:tua` (tua trong suốt, alphaTest 0,62, sợi mảnh; alphaTest thấp hơn bị viền mờ). Không cần tải ảnh. Khối vải dùng `vl='vai'` → MeshPhysical có sheen; texture tự làm bump.
- **Mọi khối chưa có `tex` tự có texture theo `vl`** (go, van_go, da, kim_loai, nhua, dat, vai = len đan), mặc định bật; khối Poly Haven / `tt:` giữ ảnh riêng; bỏ qua `sang`, `trong`, neon, kính. HUD mục Độ mềm có nút **"Vật liệu: Mới / Cũ"** để so; chụp bản cũ bằng `xem_canh.py ... --vl-cu`. Bảng `VLT` trong `xem_canh.py` = [stud mỗi ô, bumpScale].
- **Luật vẽ texture nhân màu:** ảnh xám phải sáng (trung bình ~245/255), vân nhẹ (±5–7), không thì màu khối tối đi và bị chấm "gỗ xỉn, bẩn". Không vẽ khe ván ngang trong texture `van_go`: chồng lên ván đứng dựng bằng khối thành "lưới ô gạch". Len đan: mũi nhỏ (ô 0,9 stud, 8×10 mũi), bump ≤ 0,025.
- **Chấm vật liệu phải dùng ảnh cận**, không dùng góc toàn cảnh: ở 6 góc toàn cảnh texture chỉ đổi ảnh 1,6–4,2 điểm pixel, người chấm thấy "gần như giống nhau" (7,17 vs 7,0 sau 3 vòng). Tiêu chí "+1 điểm" cho vật liệu chỉ đặt trên ảnh cận (≥900 px, chủ thể chiếm nửa khung: ma-nơ-canh, kệ, sàn, vách). Trang review nên có thẻ **Texture**: ô mẫu vẽ live từ bộ vẽ + cặp ảnh cận cũ/mới.
- **HUD:** bối cảnh nhiều phần phải khai `c['nhom']` (mái, tuyết, tầng trên, tường ngoài, trần, tường phòng) và `c['may']` (góc đặt sẵn Trước, ¾, Ngang, Sau, Trên cho ngoài nhà và trong phòng; góc trong phòng ghi `an` để ẩn tường che). Tên góc không dùng "/" (hỏng tên file) → dùng "¾". Bảng HUD bị ẩn thì mở lại bằng nút ☰ góc dưới phải hoặc phím H.
