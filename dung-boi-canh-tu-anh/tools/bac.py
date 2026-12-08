"""Bậc làm mềm: gán bậc cho khối canh.json, tính bán kính bo, đếm tam giác.
Dùng chung cho skill A (tools/boi_canh) và skill B (tools/lam_muot_3js). Chỉ dùng thư viện chuẩn."""
import json
import math
import re
import sys
from pathlib import Path

BANG_MAC_DINH = Path(__file__).with_name('bac_lam_mem.json')
HE_SO_TOI_DA = 0.45          # r luôn <= 0,45 x cạnh nhỏ nhất (như hop() của kit_dx.js)
EPS_DINH = 0.01              # khoảng cách mặt dính (stud)
TL_CHONG_DINH = 0.5          # phần chồng >= 50 % mặt nhỏ


def nap_bang(duong=None):
    with open(duong or BANG_MAC_DINH, encoding='utf8') as f:
        return json.load(f)


# ---------------------------------------------------------------- khớp tên
def _doan(s):
    return [d for d in re.split(r'[-_]|\d+', s.lower()) if d]


def _co_day(doan, tu):
    """Dãy đoạn `tu` xuất hiện liền nhau trong `doan`."""
    n = len(tu)
    return n > 0 and any(doan[i:i + n] == tu for i in range(len(doan) - n + 1))


def _ho_vl(vl):
    """Trả về các dạng khớp của vật liệu: nguyên khoá và họ (trước `_` đầu tiên, bỏ tiền tố T_)."""
    if not vl:
        return set()
    v = str(vl).lower()
    g = v[2:] if v.startswith('t_') else v
    return {v, g, g.split('_')[0]}


def _khop_luat(luat, ten, loai, vl):
    doan = _doan(ten)
    if loai in luat.get('tru_loai', []):
        return False
    for t in luat.get('tru_ten', []):
        if _co_day(doan, _doan(t)):
            return False
    if 'ten' in luat and not any(_co_day(doan, _doan(k)) for k in luat['ten']):
        return False
    if 'tien_to' in luat and not any(ten.startswith(p) for p in luat['tien_to']):
        return False
    if 'vl' in luat and not (_ho_vl(vl) & {str(v).lower() for v in luat['vl']}):
        return False
    return True


def _them(khoi):
    return khoi[9] if len(khoi) > 9 and isinstance(khoi[9], dict) else {}


def _khop_ghi_de(ten, ghi_de):
    if not ghi_de:
        return None
    if ten in ghi_de:
        return ghi_de[ten]
    for k, v in ghi_de.items():
        if k.endswith('*') and ten.startswith(k[:-1]):
            return v
    return None


def _chon(khoi, bang, ghi_de=None, dung_tay=True):
    """-> (bac | None, ly_do). None = loai_bo_qua."""
    ten, loai, th = khoi[0], khoi[1], _them(khoi)
    if dung_tay and th.get('bac'):
        return th['bac'], 'tay'
    g = _khop_ghi_de(ten, ghi_de)
    if g:
        return g, 'ghi_de'
    if loai in bang.get('loai_bo_qua', []):
        return None, 'bo_qua'
    for i, lu in enumerate(bang['luat']):
        if _khop_luat(lu, ten, loai, th.get('vl')):
            return lu['bac'], 'luat:%d' % i
    return bang['mac_dinh'], 'mac_dinh'


def bac_cua(khoi, bang, ghi_de=None):
    return _chon(khoi, bang, ghi_de)[0]


# ---------------------------------------------------------------- bán kính
def _kich_thuoc(khoi):
    th = _them(khoi)
    h = th.get('hinh')
    if h == 'hop_xoay' and th.get('co'):
        return [abs(v) for v in th['co']]
    if h == 'thanh' and th.get('a') and th.get('b'):
        d = th.get('day', 0.2)
        return [d, d, math.dist(th['a'], th['b'])]
    return [abs(khoi[3] - khoi[2]), abs(khoi[5] - khoi[4]), abs(khoi[7] - khoi[6])]


def ban_kinh(khoi, bac, bang, he_so=1.0):
    b = bang['bac'].get(bac)
    if not b or 'seg' not in b or b['seg'] == 0:
        return (0, 0)
    m = min(_kich_thuoc(khoi))
    if 'r_ti_le' in b:
        r = min(b['r_ti_le'] * m, b['r_toi_da'])
    else:
        r = min(b['r'], b['r_toi_da_ti_le'] * m)
    r = min(r * he_so, HE_SO_TOI_DA * m)
    seg = b['nho']['seg'] if 'nho' in b and m < b['nho']['duoi'] else b['seg']   # đồ nhỏ: ít nấc bo
    return (r, seg)


# ---------------------------------------------------------------- mặt dính
def _mat_dinh(a, b):
    """Hai hộp chạm nhau ở một mặt (khoảng cách < EPS, chồng >= 50 % mặt nhỏ)?"""
    for ax in range(3):
        a0, a1, b0, b1 = a[2 + 2 * ax], a[3 + 2 * ax], b[2 + 2 * ax], b[3 + 2 * ax]
        if abs(a1 - b0) < EPS_DINH or abs(b1 - a0) < EPS_DINH:
            o = [i for i in range(3) if i != ax]
            ch = 1.0
            sa = sb = 1.0
            for i in o:
                lo = max(a[2 + 2 * i], b[2 + 2 * i])
                hi = min(a[3 + 2 * i], b[3 + 2 * i])
                if hi <= lo:
                    ch = 0
                    break
                ch *= hi - lo
                sa *= a[3 + 2 * i] - a[2 + 2 * i]
                sb *= b[3 + 2 * i] - b[2 + 2 * i]
            nho = min(sa, sb)
            if ch > 0 and nho > 0 and ch >= TL_CHONG_DINH * nho:
                return True
    return False


def _ap_mat_dinh(cac):
    """cac: list khoi vat do may gan. Hạ cả hai về sac khi dính cùng vật liệu."""
    cac = sorted(cac, key=lambda k: k[2])
    dinh = set()
    for i, a in enumerate(cac):
        va = _them(a).get('vl')
        for b in cac[i + 1:]:
            if b[2] > a[3] + EPS_DINH:
                break
            if _them(b).get('vl') == va and _mat_dinh(a, b):
                dinh.add(id(a))
                dinh.add(id(b))
    for k in cac:
        if id(k) in dinh:
            k[9]['bac'] = 'sac'
            k[9]['bac_ly_do'] = 'dinh'


def gan_bac(canh, bang=None, giu_tay=True):
    bang = bang or nap_bang()
    ghi_de = canh.get('bac_ghi_de')
    vat_may = []
    for k in canh['khoi']:
        th = k[9] if len(k) > 9 and isinstance(k[9], dict) else None
        if th is None:
            th = {}
            if len(k) > 9:
                k[9] = th
            else:
                k.append(th)
        tay = giu_tay and th.get('bac') and 'bac_may' not in th
        if tay:
            th['bac_ly_do'] = 'tay'
            continue
        bac, ly = _chon(k, bang, ghi_de, dung_tay=False)
        if bac is None:
            for f in ('bac', 'bac_may', 'bac_ly_do'):
                th.pop(f, None)
            continue
        th['bac'] = bac
        th['bac_may'] = bac
        th['bac_ly_do'] = ly
        if bac == 'vat' and ly != 'ghi_de' and th.get('hinh') not in ('vong', 'luoi'):   # ghi_de luôn thắng mặt dính (spec 5.4); vòng / lưới không có mặt phẳng để dính
            vat_may.append(k)
    _ap_mat_dinh(vat_may)
    return canh


# ---------------------------------------------------------------- đếm tam giác
def tam_giac_hop(seg):
    """Theo hopPc (kit_dx.js): 8 mảng cầu 1/8 (n^2 tam giác) + 12 dải (2n) + 6 mặt (2). seg 0 -> 12."""
    if seg < 1:
        return 12
    return 8 * seg * seg + 24 * seg + 12


def luoi_dap(w, d):
    f = lambda x: max(6, min(32, round(x / 0.5)))
    return f(w), f(d)


def so_mat_cau(w, y, z, xa=False):
    """Số mặt (ngang, dọc) của cầu: ngang 12..24 theo cỡ lớn nhất (nền xa: 12); dọc = 0,6 ngang nhân theo độ dẹt (≥ 5). Khớp segCau trong xem_canh.py."""
    M = max(w, y, z)
    ws = 12 if xa else max(12, min(24, round(8 + 8 * M)))
    return ws, max(5, round(ws * .6 * min(1, 3 * min(w, y, z) / M)))


def so_mat_tru(d, xa=False):
    """số mặt của trụ / thanh tròn đường kính d: 24..48; nền xa 10..16. Khớp soMatTru trong tools/hinh_chung/hinh.js."""
    nguyen = lambda x: math.floor(x + .5)   # làm tròn như Math.round
    return max(10, min(16, nguyen(d * 4))) if xa else max(24, min(48, nguyen(d * 8)))


def so_mat_vong(R, day, cung=360, xa=False):
    """(mặt quanh ống, đoạn dọc vòng). Khớp soMatVong trong tools/hinh_chung/hinh.js."""
    nguyen = lambda x: math.floor(x + .5)
    ong = 8 if xa else max(16, min(32, 4 * nguyen(4 + day * 4)))   # chia hết cho 4: đỉnh đúng ở mép trong / ngoài ống
    tron = 24 if xa else max(48, min(96, nguyen(48 + (R + day / 2) * 24)))
    return ong, max(4, math.ceil(tron * min(360, cung) / 360 - 1e-9))


def dem_tam_giac(canh, bang=None):
    bang = bang or nap_bang()
    ghi_de = canh.get('bac_ghi_de')
    tong = 0
    for k in canh['khoi']:
        th = _them(k)
        h = th.get('hinh', 'hop')
        bac = th.get('bac')
        if bac is None:
            bac = bac_cua(k, bang, ghi_de)
        if h == 'cau':
            ws, hs = so_mat_cau(*_kich_thuoc(k), xa=k[1] == 'xa')
            n = ws * (2 * hs - 2)
        elif h == 'vong':
            cung = th.get('cung', 360)
            ong, doan = so_mat_vong(th['R'], th['day'], cung, xa=k[1] == 'xa')
            n = 2 * ong * doan + (2 * ong if cung < 360 else 0)
        elif h == 'luoi':
            cap = th.get('cap', 2)
            n = sum(len(f) - 2 for f in th['mat']) if cap == 0 else 2 * sum(len(f) for f in th['mat']) * 4 ** (cap - 1)
        elif h == 'tru' and bac != 'dap':
            w, y = max(abs(k[3] - k[2]), .02), max(abs(k[5] - k[4]), .02)
            r = ban_kinh(k, bac, bang)[0] if bac else 0
            vat = min(r, .45 * min(w / 2, y)) >= 1e-4   # truVat (hinh_mem.js): có vát thì 3 dải thân thay vì 1
            n = (8 if vat else 4) * so_mat_tru(w, xa=k[1] == 'xa')
        elif h == 'tien':   # khớp xem_canh.py: LatheGeometry
            R = max(abs(k[3] - k[2]), abs(k[7] - k[6])) / 2
            n = 2 * max(16, min(48, round(12 + R * 40))) * (len(th.get('bien') or [0, 0]) - 1)
        elif h == 'thanh' and th.get('tron'):
            n = 4 * so_mat_tru(th.get('day', .2), xa=k[1] == 'xa')
        elif bac == 'dap':
            nu, nv = luoi_dap(*_kich_thuoc(k)[0::2])
            n = 2 * nu * nv + 22 * (nu + nv)   # khớp hinh_mem.js dap (6 vòng hồ sơ + quạt đáy)
        else:   # hop, hop_xoay, thanh
            seg = ban_kinh(k, bac, bang)[1] if bac else 0
            n = tam_giac_hop(seg)
        tong += n
    return tong


# ---------------------------------------------------------------- CLI
def _main(argv):
    import argparse
    ap = argparse.ArgumentParser(description='Gán bậc làm mềm cho canh.json')
    ap.add_argument('canh')
    ap.add_argument('--khoa', help='khoá cảnh trong file (mặc định: khoá đầu)')
    ap.add_argument('--ghi', action='store_true', help='ghi lại file')
    ap.add_argument('--dem', action='store_true', help='in tổng tam giác ước lượng')
    a = ap.parse_args(argv)
    duong = Path(a.canh)
    data = json.loads(duong.read_text(encoding='utf8'))
    canh = data[a.khoa] if a.khoa else (data if 'khoi' in data else next(iter(data.values())))
    bang = nap_bang()
    gan_bac(canh, bang)
    dem = {}
    for k in canh['khoi']:
        b = _them(k).get('bac', '(bo qua)')
        dem[b] = dem.get(b, 0) + 1
    for b, n in sorted(dem.items()):
        print('%-10s %6d' % (b, n))
    print('tong tam giac uoc luong: %d' % dem_tam_giac(canh, bang))
    if a.ghi:
        duong.write_text(json.dumps(data, ensure_ascii=False), encoding='utf8')
        print('da ghi', duong)


if __name__ == '__main__':
    _main(sys.argv[1:])
