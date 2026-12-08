"""Đồ tròn ít lưới cho tài sản game (08/12/2026, quán nướng). Dựng bằng hinh 'luoi' cap 0/1, pháp tuyến mượt nên vẫn đọc tròn.
  cau_thap(C, ten, cx, cy, cz, dx, dy=None, dz=None, hex_, vl, loai, **kw)   cầu/elipxoit: lập phương chia 1 nấc = 48 tam giác (Cau: 144–550)
  tien_thap(C, ten, cx, cz, bien, n=8, ...)                                  vật tiện: xoay biên [[r, y], ...] n cạnh = 2·n·(điểm−1) (Tien: ≥ 250)
  tru_thap(C, ten, cx, cz, y0, y1, d, n=8, ...)                              trụ đứng (chai, ống): = tien_thap 4 điểm, n=8 → 48 (Cy: 96–192)
kw: trong=, sang=, bac=. Ra Roblox: luoi → khối theo hộp bao (như Luoi)."""
import math
from dung_canh import _hop_luoi

_V = [[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
_F = [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]   # lập phương, mặt hướng ra ngoài
_K = _hop_luoi(dict(dinh=_V, mat=_F, cap=1))[1]          # nửa cỡ sau 1 nấc chia (khung ±1)


def _dat(C, ten, V, F, cap, hex_, vl, loai, **kw):
    bb = _hop_luoi(dict(dinh=V, mat=F, cap=cap))
    return C._them(ten, (bb[0] - C.ox, bb[1] - C.ox) + tuple(bb[2:]), hex_, vl, loai, hinh='luoi', dinh=V, mat=F, cap=cap, **kw)


def cau_thap(C, ten, cx, cy, cz, dx, dy=None, dz=None, hex_=None, vl=None, loai=None, cap=2, **kw):
    """cap 0 = 12 tam giác (hiện ra như hộp, đừng dùng) · 1 = 48 · 2 = 192 (mặc định, chốt 08/12: cầu dùng bậc Mịn)."""
    K = _K if cap == 1 else _hop_luoi(dict(dinh=_V, mat=_F, cap=cap))[1]
    dy, dz = dy or dx, dz or dx; s = [dx / 2 / K, dy / 2 / K, dz / 2 / K]
    V = [[round(cx + C.ox * 0 + p[0] * s[0], 4), round(cy + p[1] * s[1], 4), round(cz + p[2] * s[2], 4)] for p in _V]
    return _dat(C, ten, V, _F, cap, hex_, vl, loai, **kw)


def tien_thap(C, ten, cx, cz, bien, n=8, hex_=None, vl=None, loai=None, **kw):
    """bien từ dưới lên, y tuyệt đối; r = 0 ở đầu/cuối thì gom về 1 đỉnh (kín)."""
    V, vong = [], []
    for r, y in bien:
        if r <= 1e-6: vong.append([len(V)]); V.append([cx, y, cz]); continue
        vong.append(list(range(len(V), len(V) + n)))
        V += [[round(cx + r * math.cos(2 * math.pi * k / n), 4), y, round(cz + r * math.sin(2 * math.pi * k / n), 4)] for k in range(n)]
    F = []
    for a, b in zip(vong, vong[1:]):
        for k in range(n):
            k1 = (k + 1) % n
            # k tăng = quay từ +x sang +z (nhìn từ trên là chiều kim đồng hồ) → thứ tự a[k], b[k], b[k1], a[k1] cho pháp tuyến ra ngoài
            if len(a) == 1: F.append([a[0], b[k], b[k1]])
            elif len(b) == 1: F.append([a[k], b[0], a[k1]])
            else: F.append([a[k], b[k], b[k1], a[k1]])
    if len(vong[0]) > 1: F.append(vong[0][:])                 # đáy hở thì bịt bằng mặt n cạnh
    if len(vong[-1]) > 1: F.append(vong[-1][::-1])
    return _dat(C, ten, V, F, 0, hex_, vl, loai, **kw)


def tru_thap(C, ten, cx, cz, y0, y1, d, n=8, hex_=None, vl=None, loai=None, **kw):
    r = d / 2
    return tien_thap(C, ten, cx, cz, [[0, y0], [r, y0], [r, y1], [0, y1]], n, hex_, vl, loai, **kw)


# cùng chữ ký với Canh.Cau / Canh.Tien / Canh.Cy để đổi nhanh: C.Cau(...) -> LT.Cau(C, ...)
def Cau(C, ten, cx, cy, cz, diam, hex_=None, vl=None, loai=None, **kw): return cau_thap(C, ten, cx, cy, cz, diam, None, None, hex_, vl, loai, **kw)
def Tien(C, ten, cx, cz, bien, hex_=None, vl=None, loai=None, n=8, **kw): return tien_thap(C, ten, cx, cz, bien, n, hex_, vl, loai, **kw)
def Cy(C, ten, cx, cz, y0, y1, diam, hex_=None, vl=None, loai=None, n=8, **kw): return tru_thap(C, ten, cx, cz, y0, y1, diam, n, hex_, vl, loai, **kw)


def thanh_thap(C, ten, ax, ay, az, bx, by, bz, day, hex_=None, vl=None, loai=None, n=6, **kw):
    """thanh tròn a→b bất kỳ hướng: lăng trụ n cạnh kín, pháp tuyến mượt (n=6 → 20 tam giác; Bar tron: 96)."""
    d = [bx - ax, by - ay, bz - az]; L = math.sqrt(sum(v * v for v in d)) or 1e-6; d = [v / L for v in d]
    t = [0, 1, 0] if abs(d[1]) < .9 else [1, 0, 0]
    u = [d[1] * t[2] - d[2] * t[1], d[2] * t[0] - d[0] * t[2], d[0] * t[1] - d[1] * t[0]]; lu = math.sqrt(sum(v * v for v in u)); u = [v / lu for v in u]
    w = [d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]]; r = day / 2
    V = []
    for p in ((ax, ay, az), (bx, by, bz)):
        for k in range(n):
            c, s = math.cos(2 * math.pi * k / n) * r, math.sin(2 * math.pi * k / n) * r
            V.append([round(p[j] + c * u[j] + s * w[j], 4) for j in range(3)])
    F = [[k, (k + 1) % n, n + (k + 1) % n, n + k] for k in range(n)] + [list(range(n))[::-1], list(range(n, 2 * n))]
    return _dat(C, ten, V, F, 0, hex_, vl, loai, **kw)


def Bar(C, ten, ax, ay, az, bx, by, bz, day, hex_=None, vl=None, loai=None, n=6, tron=None, **kw):
    """= Canh.Bar(tron=True) bản ít lưới."""
    return thanh_thap(C, ten, ax, ay, az, bx, by, bz, day, hex_, vl, loai, n, **kw)
