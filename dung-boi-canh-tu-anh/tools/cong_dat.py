"""Cổng "đạt" cho bối cảnh dựng từ ảnh: đo bằng máy + kiểm 6 lớp chi tiết + lưới ghép gốc|dựng.

  python -I -X utf8 tools/boi_canh/cong_dat.py --goc <ảnh gốc> --dung <ảnh three.js chụp đúng góc máy> --canh <canh.json> --khoa <khoá>
         --ra <thư mục> [--che-do cau|luoi] [--nguong <% trung vị>]
1) Trôi cảnh: optical flow (Farneback) trên vùng có cạnh của ảnh gốc -> trung vị / P90 (% khung). Cùng phép đo với
   tools/troi_canh.py (đối chứng 23/11: dời 1% đo ra 1,00%). Ngưỡng mặc định: che-do cau 1%, luoi 10% (tạm, chỉnh khi chạy thử).
2) Sáu lớp (mục 3–4 dungboicanh.md) đếm từ dữ liệu: vật liệu >= 3 loại, nét lặp (>= 1 nhóm cùng tên >= 5 khối),
   kết cấu (>= 4 thanh), ánh sáng (>= 1 khối sáng hoặc đèn), đồ phụ (>= 3 khối loại 'vat'), nền xa (>= 1 khối loại 'xa').
3) Xuyên sàn / khe chân (kiem_san, từ kiem_xuyen.py của c41): đồ 'vat' lún vào sàn > 0,03 stud = LỖI; hở chân 0,1..0,6 stud mà
   không chạm khối nào = cảnh báo. Đồ cố ý chôn (bụi cỏ, cọc): ghi c['cho_xuyen'] = [tiền tố tên] trong script dựng.
4) Ghép gốc | dựng thành một ảnh ~800px rộng: <ra>/<khoá>_luoi.jpg; báo cáo <ra>/<khoá>_cong.md.
ĐẠT khi đủ 6 lớp, không đồ nào xuyên sàn VÀ: che-do cau: trôi <= 1% và độ tin >= 0,6; che-do luoi (ảnh bất kỳ, nền trơn): IoU bóng >= 0,75 và chân trời mái <= 5%. In một dòng KẾT LUẬN; mã thoát 0 = ĐẠT, 1 = CHƯA ĐẠT."""
import argparse, collections, json, pathlib, re, sys

NGUONG = {'cau': 1.0, 'luoi': 10.0}   # trôi (chế độ cau); che-do luoi chấm bằng bóng, trôi chỉ in tham khảo
BONG_IOU, BONG_CHAN_TROI = 0.75, 5.0   # chế độ luoi: IoU bóng >= 0,75 VÀ chân trời mái lệch trung vị <= 5% (chốt 04/12 từ lâu đài)
TIN = 0.6   # độ tin tối thiểu (tương quan sau nắn); dưới mức này phép đo trôi không dùng được


def troi(goc, dung, rong=360):
    import cv2, numpy as np
    a, b = cv2.imread(str(goc), 0), cv2.imread(str(dung), 0)
    if a is None or b is None: raise FileNotFoundError(f'không đọc được ảnh: {goc if a is None else dung}')
    W = rong; H = max(8, round(rong * a.shape[0] / a.shape[1]))
    a = cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA); b = cv2.resize(b, (W, H), interpolation=cv2.INTER_AREA)
    af = cv2.GaussianBlur(a.astype(np.float32), (0, 0), 1.5)
    ea = np.hypot(cv2.Sobel(af, cv2.CV_32F, 1, 0), cv2.Sobel(af, cv2.CV_32F, 0, 1))
    f = cv2.calcOpticalFlowFarneback(a, b, None, .5, 4, 31, 5, 7, 1.5, 0)
    mag = np.hypot(f[..., 0] / W * 100, f[..., 1] / H * 100)
    w = ea > np.percentile(ea, 80)
    if not w.any(): w = ea >= 0   # ảnh phẳng: đo cả khung
    # độ tin: nắn ảnh dựng theo dòng chảy về ảnh gốc, tương quan chuẩn hoá trên vùng cạnh. Hai ảnh khác hẳn thì flow ra số nhỏ
    # nhưng nắn xong vẫn không giống -> độ tin thấp -> không được coi là đạt (đối chứng 04/12: ảnh Roblox góc khác ra trôi 0,71%).
    gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    bw = cv2.remap(b, gx + f[..., 0], gy + f[..., 1], cv2.INTER_LINEAR).astype(np.float32)
    x, y = a.astype(np.float32)[w], bw[w]; x, y = x - x.mean(), y - y.mean()
    tin = float((x * y).sum() / (np.sqrt((x * x).sum() * (y * y).sum()) + 1e-6))
    o = []
    for r in range(4):
        for c in range(4):
            sl = (slice(r * H // 4, (r + 1) * H // 4), slice(c * W // 4, (c + 1) * W // 4)); m = w[sl]
            o.append(float(np.median(mag[sl][m])) if m.any() else 0.0)
    return dict(trung_vi=float(np.median(mag[w])), p90=float(np.percentile(mag[w], 90)), o=o, tin=tin)


def mat_na(p, W=490):
    """bóng vật trên nền trơn: nền = trung vị điểm ảnh viền khung; bỏ chữ watermark trắng/xám không màu; giữ mảng lớn nhất."""
    import cv2, numpy as np
    a = cv2.imread(str(p)); H = max(8, round(W * a.shape[0] / a.shape[1]))
    a = cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA).astype(int)
    nen = np.median(np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]]), 0)
    m = (np.abs(a - nen).sum(2) > 60) & ~((a.max(2) - a.min(2) < 22) & (a.min(2) > 110))
    m = cv2.morphologyEx(m.astype('uint8'), cv2.MORPH_OPEN, np.ones((7, 7), 'uint8'))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    return (lab == 1 + np.argmax(st[1:, 4])) if n > 1 else m.astype(bool)


def bong(goc, dung):
    """so bóng (ảnh bất kỳ, nền trơn): IoU + đường chân trời mái (đỉnh bóng từng cột) lệch trung vị/P90 % chiều cao.
    Đối chứng 04/12 (lâu đài 1 ảnh mặt trước): tự so 1,00 / 0%; bản dựng IoU 0,80, chân trời 4,1% (mắt chấm bố cục 7/10)."""
    import numpy as np
    A = mat_na(goc); B = mat_na(dung, A.shape[1])
    if B.shape != A.shape:
        import cv2; B = cv2.resize(B.astype('uint8'), (A.shape[1], A.shape[0]), interpolation=cv2.INTER_NEAREST).astype(bool)
    H = A.shape[0]; top = lambda m: np.array([np.argmax(c) if c.any() else -1 for c in m.T])
    ta, tb = top(A), top(B); ok = (ta >= 0) & (tb >= 0); e = np.abs(ta[ok] - tb[ok]) / H * 100 if ok.any() else np.array([100.])
    return dict(iou=float((A & B).sum() / max(1, (A | B).sum())), chan_troi=float(np.median(e)), chan_troi_p90=float(np.percentile(e, 90)))


def sau_lop(c):
    k = c['khoi']; th = lambda b: b[9] if len(b) > 9 else {}
    vl = {th(b).get('vl') for b in k} - {None}
    nhom = collections.Counter(re.sub(r'\d+$', '', b[0]) for b in k)
    lap = sorted((n, s) for n, s in nhom.items() if s >= 5)
    thanh = sum(1 for b in k if th(b).get('hinh') == 'thanh')
    sang = sum(1 for b in k if th(b).get('sang')) + len(c.get('den', []))
    vat = sum(1 for b in k if b[1] == 'vat'); xa = sum(1 for b in k if b[1] == 'xa')
    return [('lớp vật liệu', len(vl) >= 3, f'{len(vl)} loại: {", ".join(sorted(vl))}'),
            ('nét lặp', bool(lap), ', '.join(f'{n}×{s}' for n, s in lap[:6]) or 'không nhóm nào ≥5'),
            ('kết cấu chịu lực', thanh >= 4, f'{thanh} thanh'),
            ('ánh sáng / hiệu ứng', sang >= 1, f'{sang} khối sáng + đèn'),
            ('đồ phụ', vat >= 3, f'{vat} khối loại vat'),
            ('nền xa', xa >= 1, f'{xa} khối loại xa')]


def kiem_san(c, sai=.03, khe=.1, cua=.6):
    """đồ 'vat' xuyên sàn / hở chân. Sàn = khối 'nen', hoặc tấm 'cung' nằm ngang (dày <= 1,5, rộng >= 4×4) chồng >= 30% mặt bằng đồ.
    Bỏ qua thanh / hộp xoay (hộp bao rộng hơn khối thật). Trả {'xuyen': [(đồ, sàn, sâu)], 'ho': [(đồ, sàn, khe)]}."""
    K = c['khoi']; xien = lambda m: len(m) > 9 and m[9].get('hinh') in ('thanh', 'hop_xoay')
    mien = tuple(c.get('cho_xuyen', []))
    la_san = lambda m: not xien(m) and (m[1] == 'nen' or (m[1] == 'cung' and m[5] - m[4] <= 1.5 and m[3] - m[2] >= 4 and m[7] - m[6] >= 4))
    def chong(k, m):
        dx = min(k[3], m[3]) - max(k[2], m[2]); dz = min(k[7], m[7]) - max(k[6], m[6])
        return max(0, dx) * max(0, dz) / max(1e-9, (k[3] - k[2]) * (k[7] - k[6]))
    ra = dict(xuyen=[], ho=[])
    for k in K:
        if k[1] != 'vat' or xien(k) or k[5] - k[4] <= .02 or (mien and k[0].startswith(mien)): continue
        S = [m for m in K if m is not k and la_san(m) and chong(k, m) >= .3]
        # lún: đỉnh sàn nằm trong thân đồ. Sàn 'cung' chỉ tính khi lún nông (sâu hơn là đồ gắn xuyên qua tấm, không phải đặt sàn).
        lun = [m for m in S if m[4] < k[4] - .01 and k[4] + sai < m[5] < k[5] and (m[1] == 'nen' or m[5] - k[4] <= cua)]
        if lun:
            m = max(lun, key=lambda m: m[5]); ra['xuyen'].append((k[0], m[0], round(m[5] - k[4], 3))); continue
        duoi = [m for m in S if m[5] <= k[4] + sai]
        if not duoi: continue
        san = max(duoi, key=lambda m: m[5]); ho = k[4] - san[5]
        if not khe < ho <= cua: continue
        if not any(m is not k and m is not san and all(min(k[i + 1], m[i + 1]) - max(k[i], m[i]) >= -sai for i in (2, 4, 6)) for m in K):
            ra['ho'].append((k[0], san[0], round(ho, 3)))
    return ra


def ghep(goc, dung, ra, rong=800):
    from PIL import Image, ImageDraw
    A, B = Image.open(goc).convert('RGB'), Image.open(dung).convert('RGB')
    h = round((rong - 10) / 2 * A.height / A.width); w = (rong - 10) // 2
    A, B = A.resize((w, h)), B.resize((w, h))
    G = Image.new('RGB', (rong, h + 24), (20, 20, 20)); G.paste(A, (0, 24)); G.paste(B, (w + 10, 24))
    d = ImageDraw.Draw(G); d.text((6, 5), 'GỐC', fill=(255, 255, 255)); d.text((w + 16, 5), 'DỰNG three.js', fill=(255, 255, 255))
    G.save(ra, quality=88)
    return ra


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    a = argparse.ArgumentParser()
    for k in ('goc', 'dung', 'canh', 'khoa', 'ra'): a.add_argument('--' + k, required=True)
    a.add_argument('--che-do', default='luoi', choices=('cau', 'luoi')); a.add_argument('--nguong', type=float)
    g = a.parse_args()
    ng = g.nguong if g.nguong is not None else NGUONG[g.che_do]
    c = json.loads(pathlib.Path(g.canh).read_text(encoding='utf8'))[g.khoa]
    out = pathlib.Path(g.ra); out.mkdir(parents=True, exist_ok=True)
    t = troi(g.goc, g.dung); L = sau_lop(c)
    S = kiem_san(c)
    liet = lambda ds: ', '.join(f'{a} / {b} {d:g}' for a, b, d in ds[:8]) + (f' … (+{len(ds) - 8})' if len(ds) > 8 else '')
    luoi = ghep(g.goc, g.dung, out / f'{g.khoa}_luoi.jpg')
    b = bong(g.goc, g.dung) if g.che_do == 'luoi' else None
    dat_troi = (b['iou'] >= BONG_IOU and b['chan_troi'] <= BONG_CHAN_TROI) if b else (t['trung_vi'] <= ng and t['tin'] >= TIN); dat_lop = all(x[1] for x in L); dat = dat_troi and dat_lop and not S['xuyen']
    dong = [f'# Cổng đạt: {g.khoa} ({c.get("ten", "")})', '',
            f'- Cách đo: **{g.che_do}** · ngưỡng trung vị ≤ {ng:g}%',
            f'- Trôi cảnh: trung vị **{t["trung_vi"]:.2f}%**, P90 {t["p90"]:.2f}%, độ tin {t["tin"]:.2f} (cần ≥ {TIN}) → {"ĐẠT" if dat_troi else ("KHÔNG ĐO ĐƯỢC: hai ảnh quá khác, kiểm lại góc máy" if t["tin"] < TIN else "CHƯA ĐẠT")}',
            '- Trôi theo ô 4×4 (%): ' + ' | '.join(' '.join(f'{v:.1f}' for v in t['o'][r * 4:r * 4 + 4]) for r in range(4)),
            *([f'- **Bóng (chấm chính của chế độ lưới):** IoU **{b["iou"]:.2f}** (cần ≥ {BONG_IOU}), chân trời mái lệch trung vị **{b["chan_troi"]:.1f}%** (cần ≤ {BONG_CHAN_TROI:g}%), P90 {b["chan_troi_p90"]:.1f}% → {"ĐẠT" if dat_troi else "CHƯA ĐẠT"}',
               '- (Trôi optical flow ở chế độ lưới chỉ để tham khảo: ảnh vẽ khác phong cách thì độ tin thấp là bình thường.)'] if b else []),
            f'- Số khối: {len(c["khoi"])} · đèn: {len(c.get("den", []))}', f'- Xuyên sàn: **{len(S["xuyen"])}** đồ' + (f' ❌ (đồ / sàn, lún stud): {liet(S["xuyen"])}' if S['xuyen'] else ' ✅'),
            f'- Hở chân (chỉ cảnh báo): {len(S["ho"])} đồ' + (f' ⚠️ {liet(S["ho"])}' if S['ho'] else ''),
            '', '| Lớp | Kết quả | Chi tiết |', '|---|---|---|']
    dong += [f'| {n} | {"✅" if ok else "❌"} | {ct} |' for n, ok, ct in L]
    dong += ['', f'Lưới gốc|dựng: `{luoi}`', '', f'**KẾT LUẬN: {"ĐẠT" if dat else "CHƯA ĐẠT"}**']
    (out / f'{g.khoa}_cong.md').write_text('\n'.join(dong) + '\n', encoding='utf8')
    if b: print(f'bóng IoU {b["iou"]:.2f} (cần ≥ {BONG_IOU}) · chân trời mái {b["chan_troi"]:.1f}% (cần ≤ {BONG_CHAN_TROI:g}%)')
    print(f'trôi trung vị {t["trung_vi"]:.2f}% (ngưỡng {ng:g}%), độ tin {t["tin"]:.2f} (cần ≥ {TIN}) · lớp thiếu: {", ".join(n for n, ok, _ in L if not ok) or "không"}')
    print(f'xuyên sàn {len(S["xuyen"])} · hở chân {len(S["ho"])} (cảnh báo)' + (f' · {liet(S["xuyen"])}' if S['xuyen'] else ''))
    print(f'báo cáo {out / (g.khoa + "_cong.md")} · lưới {luoi}')
    print('KẾT LUẬN:', 'ĐẠT' if dat else 'CHƯA ĐẠT')
    sys.exit(0 if dat else 1)


if __name__ == '__main__':
    main()
