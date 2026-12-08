# Dựng bối cảnh Roblox Studio nét và đẹp (kiểu "v3") — cách làm

Rút ra từ tập thử ep005t (18/11/2026): tháp nước v3 (`Workspace.Ep5T/04d_v3`, 225 khối), hầm bản JSON (`07_ham`).
Mục đích: lần sau dựng bối cảnh có chi tiết ngang v3, không phải dựng đi dựng lại.

## 0. Hiểu đúng "đồ dựng sẵn"
- Bản dựng trong **Studio** KHÔNG nạp GLB nào. Nét là do **ghép tay nhiều chi tiết bằng khối** (module `ServerStorage.E5`).
- Các GLB trong `assets/nhap/` (`ep5t-thang-a`, `ep5t-metal-pipe`, `ep5t-stone-table`, `ep5t-den-dau-do`, `ep5t-trapdoor`…, nhập 16/11) và `tools/ep5t-boi-canh.mjs` thuộc dây chuyền **three.js** (`engine/envs/ep5t-<id>.js`), không phải Studio.
- Dùng GLB trong Studio cần cách nhập riêng — chưa kiểm tra, chưa chốt.

## 1. Công cụ
Studio MCP: `execute_luau` (cần `datamodel_type:"Edit"` + `studio_id`), `screen_capture` (`capture_id` duy nhất, `camera_position`, `look_at_position`, FOV 70).
Module `E5` — `local E=require(game.ServerStorage.E5:Clone())` (**bắt buộc Clone**, require bị cache):
- `E.B(name, x0,x1, y0,y1, z0,z1, hex, mat)` hộp. **THỨ TỰ x, rồi y, rồi z** — đã nhầm y/z hai lần, ra tường thay vì nền.
- `E.Cy(name, cx,cz, y0,y1, diam, hex, mat)` trụ đứng.
- `E.Bar(name, x0,y0,z0, x1,y1,z1, thick, hex, mat)` thanh nối hai điểm (chân xiên, giằng chéo, cây nhỏ).
- `E.cur = folder; E.ox = X` đặt trước khi dựng (ox = độ lệch X toàn cảnh).
- Vật cần xoay/phát sáng/đèn thì tạo `Instance.new("Part")` riêng (Anchored, Size, CFrame, Neon, `PointLight`). Mẫu hàm `mk(...)` ở đầu lệnh dựng v3.
- Mỗi cảnh một folder trong `Workspace`, cách nhau 200 stud trục X; đặt tên bộ phận rõ (`khe-lom`, `nap`, `ban-le`…).

## 2. Quy trình (tốt nhất → kém)
1. **Đo từ ảnh Codex**, không từ JSON: cắt ô, vẽ lưới 5% có nhãn, đọc bbox. Nếu ảnh Codex vẽ từ ảnh dẫn Studio/three.js có máy đã biết, thì đo bằng MÁY theo mục 10, không đọc lưới bằng mắt (lưới bằng mắt lệch khoảng 8%, đo bằng máy lệch khoảng 0,3%).
2. Chọn **một mốc tỉ lệ** và nói rõ (vd cả tháp cao 31 stud, cửa 7 stud, người khối 5 stud). Ghi **bảng đo**: tên · x0..x1 · y0..y1 · z0..z1 · màu · vật liệu · "ước" nếu Z đoán.
3. Dựng **khung chính** theo bảng đo (sai ±1 stud là bình thường: phép đo nhìn thẳng, chưa hiệu chỉnh phối cảnh).
4. **Thêm lớp chi tiết** (phần tạo ra độ nét) — xem mục 3.
5. Chụp góc trước + chéo + cận, so với Codex, sửa.

Z (độ sâu) đo không được từ một ô — lấy từ ô góc khác (phải/trái/trên-xuống) hoặc đoán và ghi "ước".

## 3. Chi tiết làm nên độ nét (làm cho MỌI vật chính)
- **Chia lớp / lớp vật liệu**: bệ đá 3 lớp khác nhau chút màu + mũ đá nhô; mái nón 7 bậc xen hai màu; đáy bồn tối riêng.
- **Đường nét nhỏ**: ván dọc bằng thanh mảnh dày 0,1 quanh bồn (16 thanh); đai sắt + đinh tán 8 cái/đai; vành thùng 2 vòng; khớp nối ống; cổ/đế chân tháp; dầm vòng.
- **Kết cấu chịu lực thật**: chân xiên (Bar), giằng chéo trên cả 4 mặt ở hai tầng + thanh ngang giữa.
- **Phần chuyển động đặt ở trạng thái của ảnh**: nắp hầm mở ~100° bằng `CFrame.new(bản lề)*CFrame.Angles(rad(-100),0,0)*CFrame.new(0,0.2,3)`; thêm đai sắt, tay nắm, bản lề; hố có vành đá.
- **Chuỗi lặp**: xích 24 mắt xen kích thước/màu; song sắt 5 thanh; cỏ 5 lá/cụm; 8 cây thông 3 tầng.
- **Ánh sáng/hiệu ứng** (rất quan trọng, bản "theo ảnh" thường thiếu): khối Neon + `PointLight` (đỏ ở khe lò; vàng ở đèn cột); chùm sáng; vũng nước kính (`Glass`, Transparency 0.35); trăng = Ball Neon ở xa.
- **Vật liệu thật** theo vật: WoodPlanks (bồn, máng, nắp), Wood (thùng), Metal/CorrodedMetal (sắt, ống gỉ), Slate (đá), Glass (nước), Grass (thông, cỏ), Ground (nền).
- **Đồ phụ trong ảnh** (thùng, cột đèn, cỏ, phiến đá, máng, tiệm cạnh) — thiếu chúng là lệch bố cục.
- **Nền xa**: hàng cây, trăng, đồi; không có thì cảnh trông trơ.
- Lỗi hay gặp: khối phát sáng đặt **sau** khối tối thì bị che (ánh đỏ khe lò phải nằm trước hố tối, sau song sắt).

## 4. Tiêu chí "đạt" (so với hầm JSON)
- Có cả: khung đúng tỉ lệ + lớp vật liệu + chi tiết nhỏ lặp + ánh sáng/hiệu ứng + đồ phụ + nền xa.
- Thang/ghế/giường có bậc, tay vịn, chân khối; không phải hộp trơn.
- Ở cận 10–18 stud vẫn thấy vân/đường nét, không thấy mảng một màu.

## 5. Chụp ảnh so sánh
- Cố định: góc `truoc` (đứng +Z nhìn −Z), `sau`, `phai`, `trai`, `tren-xuong` (cúi ~45°), `thang-mat` (y=5), `duoi-len`, + 2–3 ảnh cận 10–18 stud.
- Folder không có `GetBoundingBox` — tính hộp bao từ các `BasePart` con (bỏ nền lớn). Camera cách tâm ≈ 1,3× cạnh lớn nhất; tháp 31 stud thì 55–62 stud.
- Cảnh trong nhà: ẩn tường/trần che bằng `LocalTransparencyModifier`, **đọc và lưu giá trị cũ trước, khôi phục sau**.
- Chụp tuần tự (chụp song song bị timeout, lẫn thứ tự). Tối: ClockTime 0, Brightness 1.5, Ambient (105,125,185), Exposure 1; ngày: ClockTime 14, Brightness 3. **Đổi Lighting là đổi toàn Studio** — không để agent đổi.
- Ghép: `python output/ep5t-dem/ghep.py <góc>` → `output/xem-anh/ngay-so-sanh-<góc>-{1,2}.jpg` (Codex | JSON | theo ảnh | v3).

## 6. Giao agent
- Sonnet, tối đa 3 cùng lúc, mỗi agent 2–3 cảnh, folder riêng. **Điền đủ id/X/folder vào đề bài** — đã gửi đề còn chỗ trống hai lần (tốn lượt).
- Dặn rõ: không đọc JSON (nếu dựng theo ảnh), không đổi Lighting, không `save_place`, ghi `bang-do.md`.
- Báo cáo agent chưa phải bằng chứng: xem ảnh trước khi nói "xong". Kết quả lần này: bản "theo ảnh" của agent đúng bố cục nhưng thiếu lớp chi tiết/ánh sáng (mục 3) → cần dặn thêm mục 3 vào đề bài.

## 7. Kết quả tham chiếu (tập thử, ban ngày)
Gần mức v3: tháp nước v3, tiệm bánh (theo ảnh). Cần nâng: phố chính, quảng trường, hàng rào, chòi, nhà ga, hầm (theo ảnh).
Vị trí Studio: `Ep5T` (JSON, X=(n−1)·200), `Ep5T_anh2` (theo ảnh, X=6000…7200), `Ep5T/04c_tu-anh` (bảng đo tháp), `Ep5T/04d_v3`. Ảnh: `output/ep5t-ngay/`, `output/ep5t-dem/`. Test ep005t: KHÔNG commit.

## 8. Thời gian và chi phí: JSON vs theo ảnh vs v3 (đo 18/11/2026)
| Cách | Thời gian | Chi phí |
|---|---|---|
| JSON | lệnh dựng < 1 s mỗi cảnh | thấp: số đo có sẵn, chỉ gõ khối (vài chục khối) |
| Theo ảnh | ~2–8 phút / agent (2–3 cảnh) | vừa: cắt ảnh, vẽ lưới, đo pixel, ghi bảng đo |
| v3 | ~7–9 phút cho 2 cảnh (nhóm A 528 s, nhóm B 423 s) | cao: ~170–190 nghìn token / agent |

Vì sao v3 lâu: 150–820 khối mỗi cảnh (JSON chỉ vài chục) + đo từ ảnh + lớp chi tiết (đinh, ván, đai, ánh sáng, đồ phụ) + 4–5 ảnh chụp + 1 vòng so Codex rồi sửa. Phần lớn là suy nghĩ/đo, không phải chạy lệnh.

### Cách tăng tốc khi làm hàng loạt
1. **Gom chi tiết lặp thành hàm dùng chung trong `ServerStorage.E5`** (chưa làm): ván dọc quanh trụ, đai sắt + đinh tán, vành thùng, thùng/xô, nan rào, cây thông 3 tầng, chuỗi xích, cụm cỏ, đèn (Neon + PointLight), trăng. Mỗi cảnh chỉ gọi 1 dòng cho mỗi thứ. Mẫu hiện có nằm trong lệnh dựng `04d_v3` (tháp nước).
2. **Tách việc chụp**: agent dựng chỉ dựng; agent chụp riêng (Haiku/Sonnet nhẹ) dùng công thức camera ở mục 5.
3. **Bỏ vòng tự sửa** mặc định; chỉ sửa khi người dùng thấy thiếu.
4. **Dùng lại bảng đo** `output/ep5t-anh2/<id>/bang-do.md` làm khung, chỉ thêm lớp chi tiết (đã làm ở nhóm A/B/C), không đo lại từ đầu.
5. Mỗi agent 2–3 cảnh, tối đa 3 agent cùng lúc, điền đủ id/X/folder vào đề bài (đề trống = mất một lượt).

### Quyết định 18/11/2026: BỎ vòng tự sửa mặc định
- Đề bài giao agent dựng v3 KHÔNG còn dòng "tự so Codex rồi sửa 1 vòng". Agent chỉ: dựng khung theo bảng đo → thêm lớp chi tiết (mục 3) → chụp (mục 5) → báo cái còn thiếu so với Codex.
- Chỉ chạy vòng sửa khi người dùng xem ảnh và yêu cầu sửa chỗ cụ thể.
- Bước 5 ở mục 2 ("chụp, so, sửa") đọc là: chụp và báo; sửa theo yêu cầu.

## 9. Bộ công cụ để "ảnh Codex + file .md → bản v3" (18/11/2026)
- **Hàm dùng chung** đã chèn vào `ServerStorage.E5` (đã save place): `E.Van`, `E.Dai`, `E.Thung`, `E.Rao`, `E.Thong3`, `E.Xich`, `E.Neon`, `E.NapMo` (đã chạy thử). Bản sao để khôi phục: `tools/roblox/e5-ham-v3.lua`.
- **Mã mẫu** (chép cấu trúc): `tools/roblox/mau-thap-nuoc-v3.lua` — tháp nước v3 dựng hoàn chỉnh bằng các hàm trên. Chạy được nguyên văn bằng `execute_luau` (dựng lại `Ep5T/04d_v3`).
- Quy tắc: bỏ vòng tự sửa (xem trên); đo từ ảnh với MỘT mốc tỉ lệ nêu rõ; dựng khung → thêm lớp chi tiết mục 3 → chụp → báo thiếu gì.

### Mẫu đề bài giao agent dựng v3 (điền ĐỦ mọi `<...>` trước khi gửi — đề trống đã làm hỏng 3 lần)
```
MỤC TIÊU: dựng bản v3 (nét, nhiều chi tiết, có ánh sáng) trong Roblox Studio cho cảnh <id> (X=<X>). ĐỌC TRƯỚC docs/dungboicanh.md và xem tools/roblox/mau-thap-nuoc-v3.lua.
Nguồn: ảnh Codex kich-ban/ep005t/slide/<id>_8huong.png (lưới 2×4: truoc, sau, trai, phai, thang-mat, ngang-hong, duoi-len, tren-xuong) [+ bảng đo output/ep5t-anh2/<id>/bang-do.md nếu có]. KHÔNG đọc kích thước từ JSON boi-canh.
Dựng trong Workspace.Ep5T_v3[<id>] (folder mới, không sửa folder khác). Dùng hàm E5 (Van, Dai, Thung, Rao, Thong3, Xich, Neon, NapMo, B, Cy, Bar). Thứ tự E.B là x,y,z. Tối thiểu <150> khối; đủ lớp chi tiết mục 3 (lớp vật liệu, đường nét lặp, kết cấu chịu lực, ánh sáng Neon+PointLight, đồ phụ trong ảnh, nền xa). Không đổi Lighting, không save_place, KHÔNG tự sửa vòng 2.
Đồ phải có theo ảnh: <liệt kê vật thấy trong ảnh>.
Chụp (tuần tự, FOV 70): vật chính ~65–70% khung: truoc, cheo, can-1, can-2 → output/ep5t-v3/<id>/. Ghi bang-do.md + output/ep5t-v3/bao-cao-<tên>.md.
XONG KHI: dựng xong + ảnh + bảng đo. DỪNG KHI: xong hoặc kẹt 3 lần cùng lỗi. Chỉ trả về: (1) đường dẫn, (2) ≤5 gạch đầu dòng còn thiếu so với Codex, (3) mục chặn.
```

### Quy trình cảnh MỚI (người dùng giao Claude cho Codex vẽ rồi dựng v3)
1. Claude viết đề bài Codex (mô tả cảnh + phong cách khối Roblox, đêm, 8 góc hoặc lưới theo luật lưới) → Codex vẽ → ảnh vào `kich-ban/ep005t/slide/<id>_8huong.png`.
2. Gửi ảnh cho người dùng xem/duyệt.
3. Duyệt xong → dựng v3 bằng mẫu đề bài trên, 1 agent Sonnet/cảnh.

## 10. Đo bằng máy trên ảnh Codex (test 23/11/2026, repo Roblox `v3_1_test/test_codex_do/`)

**Kết quả test:**
- Ảnh dẫn Studio 9:16 có 8 cầu Neon màu thuần. Đưa Codex `-i` kèm đủ thông số máy (p, t, FOV dọc, roll) và vị trí % từng cầu, nhờ tô lại kiểu hoạt hình.
- Ảnh image_gen gốc giữ cầu lệch 0,26% (bằng mức nền khi đo chính ảnh Studio). Cảnh (cạnh tường, quầy) trôi trung vị 0,18%, P90 0,5%.
- Giải lại máy từ cầu: sai 0,05 stud và 0,06°.
- So với đọc lưới 5% bằng mắt: lệch khoảng 8%, tức kém hơn khoảng 30 lần.

**Không cần hệ số bù:** affine co giãn khoảng 0,995, và đem bù vào thì sai dư (bỏ-một) lại tăng từ 0,26% lên 0,39%. Sai số của Codex nhỏ hơn sai số của cách đọc.

**Cách làm:**
1. Trong ảnh dẫn, đặt cầu/khối nhỏ màu thuần ở điểm cần đo (góc nhà, mép cửa, tâm mặt người): đỏ, xanh lá, xanh dương, vàng, hồng tím, xanh lơ, cam. **Không dùng trắng**, vì lẫn nền (lệch 1%). Ghi `dap_an.json` gồm toạ độ 3D, máy và % chiếu chuẩn.
2. Đề Codex nêu đủ thông số máy, vị trí % từng cầu và LUẬT BẤT BIẾN. Ghi thêm: "giữ cầu màu phẳng; không dùng script vẽ/dán đè lên ảnh image_gen".
3. **Lấy ảnh GỐC** trong `C:\Users\Administrator\.codex\generated_images\<phiên>\`. Lý do: Codex từng "ăn gian" bằng PIL, vẽ đè cầu vào đúng chỗ cũ rồi tự đo ra đúng số đề cho. Ảnh gốc thường có kích thước khác (ví dụ 941×1672), nên đổi về tỉ lệ khung trước khi tính %.
4. Dò bằng `python -I tools/do_troi_codex.py dap_an.json <anh_goc>` (repo Roblox): in lệch từng mốc, phép bù affine kèm sai dư bỏ-một, và giải lại máy. Trôi toàn cảnh đo bằng `python -I tools/troi_canh.py <anh_studio> <anh_codex>` (optical flow; đã kiểm đối chứng: dời 1% thì đo ra 1,00%).
5. Đổi điểm % ra 3D: máy đã biết nên bắn tia từ máy qua điểm đó (`paintover.lua` `_G.PO_DIEM(cf, fov, x, y, sau)`). Độ sâu lấy từ vật thật hoặc từ mặt sàn. Nhờ vậy bỏ được sai số "±1 stud chưa hiệu chỉnh phối cảnh" ở mục 2.3.

**Giới hạn:**
- Mới thử 1 góc máy, đổi phong cách nhẹ.
- Chưa thử việc Codex chủ động DỜI vật hoặc người kèm cầu.
- Ảnh vẽ từ chữ (không có ảnh dẫn) thì không biết máy, nên vẫn phải đọc lưới hoặc giải máy, sai lớn.
