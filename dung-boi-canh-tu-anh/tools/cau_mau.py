"""Mục 10 dungboicanh.md cho three.js: ảnh dẫn có cầu màu + dap_an.json, và bắn tia từ điểm % trên ảnh ra 3D.

Quy ước máy trùng Roblox (lookAt, +y lên, FOV dọc theo cạnh H, nhìn theo -Z của máy) nên dùng thẳng
tools/giai_goc_may.py (chieu) và tools/do_troi_codex.py (dò cầu, giải lại máy).

  python -I -X utf8 tools/boi_canh/cau_mau.py dan <canh.json> <khoá> <thư mục ra> --may x,y,z,tx,ty,tz,fov --diem "ten:x,y,z" ... [--w 540 --h 960 --sang ngay]
      -> <ra>/dan.png (ảnh dẫn có cầu Neon màu thuần) + <ra>/dap_an.json (P 3D, máy, % chiếu chuẩn "dung")
  python -I -X utf8 tools/boi_canh/cau_mau.py tia <canh.json> <khoá> --may x,y,z,tx,ty,tz,fov --xy 40,62 [--w 9 --h 16]
      -> điểm 3D đầu tiên tia chạm (khối cung/vat/nen hoặc mặt sàn y=0); thay _G.PO_DIEM của paintover.lua
Màu cầu theo thứ tự M1..M7 của do_troi_codex.MAU: đỏ, xanh lá, xanh dương, vàng, hồng tím, xanh lơ, cam. KHÔNG dùng trắng (lẫn nền)."""
import argparse, copy, json, math, pathlib, sys
_D = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(_D)); sys.path.insert(0, str(_D.parent))
import numpy as np

MAU = ['ff0000', '00ff00', '0000ff', 'ffff00', 'ff00ff', '00ffff', 'ff8000']


def _G():
    import giai_goc_may as G   # tools/giai_goc_may.py (hoặc bản chép trong thư mục skill)
    return G


def par_may(m):
    G = _G(); yaw, pitch = G.yp_tu((m['x'], m['y'], m['z']), (m['tx'], m['ty'], m['tz']))
    return [m['x'], m['y'], m['z'], yaw, pitch, 0.0, m['fov']]


def chieu(m, P, W, H):
    xy, sau = _G().chieu(par_may(m), np.array(P, float), W, H)
    return xy, sau


def co_cau(may, P):
    """đường kính cầu: ~1,2% khoảng cách tới máy (tối thiểu 0,6 stud) để cầu đủ điểm ảnh khi máy ở xa."""
    return max(.6, .012 * math.dist((may['x'], may['y'], may['z']), P))


def kiem_anh(im, may, diem, W, H, nguong=110):
    """kiểm trên ảnh dẫn đã vẽ: mỗi cầu phải hiện >= 40% diện tích dự kiến quanh vị trí chiếu, và màu cầu không
    xuất hiện nhiều ở chỗ khác (vật Neon cùng màu sẽ làm do_troi_codex bắt nhầm). -> danh sách lỗi (rỗng = sạch)."""
    a = np.asarray(im.convert('RGB')).astype(int); h, w, _ = a.shape
    xy, sau = chieu(may, [P for _, P in diem], W, H); th = math.tan(math.radians(may['fov']) / 2); loi = []
    yy, xx = np.mgrid[0:h, 0:w]
    for i, ((ten, P), (px, py), d) in enumerate(zip(diem, xy, sau)):
        m = np.abs(a - np.array([int(MAU[i][k:k + 2], 16) for k in (0, 2, 4)])).sum(2) < nguong
        r = co_cau(may, P) / 2 / (d * th) * h / 2   # bán kính cầu (điểm ảnh)
        gan = (xx - px / 100 * w) ** 2 + (yy - py / 100 * h) ** 2 <= (r + 3) ** 2
        thay, du = int((m & gan).sum()), math.pi * r * r
        if thay < .4 * du: loi.append(f'{ten}: bị che ({thay}/{du:.0f} điểm ảnh)')
        if int((m & ~gan).sum()) > max(20, .5 * du): loi.append(f'{ten}: màu {MAU[i]} trùng vật khác ({int((m & ~gan).sum())} điểm ảnh ngoài cầu)')
    return loi


def them_cau(c, diem, may=None):
    """bản sao cảnh c có thêm cầu tự sáng tại các điểm (ten, (x,y,z)), màu theo MAU."""
    c = copy.deepcopy(c)
    for i, (ten, P) in enumerate(diem):
        r = (co_cau(may, P) if may else .6) / 2; x, y, z = P
        c['khoi'].append([f'cau_{ten}', 'vat', x - r, x + r, y - r, y + r, z - r, z + r, MAU[i % len(MAU)], {'hinh': 'cau', 'vl': 'neon', 'sang': True}])
    return c


def tao_dan(c, may, diem, ra, w=540, h=960, sang='ngay'):
    import xem_canh as X
    assert len(diem) <= len(MAU), f'tối đa {len(MAU)} cầu (không dùng trắng)'
    ra = pathlib.Path(ra); ra.mkdir(parents=True, exist_ok=True)
    xy, sau = chieu(may, [P for _, P in diem], w, h)
    assert (sau > 0).all(), 'có cầu ở sau máy'
    ngoai = [t for (t, _), (a, b) in zip(diem, xy) if not (3 <= a <= 97 and 3 <= b <= 97)]
    if ngoai: raise ValueError(f'cầu ngoài khung (cần 3–97%): {", ".join(ngoai)}; lùi máy hoặc bỏ điểm')
    im = X.chup(them_cau(c, diem, may), [may], w, h, sang)[0]; im.save(ra / 'dan.png')
    loi = kiem_anh(im, may, diem, w, h)
    if loi: raise ValueError('ảnh dẫn chưa dùng được (đã lưu dan.png để xem): ' + '; '.join(loi) + ' — dời điểm ra mặt nhìn thấy hoặc bỏ điểm (md mục 10)')
    D = dict(W=w, H=h, roll=0, that=dict(p=[may['x'], may['y'], may['z']], t=[may['tx'], may['ty'], may['tz']], fov=may['fov']),
             diem=[dict(ten=f'M{i + 1} {t}', P=list(P), dung=[round(float(a), 3), round(float(b), 3)]) for i, ((t, P), (a, b)) in enumerate(zip(diem, xy))])
    (ra / 'dap_an.json').write_text(json.dumps(D, ensure_ascii=False, indent=1), encoding='utf8')
    return D


def tia(c, may, x, y, W=9, H=16, loai=('cung', 'vat', 'nen')):
    """điểm % (x, y từ trái-trên) -> (điểm 3D, tên khối chạm | 'san'). Khối xét theo hộp bao."""
    G = _G(); r, u, l = G.rot_cam(*par_may(may)[3:6]); th = math.tan(math.radians(may['fov']) / 2)
    nx, ny = x / 50 - 1, 1 - y / 50
    d = l + nx * th * (W / H) * r + ny * th * u; d /= np.linalg.norm(d)
    o = np.array([may['x'], may['y'], may['z']], float)
    best, ten = math.inf, None
    for b in c['khoi']:
        if b[1] not in loai: continue
        lo, hi = np.array([b[2], b[4], b[6]]), np.array([b[3], b[5], b[7]])
        with np.errstate(divide='ignore', invalid='ignore'):
            t1, t2 = (lo - o) / d, (hi - o) / d
        tn, tf = np.nanmax(np.minimum(t1, t2)), np.nanmin(np.maximum(t1, t2))
        if tf >= max(tn, 0) and 0 < tn < best: best, ten = tn, b[0]
    if d[1] < 0:
        t0 = -o[1] / d[1]
        if t0 < best: best, ten = t0, 'san'
    if ten is None: return None, None
    return (o + best * d).round(3).tolist(), ten


def _may(s):
    v = [float(t) for t in s.split(',')]
    return dict(x=v[0], y=v[1], z=v[2], tx=v[3], ty=v[4], tz=v[5], fov=v[6] if len(v) > 6 else 70)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    a = argparse.ArgumentParser(); s = a.add_subparsers(dest='lenh', required=True)
    d = s.add_parser('dan'); d.add_argument('canh'); d.add_argument('khoa'); d.add_argument('ra'); d.add_argument('--may', required=True)
    d.add_argument('--diem', nargs='+', required=True); d.add_argument('--w', type=int, default=540); d.add_argument('--h', type=int, default=960); d.add_argument('--sang', default='ngay')
    t = s.add_parser('tia'); t.add_argument('canh'); t.add_argument('khoa'); t.add_argument('--may', required=True); t.add_argument('--xy', required=True)
    t.add_argument('--w', type=float, default=9); t.add_argument('--h', type=float, default=16)
    g = a.parse_args()
    c = json.loads(pathlib.Path(g.canh).read_text(encoding='utf8'))[g.khoa]
    if g.lenh == 'dan':
        diem = [(p.split(':')[0], tuple(float(v) for v in p.split(':')[1].split(','))) for p in g.diem]
        D = tao_dan(c, _may(g.may), diem, g.ra, g.w, g.h, g.sang)
        for p in D['diem']: print(f"{p['ten']:<14} {p['P']} -> {p['dung'][0]:.1f}% {p['dung'][1]:.1f}%")
        print('ảnh dẫn', pathlib.Path(g.ra) / 'dan.png', '· đáp án', pathlib.Path(g.ra) / 'dap_an.json')
    else:
        x, y = (float(v) for v in g.xy.split(','))
        P, ten = tia(c, _may(g.may), x, y, g.w, g.h)
        print('không chạm gì' if P is None else f'chạm {ten} tại {P}')


if __name__ == '__main__':
    main()
