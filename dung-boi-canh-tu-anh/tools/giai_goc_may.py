# -*- coding: utf-8 -*-
"""Giải góc máy (vị trí, hướng, FOV) từ điểm mốc trên ảnh + toạ độ 3D đã biết (kiểu Roblox).

  python -I tools/giai_goc_may.py <de.json> [--fov-biet] [--roll-biet] [--nhieu 1.0 --lan 200]

de.json: {"W":2032,"H":1120,"roll":90,"that":{"p":[x,y,z],"t":[x,y,z],"fov":45},
          "diem":[{"ten":"mat DV06","P":[x,y,z],"xy":[x%,y%]} ...]}
  - "xy" là số đọc trên ảnh (0..100, từ trái-trên). Thiếu "xy" thì dùng chiếu đúng (bài test số đúng).
  - "that" chỉ dùng để chấm sai số, KHÔNG dùng để giải (trừ điểm khởi đầu thô, xem --khoi).
Mô hình: cam = lookAt(p, p+dir(yaw,pitch)) * Roll(roll); FOV dọc theo cạnh H; Roblox nhìn theo -Z.
"""
import argparse, json, math
import numpy as np
from scipy.optimize import least_squares


def rot_cam(yaw, pitch, roll):
    # look dir từ yaw (quanh Y) và pitch; trả các trục right, up, look của máy (đã tính roll)
    look = np.array([math.cos(pitch) * math.sin(yaw), math.sin(pitch), math.cos(pitch) * math.cos(yaw)])
    wup = np.array([0.0, 1.0, 0.0])
    right = np.cross(look, wup); right /= np.linalg.norm(right)
    up = np.cross(right, look)
    c, s = math.cos(roll), math.sin(roll)
    # CFrame.Angles(0,0,roll) quay quanh trục Z cục bộ (Z = -look)
    r2 = c * right + s * up
    u2 = -s * right + c * up
    return r2, u2, look


def chieu(par, P, W, H):
    px, py, pz, yaw, pitch, roll, fov = par
    r, u, l = rot_cam(yaw, pitch, roll)
    d = P - np.array([px, py, pz])
    sau = d @ l
    th = math.tan(math.radians(fov) / 2)
    nx = (d @ r) / (sau * th * (W / H))
    ny = (d @ u) / (sau * th)
    return np.stack([(nx + 1) * 50, (1 - ny) * 50], axis=-1), sau


def yp_tu(p, t):
    v = np.array(t, float) - np.array(p, float); v /= np.linalg.norm(v)
    return math.atan2(v[0], v[2]), math.asin(v[1])


def giai(P, xy, W, H, khoi, roll=None, fov=None):
    tu = [i for i in range(7) if not ((i == 5 and roll is not None) or (i == 6 and fov is not None))]
    x0 = np.array(khoi, float)
    if roll is not None: x0[5] = roll
    if fov is not None: x0[6] = fov

    def f(z):
        par = x0.copy(); par[tu] = z
        uv, sau = chieu(par, P, W, H)
        return np.concatenate([(uv - xy).ravel(), np.minimum(sau, 0) * 10])

    best = None
    # khởi đầu từ nhiều hướng yaw để tránh cực tiểu địa phương
    for dy in (0, math.pi / 2, math.pi, -math.pi / 2):
        z0 = x0[tu].copy(); z0[3] = x0[3] + dy
        rr = least_squares(f, z0, method="lm" if len(xy) * 2 >= len(tu) else "trf")
        if best is None or rr.cost < best.cost: best = rr
    par = x0.copy(); par[tu] = best.x
    return par, math.sqrt(2 * best.cost / max(1, len(xy) * 2))


def cham(par, that, W, H):
    p = np.array(that["p"]); yaw, pitch = yp_tu(that["p"], that["t"])
    _, _, l = rot_cam(par[3], par[4], par[5])
    _, _, l0 = rot_cam(yaw, pitch, 0)
    goc = math.degrees(math.acos(max(-1, min(1, l @ l0))))
    return np.linalg.norm(par[:3] - p), goc, abs(par[6] - that["fov"])


def main():
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    a = argparse.ArgumentParser()
    a.add_argument("de"); a.add_argument("--fov-biet", action="store_true"); a.add_argument("--roll-biet", action="store_true")
    a.add_argument("--nhieu", type=float, default=0.0, help="độ lệch chuẩn nhiễu thêm vào xy (đơn vị %%)")
    a.add_argument("--lan", type=int, default=1)
    a.add_argument("--khoi", default="tho", help="tho = khởi đầu cách máy thật ~3 stud, 15 độ, fov +10")
    g = a.parse_args()
    D = json.load(open(g.de, encoding="utf-8"))
    W, H, that = D["W"], D["H"], D["that"]
    P = np.array([d["P"] for d in D["diem"]], float)
    yaw, pitch = yp_tu(that["p"], that["t"])
    par0 = np.array([*that["p"], yaw, pitch, math.radians(D.get("roll", 0)), that["fov"]])
    uv0, _ = chieu(par0, P, W, H)
    xy = np.array([d["xy"] if "xy" in d else uv0[i] for i, d in enumerate(D["diem"])], float)
    if "xy" in D["diem"][0]:
        lech = np.linalg.norm(xy - uv0, axis=1)
        print("đọc vs chiếu đúng (%%): " + ", ".join("%s %.1f" % (d["ten"], e) for d, e in zip(D["diem"], lech)))
    khoi = par0 + np.array([2.0, 1.0, -2.0, math.radians(15), math.radians(-5), 0, 10])
    roll = par0[5] if g.roll_biet else None
    fov = that["fov"] if g.fov_biet else None
    rng = np.random.default_rng(1)
    kq = []
    for _ in range(g.lan):
        z = xy + (rng.normal(0, g.nhieu, xy.shape) if g.nhieu else 0)
        par, rms = giai(P, z, W, H, khoi, roll, fov)
        kq.append((*cham(par, that, W, H), rms))
    k = np.array(kq)
    ten = ["vị trí (stud)", "góc nhìn (độ)", "FOV (độ)", "sai dư (%)"]
    for i, t in enumerate(ten):
        print("%-14s trung vị %.3f | 90%% %.3f | max %.3f" % (t, np.median(k[:, i]), np.percentile(k[:, i], 90), k[:, i].max()))


if __name__ == "__main__":
    main()
