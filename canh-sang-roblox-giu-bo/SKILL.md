---
name: canh-sang-roblox-giu-bo
description: Đưa một cảnh three.js (canh.json đã làm mềm, có bo cạnh, texture) sang Roblox Studio thành tài sản bền, giữ nguyên bo/lưới, không qua Blender - xuat_mau.py --gop --nhuom ra du_lieu.json, plugin cục bộ DungCanh (EditableMesh → CreateAssetAsync → MeshPart + SurfaceAppearance, tải song song, nhớ hash), kiểm .rbxl bằng Lune, chụp nhiều góc cố định rồi chấm mù. Dùng khi người dùng nói "đưa cảnh/nhà/phòng sang Roblox giữ bo", "chuyển model three.js sang Roblox không Blender", "plugin dựng cảnh", "biến cảnh thành asset vĩnh viễn". Chỉ cần khối thô thì dùng khoi-tho-sang-roblox; chưa có canh.json thì gọi /dung-boi-canh-tu-anh trước.
---

# Cảnh three.js → Roblox giữ bo (plugin DungCanh)

Mã nguồn: `tools/plugin_canh/` (xuat_mau.py, gop_luoi.py, DungCanh.plugin.lua, kiem_rbxl.luau, xuat_glb.py). Nói tiếng Việt; đo giờ `python tools/buoc_timer.py logs start|end "<việc>" --khau 3.2`.

## Điều kiện (kiểm trước, thiếu thì dừng báo)
1. Studio bật Beta Feature **CreateAssetAsync** và mở lại Studio (thiếu → lỗi "not available yet").
2. Plugin đã chép: `%LOCALAPPDATA%\Roblox\Plugins\DungCanh.plugin.lua`.
3. Place thử RIÊNG (không phải place phim đang làm). Không sửa bản dựng cũ quanh (0,0,0).
4. Lune ở `%LOCALAPPDATA%\lune\0.11.1\lune.exe`; Python có Pillow + Playwright (Edge/Chrome).

## Quy trình
1. **Xuất** (≈5 phút, chạy nền):
   `python -I -X utf8 tools/plugin_canh/xuat_mau.py <canh.json> <KHOÁ> logs/plugin_canh/<tên> --gop --nhuom --doi X,0,Z [--loc regex] [--bo regex] [--may=x,y,z,tx,ty,tz,fov ...]`
   - `--gop`: gộp lưới theo khoá (ảnh + màu + alpha/hai mặt), trần 18k tam giác/50k đỉnh mỗi cụm.
   - `--nhuom`: ảnh không nhân màu, màu đặt bằng `SurfaceAppearance.Color` → số ảnh giảm mạnh (phòng 129 → 7).
   - Đọc dòng tóm tắt: `thiếu` phải rỗng.
2. **Phục vụ dữ liệu**: `python -m http.server <cổng> --bind 127.0.0.1` trong `logs/plugin_canh`.
3. **Dựng**: `workspace:SetAttribute("DungCanh_Lenh","<cổng>|<tên>/du_lieu.json|<Folder>")`, chờ `DungCanh_KetQua` hết "DANG CHAY"; JSON có `ok`, `khoi[].loi`, `giay_tai`. Phòng 163 khối ≈ 70 giây (6 luồng). Asset nhớ theo hash, dựng lại chỉ tải phần mới.
4. **Cổng bền**: người dùng lưu place → `lune run tools/plugin_canh/kiem_rbxl.luau "<tệp.rbxl>" <Folder>` phải ĐẠT (mọi MeshPart có MeshId rbxassetid + SurfaceAppearance). Mở lại place vẫn còn hình.
5. **Chụp + chấm** (không đọc ảnh vào phiên chính):
   - Camera cố định 4 góc/cảnh (trước, trên, 2 góc chéo) + góc khớp ảnh three.js (`--may` của bước 1 ra `ref_<i>.png`).
   - Chụp cửa sổ bằng PrintWindow; khi đổi camera trong một lệnh Luau thì dùng cách "bắt khi hình vừa đổi rồi đứng yên" để không lệch nhịp (HttpService tới localhost bị Assistant chặn).
   - Ghép lưới, giao agent `cham-ab` (Sonnet) chấm mù thang 10 + liệt kê lỗi; gửi lưới bằng SendUserFile. Đạt khi ≥7/10.

## Bài học (đã đo, 09/12/2026)
- **Ảnh tải bằng CreateAssetAsync đôi khi hiện xám (09/12, khăn len nhà TIEM_LEN):** asset Approved, đọc lại bằng EditableImage vẫn đúng điểm ảnh, lưới/UV đúng, nhưng khi vẽ lại ra xám xanh (~170,176,186); 5/12 ảnh khăn+tua dính. Gán lại cùng id không hết. Cách sửa: tải lại đúng file đó bằng `upload_image` (MCP) rồi gán `ColorMapContent` id mới → lên đúng màu. Kiểm: sau khi dựng, đo màu điểm ảnh tại tâm vật màu đậm (WorldToViewportPoint + chụp) so màu trung bình texture; lệch hẳn thì tải lại ảnh đó.
- **Hộp sắc có `map` của three.js phải vào lưới gộp**, không thành Part: three.js tự sinh texture theo `vl` dù canh không khai `tex`; thành Part thì Roblox thay bằng WoodPlanks/Fabric → sàn nâu tím có ô gạch (5 → 7/10 sau khi sửa).
- **Ánh sáng Studio mặc định tối hơn three.js**: Ambient ~120/112/104, OutdoorAmbient ~150/146/140, ShadowSoftness 0.6, ExposureCompensation 0.35, tắt DepthOfField.
- Tải song song 6 luồng: phòng 12 phút → 69 giây, chưa gặp giới hạn tốc độ.
- **GLB qua Open Cloud** (`xuat_glb.py`): ≈2,5 phút/phòng, cần thư mục được duyệt trong Assistant Settings ⟩ MCP Permissions + quyền asset:read/write. Roblox nhập glTF bị **quay 180° quanh Y** (đã thêm node gốc bù). Part xuất thành hộp màu phẳng → mất vật liệu; GLB chỉ có TextureID, không SurfaceAppearance → kém plugin (3–4/10).
- Lằn gỗ nổi rất mỏng (0,11 × 0,05) dán sát tường: nghi vẽ chập/texture ép lên dải hẹp — chưa kết luận, kiểm bằng ảnh cận khi gặp.
- Lune chỉ kiểm cấu trúc .rbxl, không thay chấm hình.
