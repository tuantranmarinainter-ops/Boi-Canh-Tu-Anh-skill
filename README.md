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
