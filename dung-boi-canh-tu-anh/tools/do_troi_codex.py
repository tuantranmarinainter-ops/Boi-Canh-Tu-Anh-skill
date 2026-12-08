# -*- coding: utf-8 -*-
"""Đo độ trôi điểm mốc giữa ảnh Studio (đáp án) và ảnh Codex tô lại, rồi hiệu chỉnh.

  python -I tools/do_troi_codex.py <dap_an.json> <anh_codex.png> [--doc doc_moc.json]

dap_an.json: như giai_goc_may.py, mỗi điểm có "dung":[x%,y%] (chiếu chuẩn) và "P" 3D.
Dò cầu màu thuần trong ảnh Codex (màu theo thứ tự M1..M8 bên dưới), in:
  - lệch từng mốc (%), trung bình/max
  - hiệu chỉnh affine (co giãn + dời, 4 tham số) từ ảnh Codex về Studio; sai dư sau hiệu chỉnh
    tính kiểu bỏ-một (leave-one-out) để không tự lừa
  - giải lại góc máy từ mốc Codex: trước / sau hiệu chỉnh (FOV, roll đã biết)
"""
import argparse, json, math, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, os.path.dirname(__file__))
import giai_goc_may as G

MAU = [(255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0), (255, 0, 255), (0, 255, 255), (255, 128, 0), (255, 255, 255)]


def do_cau(path, goi_y, nguong=110):
    im = np.array(Image.open(path).convert("RGB")).astype(int)
    H, W, _ = im.shape
    out = []
    for i, c in enumerate(MAU[:len(goi_y)]):   # dò đúng số mốc trong đáp án (7 cầu không trắng, hoặc 8 như bài 23/11)
        d = np.abs(im - np.array(c)).sum(2)
        m = d < nguong
        lab, n = ndimage.label(m)
        if n == 0:
            out.append(None); continue
        cs = ndimage.center_of_mass(m, lab, range(1, n + 1)); sz = ndimage.sum(m, lab, range(1, n + 1))
        gx, gy = goi_y[i][0] / 100 * W, goi_y[i][1] / 100 * H
        # chọn đốm lớn vừa phải và gần gợi ý (cầu có thể trôi, nên trọng số khoảng cách nhẹ)
        best = max(range(n), key=lambda k: sz[k] / (1 + (math.hypot(cs[k][1] - gx, cs[k][0] - gy) / (0.08 * W)) ** 2))
        cy, cx = cs[best]
        out.append((cx / W * 100, cy / H * 100, int(sz[best])))
    return out, (W, H)


def affine(src, dst):
    # dst = s*src + t, s và t riêng cho x, y
    A = []; b = []
    for (x, y), (u, v) in zip(src, dst):
        A.append([x, 0, 1, 0]); b.append(u)
        A.append([0, y, 0, 1]); b.append(v)
    k, *_ = np.linalg.lstsq(np.array(A), np.array(b), rcond=None)
    return k


def ap(k, p):
    return np.array([k[0] * p[0] + k[2], k[1] * p[1] + k[3]])


def giai_tu(D, xy):
    P = np.array([d["P"] for d in D["diem"]], float)
    that = D["that"]; W, H = D["W"], D["H"]
    yaw, pitch = G.yp_tu(that["p"], that["t"])
    par0 = np.array([*that["p"], yaw, pitch, 0.0, that["fov"]])
    khoi = par0 + np.array([2.0, 1.0, -2.0, math.radians(15), math.radians(-5), 0, 10])
    par, rms = G.giai(P, np.array(xy, float), W, H, khoi, roll=0.0, fov=that["fov"])
    return G.cham(par, that, W, H)[:2], rms


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    a = argparse.ArgumentParser(); a.add_argument("dap"); a.add_argument("anh"); a.add_argument("--doc")
    g = a.parse_args()
    D = json.load(open(g.dap, encoding="utf-8"))
    dung = np.array([d["dung"] for d in D["diem"]], float)
    thay, (W, H) = do_cau(g.anh, dung)
    print("ảnh Codex %dx%d (tỉ lệ %.4f, chuẩn 9:16 = 0.5625)" % (W, H, W / H))
    ok = [i for i, t in enumerate(thay) if t]
    lech = []
    for i, d in enumerate(D["diem"]):
        t = thay[i]
        if not t: print("%-14s KHÔNG THẤY" % d["ten"]); continue
        e = math.hypot(t[0] - dung[i][0], t[1] - dung[i][1]); lech.append(e)
        print("%-14s chuẩn %5.1f %5.1f | Codex %5.1f %5.1f | lệch %4.2f%% (dx %+.2f dy %+.2f) n%d"
              % (d["ten"], *dung[i], t[0], t[1], e, t[0] - dung[i][0], t[1] - dung[i][1], t[2]))
    print("=> lệch TB %.2f%%  max %.2f%%  (%d/%d mốc)" % (np.mean(lech), np.max(lech), len(ok), len(D["diem"])))
    if g.doc and os.path.exists(g.doc):
        R = json.load(open(g.doc, encoding="utf-8"))
        e2 = [math.hypot(R[k][0] - thay[int(k[1:]) - 1][0], R[k][1] - thay[int(k[1:]) - 1][1]) for k in R if thay[int(k[1:]) - 1]]
        e3 = [math.hypot(R[k][0] - dung[int(k[1:]) - 1][0], R[k][1] - dung[int(k[1:]) - 1][1]) for k in R]
        print("Codex TỰ ĐỌC ảnh mình: lệch so với dò pixel TB %.2f%% max %.2f%% | so với chuẩn TB %.2f%%" % (np.mean(e2), np.max(e2), np.mean(e3)))
    src = [thay[i][:2] for i in ok]; dst = [dung[i] for i in ok]
    k = affine(src, dst)
    print("hiệu chỉnh affine: x' = %.4f*x %+.2f ; y' = %.4f*y %+.2f" % (k[0], k[2], k[1], k[3]))
    loo = []
    for j in range(len(ok)):
        kk = affine([s for i, s in enumerate(src) if i != j], [s for i, s in enumerate(dst) if i != j])
        loo.append(np.linalg.norm(ap(kk, src[j]) - dst[j]))
    print("sai dư sau hiệu chỉnh (bỏ-một): TB %.2f%%  max %.2f%%" % (np.mean(loo), np.max(loo)))
    Dk = dict(D); Dk["diem"] = [D["diem"][i] for i in ok]
    (vt, goc), rms = giai_tu(Dk, src)
    print("giải máy từ mốc Codex THÔ   : vị trí sai %.2f stud, hướng sai %.2f độ (sai dư %.2f%%)" % (vt, goc, rms))
    (vt, goc), rms = giai_tu(Dk, [ap(k, s) for s in src])
    print("giải máy sau hiệu chỉnh*    : vị trí sai %.2f stud, hướng sai %.2f độ (sai dư %.2f%%)" % (vt, goc, rms))
    print("  *affine fit trên chính các mốc này — chỉ là cận dưới; số thật là dòng bỏ-một ở trên")


if __name__ == "__main__":
    main()
