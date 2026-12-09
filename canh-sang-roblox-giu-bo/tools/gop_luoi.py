"""Gộp lưới các khối cùng khoá (cùng texture, hoặc cùng màu + vật liệu) thành ít MeshPart hơn để giảm số lần tải asset.

gop(ds, tran_tg, tran_dinh): ds = [{khoa, W:[(x,y,z)] (thế giới), N:[(nx,ny,nz)], U:[(u,v)], I:[...]}, ...]
  -> [{khoa, tam:(x,y,z), P,Nf,Uf (phẳng, P tính từ tam), I, nv, nt, hash}]
Giới hạn EditableMesh: 60 000 đỉnh, 20 000 tam giác -> mặc định chừa biên.
tach_hop_xoay(M, P): ma trận thế giới three.js (cột chính) + đỉnh cục bộ hộp -> (cf, r9 hàng chính, size) cho Part xoay.
"""
import hashlib, struct


def khoa_gop(tname, mau, vl, alpha, hai_mat, nhuom=False):
    """Khoá gộp lưới. Có ảnh + nhuom: ảnh gốc + màu khối (màu nhuộm bằng SurfaceAppearance.Color); có ảnh, không nhuom: tên ảnh
    (màu đã nhân vào ảnh); không ảnh: màu + vật liệu. Luôn tách theo alpha / hai mặt."""
    if tname: goc = (tname + '_' + mau) if nhuom else tname
    else: goc = 'm_' + mau + '_' + vl
    return goc + ('_a' if alpha else '') + ('_2' if hai_mat else '')


def _dong(khoa, ds):
    W = [w for b in ds for w in b['W']]
    lo = [min(w[k] for w in W) for k in range(3)]; hi = [max(w[k] for w in W) for k in range(3)]
    tam = tuple((lo[k] + hi[k]) / 2 for k in range(3))
    P, Nf, Uf, I = [], [], [], []
    for b in ds:
        goc = len(P) // 3
        for w in b['W']: P += [w[0] - tam[0], w[1] - tam[1], w[2] - tam[2]]
        for n in b['N']: Nf += list(n)
        for u in b['U']: Uf += list(u)
        I += [goc + i for i in b['I']]
    hs = hashlib.sha1()
    for arr, f in ((P, 'f'), (Nf, 'f'), (Uf, 'f'), (I, 'I')): hs.update(struct.pack('<%d%s' % (len(arr), f), *arr))
    return dict(khoa=khoa, tam=tam, P=P, N=Nf, U=Uf, I=I, nv=len(P) // 3, nt=len(I) // 3, hash=hs.hexdigest()[:16],
                size=[hi[k] - lo[k] for k in range(3)])


def gop(ds, tran_tg=18000, tran_dinh=50000):
    nhom = {}
    for b in ds: nhom.setdefault(b['khoa'], []).append(b)
    ra = []
    for khoa, bs in nhom.items():
        cum, tg, dinh = [], 0, 0
        for b in bs:
            t, d = len(b['I']) // 3, len(b['W'])
            if cum and (tg + t > tran_tg or dinh + d > tran_dinh):
                ra.append(_dong(khoa, cum)); cum, tg, dinh = [], 0, 0
            cum.append(b); tg += t; dinh += d
        if cum: ra.append(_dong(khoa, cum))
    return ra


def tach_hop_xoay(M, P):
    cot = [M[0:3], M[4:7], M[8:11]]
    co = [max(sum(v * v for v in c) ** .5, 1e-9) for c in cot]
    lo = [min(P[k::3]) for k in range(3)]; hi = [max(P[k::3]) for k in range(3)]
    size = [(hi[k] - lo[k]) * co[k] for k in range(3)]
    cl = [(lo[k] + hi[k]) / 2 for k in range(3)]
    cf = [M[r] * cl[0] + M[4 + r] * cl[1] + M[8 + r] * cl[2] + M[12 + r] for r in range(3)]
    R = [[cot[c][r] / co[c] for c in range(3)] for r in range(3)]
    r9 = [R[r][c] for r in range(3) for c in range(3)]
    tron = lambda v: round(v, 6) + 0
    return [tron(v) for v in cf], [tron(v) for v in r9], [tron(v) for v in size]
