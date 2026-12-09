# Skill: Dựng bối cảnh từ ảnh (three.js)

Skill Claude Code dựng lại một bối cảnh (phòng, công trình, đồ vật) từ ảnh tham chiếu bằng code, ra `canh.json` cho three.js r187, kèm trang xem 3D có HUD (góc máy đặt sẵn, ẩn/hiện nhóm, độ mềm, vật liệu Mới/Cũ) và đường sang Roblox.

## Cài
Chép thư mục `dung-boi-canh-tu-anh/` vào `.claude/skills/` của dự án (hoặc `~/.claude/skills/`), rồi gọi `/dung-boi-canh-tu-anh` trong Claude Code. Đọc `SKILL.md` để biết các bước.

## Cần
Python 3.12 + `numpy opencv-python pillow scipy playwright` (trình duyệt Edge/Chrome cho Playwright).

## Có gì
- `SKILL.md`: quy trình, luật và bài học (bậc làm mềm, vải + texture vẽ bằng code, chấm vật liệu bằng ảnh cận, HUD).
- `tools/dung_canh.py`: API dựng (`Canh`, `B`, `Cy`, `Tien`, `Vong`, `Goi`, `Luoi`, `Tex`…).
- `tools/xem_canh.py`: chụp ảnh / xuất trang 3D (`--html`, `--kiem`, `--artifact`, `--vl-cu`).
- `tools/cong_dat.py`, `troi_canh.py`, `cau_mau.py`…: đo và cổng đạt.
- `tools/tao_trang_review.py` + `mau_review/`: sinh trang review (artifact) 7 thẻ — Tổng quan, 3D, Vật đơn, Phòng, Sửa đồ, Texture, Còn thiếu — từ `review.json` (mẫu `mau_review/review_mau.json`).
- `tham_chieu/`: tài liệu gốc `dungboicanh.md` và mẫu Lua.

Một số đường dẫn (`tools/phim/`, `tools/buoc_timer.py`, three r187 cục bộ) trỏ về dự án gốc; dùng `--artifact` để lấy three từ CDN khi không có bản cục bộ.

## Skill kèm: canh-sang-roblox-giu-bo (09/12/2026)
Đưa cảnh three.js (canh.json của skill trên) sang Roblox Studio thành tài sản bền, giữ bo/lưới, không qua Blender.
- Cài: chép `canh-sang-roblox-giu-bo/` vào `.claude/skills/`; chép `tools/` vào `tools/plugin_canh/` của dự án; chép `tools/DungCanh.plugin.lua` vào `%LOCALAPPDATA%\Roblox\Plugins\`.
- Cần: Studio bật Beta Feature **CreateAssetAsync**; Python + Pillow + Playwright; Lune 0.11.1 để kiểm .rbxl.
- Kiểm: `python -m pytest canh-sang-roblox-giu-bo/tools/test_gop_luoi.py -q`.
- Kết quả đo: phòng 163 khối dựng ≈70 giây (tải song song 6 luồng), 7 ảnh nhờ nhuộm SurfaceAppearance.Color, chấm mù 7/10.
