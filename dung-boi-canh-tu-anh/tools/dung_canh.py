"""Bộ dựng bối cảnh three.js kiểu "v3" (dịch từ E5 Lua của Roblox: S:/3JS Studio/tools/roblox/e5-ham-v3.lua).

Ra một mục bối cảnh đúng dạng tap/nguon/canh.json mà thu_vai / chup_3d / phat_thu đang đọc:
  {"ten", "goc":[ox,0], "hop":[x0,x1,z0,z1], "khoi":[[ten, loai, x0,x1, y0,y1, z0,z1, hex, them?], ...], "den":[...]}
- 9 phần tử đầu GIỮ NGUYÊN dạng cũ (hộp bao trục). Hình không phải hộp vẫn có hộp bao ở x0..z1, nên các tool
  che máy / vùng cấm cũ vẫn tính được.
- Phần tử thứ 10 `them` (tuỳ chọn, dict) cho bộ vẽ mới (xem_canh.py):
    hinh: "hop" (mặc định) | "tru" (trụ đứng nội tiếp hộp) | "cau" | "thanh" (a, b, day; tron=True: thanh tròn) | "hop_xoay" (tam, co, xoay=[rx,ry,rz] rad)
          | "tien" (vật tiện xoay quanh trục đứng: bien=[[r, y], ...] y tuyệt đối, tâm = giữa hộp: chân đèn, bình, cột tiện, chân bàn)
          | "vong" (xuyến: tam, R, day, truc, cung, tu) | "luoi" (khung thô dinh + mat, chia Catmull-Clark cap nấc: gối, đệm, vật mềm)
    vl: vật liệu (go, van_go, kim_loai, gi, da, kinh, co, dat, nhua, neon); sang: true (tự phát sáng); trong: 0..1
    tex: tên texture trong mục "tex" của bối cảnh (chỉ three.js; Roblox vẫn dùng vl ≙ Material)
- "tex": {ten: {"nguon": tên Poly Haven (CC0, bản 1k), "xam": true = đổi xám để màu hex quyết định, "lap": stud mỗi lần lặp}}
- "den": đèn điểm [{"p":[x,y,z], "mau":hex, "tam":stud, "do":độ sáng}] (Neon + PointLight của E5).
Dùng:  C = Canh("Tháp nước", ox=0); C.B("be", -7,7, 0,1.2, -7,7, "8d8f94", "da"); ...; C.xuat() -> dict
Xếp lặp / ráp nối: xep_vong, xep_hang, dat_len, dan_vao, canh_giua (nhận khối, tên khối hoặc danh sách khối).
Thứ tự hộp luôn là x0,x1 rồi y0,y1 rồi z0,z1 (y là chiều cao)."""
import copy, importlib.util, json, math, pathlib

_BAC = []


def _nap_bac():
    """module bac.py (bậc làm mềm): cùng thư mục với file này (bản cài), không thấy thì <repo>/tools/lam_mem/ (bản nguồn). None nếu thiếu."""
    if not _BAC:
        aqui = pathlib.Path(__file__).resolve().parent; mod = None
        for d in (aqui, aqui.parent / 'lam_mem'):
            if (d / 'bac.py').exists() and (d / 'bac_lam_mem.json').exists():
                sp = importlib.util.spec_from_file_location('bac_lam_mem', d / 'bac.py'); mod = importlib.util.module_from_spec(sp); sp.loader.exec_module(mod); break
        _BAC.append(mod)
    return _BAC[0]

LOAI = ('nen', 'cung', 'vat', 'xa')
# hệ của vòng theo trục: (u = hướng 0°, v = hướng 90°, n = trục); quay phải quanh n. Khớp vong() trong tools/hinh_chung/hinh.js.
HE_VONG = {'x': ((0, 1, 0), (0, 0, 1), (1, 0, 0)), 'y': ((1, 0, 0), (0, 0, -1), (0, 1, 0)), 'z': ((1, 0, 0), (0, 1, 0), (0, 0, 1))}
VL = ('go', 'van_go', 'kim_loai', 'gi', 'da', 'kinh', 'co', 'dat', 'nhua', 'neon', 'vai')   # vai: vải, len, khăn (bảng bậc tự gán mem; Roblox Fabric)


def _h(x):
    return (x or '2a3a44').lstrip('#').lower()


class Canh:
    def __init__(self, ten, ox=0.0, loai='cung'):
        self.ten, self.ox, self.loai = ten, float(ox), loai
        self.khoi, self.den, self.tex = [], [], {}

    # ---- khối cơ bản -------------------------------------------------------------------------------
    def _them(self, ten, bb, hex_, vl=None, loai=None, **them):
        x0, x1, y0, y1, z0, z1 = bb
        t = {k: v for k, v in them.items() if v is not None}
        if vl: t['vl'] = vl
        loai = loai or self.loai
        assert loai in LOAI, loai
        assert vl is None or vl in VL, vl
        m = [ten, loai, round(min(x0, x1) + self.ox, 3), round(max(x0, x1) + self.ox, 3), round(min(y0, y1), 3), round(max(y0, y1), 3),
             round(min(z0, z1), 3), round(max(z0, z1), 3), _h(hex_)]
        if t: m.append(t)
        self.khoi.append(m)
        return m

    def B(self, ten, x0, x1, y0, y1, z0, z1, hex_=None, vl=None, loai=None, trong=None, bac=None, ru=None, che=None, dong=None):
        """hộp. THỨ TỰ x, rồi y (cao), rồi z. bac: ghi tay bậc làm mềm (sac|vat|gon|mem|dap); tuyết bac='dap' kèm ru (stud rủ), che (['x0','x1','z0','z1']), dong (True = đống trên đất)."""
        return self._them(ten, (x0, x1, y0, y1, z0, z1), hex_, vl, loai, trong=trong, bac=bac, ru=ru, che=che, dong=dong)

    def Cy(self, ten, cx, cz, y0, y1, diam, hex_=None, vl=None, loai=None, bac=None):
        """trụ đứng tâm (cx, cz), cao y0..y1."""
        r = diam / 2
        return self._them(ten, (cx - r, cx + r, y0, y1, cz - r, cz + r), hex_, vl, loai, hinh='tru', bac=bac)

    def Cau(self, ten, cx, cy, cz, diam, hex_=None, vl=None, loai=None, sang=None, bac=None):
        r = diam / 2
        return self._them(ten, (cx - r, cx + r, cy - r, cy + r, cz - r, cz + r), hex_, vl, loai, hinh='cau', sang=sang, bac=bac)

    def Bar(self, ten, ax, ay, az, bx, by, bz, day, hex_=None, vl=None, loai=None, bac=None, tron=None):
        """thanh vuông dày `day` nối hai điểm (chân xiên, giằng chéo, song sắt). tron=True: thanh tròn đường kính `day` (ống, tay vịn, chân ghế ống)."""
        r = day / 2
        bb = (min(ax, bx) - r, max(ax, bx) + r, min(ay, by) - r, max(ay, by) + r, min(az, bz) - r, max(az, bz) + r)
        return self._them(ten, bb, hex_, vl, loai, hinh='thanh', a=[round(ax + self.ox, 3), round(ay, 3), round(az, 3)],
                          b=[round(bx + self.ox, 3), round(by, 3), round(bz, 3)], day=day, bac=bac, tron=True if tron else None)

    def Tien(self, ten, cx, cz, bien, hex_=None, vl=None, loai=None, sang=None, bac=None):
        """vật tiện (Lathe) quanh trục đứng tại (cx, cz). bien = [[r, y], ...] từ dưới lên, y tuyệt đối, r ≥ 0 (r = 0 ở hai đầu = kín).
        Dùng cho chân đèn, bình, lọ, cột tiện, chân bàn tròn, quả nắm cửa. Roblox: thay bằng trụ bán kính lớn nhất."""
        bien = [[round(max(0., float(r)), 3), round(float(y), 3)] for r, y in bien]
        assert len(bien) >= 2, 'Tien cần ít nhất 2 điểm biên'
        R = max(r for r, _ in bien) or .01; ys = [y for _, y in bien]
        return self._them(ten, (cx - R, cx + R, min(ys), max(ys), cz - R, cz + R), hex_, vl, loai, hinh='tien', bien=bien, sang=sang, bac=bac)

    def Vong(self, ten, cx, cy, cz, R, day, truc='y', cung=360, hex_=None, vl=None, loai=None, bac=None, tu=0, sang=None):
        """vòng / ống uốn tròn (Torus): R = bán kính tới tâm ống, day = đường kính ống, truc = trục của vòng ('y' = nằm ngang).
        cung < 360: một đoạn cung (hai đầu ống được bịt), bắt đầu ở góc `tu` độ rồi quay phải quanh trục.
        0° theo trục: 'y' = +X (90° = -Z) · 'x' = +Y (90° = +Z) · 'z' = +X (90° = +Y). Quai ly bên +X: truc='z', cung=180, tu=-90.
        Dùng cho lốp, vành, quai, móc, tay nắm tròn, đai, gioăng."""
        assert truc in HE_VONG, truc
        assert R > 0 and day > 0 and 0 < cung <= 360, 'Vong cần R > 0, day > 0, 0 < cung ≤ 360'
        tam = [round(cx + self.ox, 3), round(cy, 3), round(cz, 3)]
        t = dict(tam=tam, R=R, day=day, truc=truc, cung=cung, tu=tu or None)
        bb = _hop_vong(t)
        return self._them(ten, (bb[0] - self.ox, bb[1] - self.ox) + tuple(bb[2:]), hex_, vl, loai, hinh='vong', sang=sang, bac=bac, **t)

    def Luoi(self, ten, dinh, mat, cap=2, hex_=None, vl=None, loai=None, bac=None, sang=None):
        """lưới khung thô làm tròn bằng Catmull-Clark `cap` nấc (0..3). dinh = [[x,y,z], ...]; mat = [[chỉ số đỉnh, ...], ...] (tứ giác / đa giác).
        Lưới phải KÍN (mỗi cạnh đúng hai mặt, hai mặt đi ngược chiều nhau); quay vào trong thì tự đảo. Hộp bao = hộp của mặt SAU khi chia."""
        assert cap in (0, 1, 2, 3), 'cap 0..3'
        dinh = [[round(float(p[0]) + self.ox, 4), round(float(p[1]), 4), round(float(p[2]), 4)] for p in dinh]
        mat = _kiem_luoi(dinh, mat)
        bb = _hop_luoi(dict(dinh=dinh, mat=mat, cap=cap))
        return self._them(ten, (bb[0] - self.ox, bb[1] - self.ox) + tuple(bb[2:]), hex_, vl, loai, hinh='luoi', dinh=dinh, mat=mat, cap=cap, sang=sang, bac=bac)

    def Goi(self, ten, x0, x1, y0, y1, z0, z1, hex_=None, vl=None, loai=None, bac=None, cap=2, mep=.06, truc='y'):
        """gối / đệm tròn trịa nằm VỪA ĐÚNG hộp cho trước (sinh sẵn khung cho Luoi). truc = trục bề dày ('y' = nằm; 'z' / 'x' = dựng tựa lưng).
        mep = độ dày ở mép so với giữa: 0,06 = gối phồng giữa, mép và góc thu mỏng; 0,9 = đệm ghế bo tròn gần phẳng.
        Gối nằm (truc='y'): đáy bẹt hơn mặt trên (đường may thấp hơn nửa chiều cao); gối dựng thì hai mặt phồng đều."""
        dinh, mat = _khung_goi(max(.05, min(1., float(mep))), nam=truc == 'y')
        i = 'xyz'.index(truc)
        if i != 1:   # đổi trục dày: hoán vị hai trục làm lật chiều mặt -> đảo lại
            for p in dinh: p[1], p[i] = p[i], p[1]
            mat = [f[::-1] for f in mat]
        b = _hop_luoi(dict(dinh=dinh, mat=mat, cap=cap))       # Catmull-Clark bất biến affine: kéo khung để mặt đã chia khớp hộp
        D = ((min(x0, x1), max(x0, x1)), (min(y0, y1), max(y0, y1)), (min(z0, z1), max(z0, z1)))
        dinh = [[D[j][0] + (p[j] - b[2 * j]) * (D[j][1] - D[j][0]) / (b[2 * j + 1] - b[2 * j]) for j in range(3)] for p in dinh]
        return self.Luoi(ten, dinh, mat, cap, hex_, vl, loai, bac=bac)

    def HopXoay(self, ten, tam, co, xoay, hex_=None, vl=None, loai=None, bac=None, ru=None, che=None, dong=None):
        """hộp xoay: tâm (x,y,z), cỡ (w,h,d), xoay [rx,ry,rz] radian (thứ tự XYZ như three.js)."""
        w, h, d = co
        R = max(w, h, d) / 2 * math.sqrt(3) if any(xoay) else None
        if R is None: return self.B(ten, tam[0] - w / 2, tam[0] + w / 2, tam[1] - h / 2, tam[1] + h / 2, tam[2] - d / 2, tam[2] + d / 2, hex_, vl, loai, bac=bac, ru=ru, che=che, dong=dong)
        e = self._bao_xoay(tam, co, xoay)
        return self._them(ten, e, hex_, vl, loai, hinh='hop_xoay', tam=[round(tam[0] + self.ox, 3), round(tam[1], 3), round(tam[2], 3)],
                          co=[w, h, d], xoay=[round(a, 5) for a in xoay], bac=bac, ru=ru, che=che, dong=dong)

    @staticmethod
    def _bao_xoay(tam, co, xoay):
        rx, ry, rz = xoay
        cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
        # ma trận R = Rx·Ry·Rz (Euler 'XYZ' của three.js)
        M = [[cy * cz, -cy * sz, sy],
             [sx * sy * cz + cx * sz, -sx * sy * sz + cx * cz, -sx * cy],
             [-cx * sy * cz + sx * sz, cx * sy * sz + sx * cz, cx * cy]]
        h = [c / 2 for c in co]
        e = [sum(abs(M[i][j]) * h[j] for j in range(3)) for i in range(3)]
        return (tam[0] - e[0], tam[0] + e[0], tam[1] - e[1], tam[1] + e[1], tam[2] - e[2], tam[2] + e[2])

    def Neon(self, ten, x0, x1, y0, y1, z0, z1, hex_, tam=16, do=2, loai=None):
        """khối tự sáng + đèn điểm ở tâm (đặt khối sáng TRƯỚC khối tối, không để bị che)."""
        m = self._them(ten, (x0, x1, y0, y1, z0, z1), hex_, 'neon', loai, sang=True)
        self.den.append(dict(p=[round((x0 + x1) / 2 + self.ox, 3), round((y0 + y1) / 2, 3), round((z0 + z1) / 2, 3)], mau=_h(hex_), tam=tam, do=do))
        return m

    # ---- xếp lặp, ráp nối -------------------------------------------------------------------------------
    # `a`, `b`: một khối (giá trị trả về của B, Cy, Vong…), một tên khối (lấy cả nhóm tên == a hoặc bắt đầu 'a-'), hoặc danh sách các thứ đó.
    # Lệnh chỉ dời khối; đèn của Neon không dời theo. Khối bị dời tại chỗ.
    def _tim(self, a):
        if isinstance(a, str):
            ds = [k for k in self.khoi if k[0] == a or k[0].startswith(a + '-')]
        elif a and isinstance(a[0], str) and len(a) > 8 and isinstance(a[2], (int, float)):
            ds = [a]
        else:
            ds = [k for x in a for k in self._tim(x)]
        assert ds, f'không thấy khối {a!r}'
        return ds

    def _bao(self, a):
        """hộp bao thật của nhóm (thanh: tính theo hai đầu, không lấy hộp nới ±day/2 ở đầu thanh)."""
        H = [_bao_that(k) for k in self._tim(a)]
        return [f(h[i] for h in H) for i, f in enumerate((min, max) * 3)]

    def _tra(self, a):
        ds = self._tim(a)
        return ds[0] if len(ds) == 1 and not isinstance(a, str) else ds

    def tinh_tien(self, a, dx=0, dy=0, dz=0):
        """dời khối / nhóm a theo (dx, dy, dz)."""
        for k in self._tim(a): _tinh_tien(k, (dx, dy, dz))
        return self._tra(a)

    def xep_hang(self, a, n, buoc):
        """nhân a thành hàng n cái (kể cả cái gốc), mỗi cái cách cái trước buoc = (dx, dy, dz). Bản sao thêm đuôi -1, -2… -> list khối."""
        goc = self._tim(a); ra = list(goc)
        for i in range(1, n):
            for k in goc:
                m = copy.deepcopy(k); m[0] = f'{k[0]}-{i}'; _tinh_tien(m, [v * i for v in buoc]); self.khoi.append(m); ra.append(m)
        return ra

    def xep_vong(self, a, n, tam, truc='y', goc=360):
        """nhân a quanh tâm `tam` = (x, y, z), quay phải quanh trục `truc` (nan bánh xe, chân bàn, cánh quạt, cánh hoa).
        goc=360: n cái chia đều cả vòng; goc < 360: n cái từ 0° tới đúng goc°. Cái gốc đứng yên, bản sao thêm đuôi -1, -2… -> list khối.
        Hộp thành hop_xoay khi góc lẻ; trụ đổ nghiêng thành thanh tròn. Hình không xoay được (vòng lệch trục, vật tiện bị nghiêng,
        trụ / cầu dẹt quay góc lẻ) thì báo lỗi."""
        assert truc in HE_VONG, truc
        goc_ds = self._tim(a); ra = list(goc_ds); T = (tam[0] + self.ox, tam[1], tam[2])
        buoc = goc / n if abs(goc) >= 360 else goc / max(1, n - 1)
        for i in range(1, n):
            for k in goc_ds:
                m = _quay_khoi(k, T, truc, buoc * i); m[0] = f'{k[0]}-{i}'; self.khoi.append(m); ra.append(m)
        return ra

    def dat_len(self, a, b, khe=0):
        """đặt a lên b: đáy a = đỉnh b + khe (chỉ dời theo y)."""
        self.tinh_tien(a, 0, self._bao(b)[3] + khe - self._bao(a)[2], 0)
        return self._tra(a)

    def dan_vao(self, a, b, mat='+x', khe=0):
        """dán a vào mặt `mat` ('+x','-x','+y','-y','+z','-z') của b, cách `khe`; chỉ dời theo trục của mặt đó."""
        assert len(mat) == 2 and mat[0] in '+-' and mat[1] in 'xyz', mat
        i = 'xyz'.index(mat[1]); A, B = self._bao(a), self._bao(b)
        d = [0, 0, 0]; d[i] = B[2 * i + 1] + khe - A[2 * i] if mat[0] == '+' else B[2 * i] - khe - A[2 * i + 1]
        self.tinh_tien(a, *d)
        return self._tra(a)

    def canh_giua(self, a, b, truc='xz'):
        """dời a cho tâm trùng tâm b trên các trục trong `truc` (vd 'xz', 'x', 'y')."""
        A, B = self._bao(a), self._bao(b)
        d = [(B[2 * i] + B[2 * i + 1] - A[2 * i] - A[2 * i + 1]) / 2 if c in truc else 0 for i, c in enumerate('xyz')]
        self.tinh_tien(a, *d)
        return self._tra(a)

    # ---- chi tiết lặp (hàm v3) ------------------------------------------------------------------------
    def Van(self, cx, cz, y0, y1, r, n, hex_='3d2c1c', vl='go'):
        """n ván dọc mảnh quanh trụ bán kính r."""
        for i in range(n):
            a = i * 2 * math.pi / n; x, z = cx + r * math.cos(a), cz + r * math.sin(a)
            self.Bar(f'van{i}', x, y0, z, x, y1, z, 0.1, hex_, vl)

    def Dai(self, cx, cz, y, d, dinh=8, hex_='2d3036'):
        """đai sắt quanh trụ đường kính d ở độ cao y + đinh tán."""
        self.Cy('dai', cx, cz, y, y + 0.5, d, hex_, 'kim_loai')
        for k in range(dinh):
            a = k * 2 * math.pi / dinh; x, z = cx + d / 2 * math.cos(a), cz + d / 2 * math.sin(a)
            self.B('dinh', x - .2, x + .2, y + .1, y + .4, z - .2, z + .2, '14161a', 'kim_loai')

    def Thung(self, x, z, y0, h, d, hex_='8a6a44'):
        """thùng gỗ trụ có 2 vành sắt."""
        self.Cy('thung', x, z, y0, y0 + h, d, hex_, 'go', 'vat')
        for i, k in enumerate((.17, .73)):
            self.Cy(f'vanh{i + 1}', x, z, y0 + h * k, y0 + h * k + .25, d + .1, '2d3036', 'kim_loai', 'vat')

    def Rao(self, x0, x1, z, h, hex_='6b4a2b'):
        """hàng rào nan theo X."""
        x = x0
        while x <= x1 + 1e-9:
            self.B('nan', x - .2, x + .2, 0, h, z - .15, z + .15, hex_, 'go', 'vat'); x += 1.2
        self.B('thanh1', x0, x1, h * .3, h * .3 + .3, z - .2, z + .2, hex_, 'go', 'vat')
        self.B('thanh2', x0, x1, h * .7, h * .7 + .3, z - .2, z + .2, hex_, 'go', 'vat')

    def Thong3(self, x, z, k=1.0, loai='xa'):
        """thông 3 tầng, k = hệ số to (mặc định coi là nền xa)."""
        self.Cy('thanC', x, z, 0, 3 * k, 1.2 * k, '3a2a1a', 'go', loai)
        self.Cy('thongA', x, z, 3 * k, 8 * k, 7 * k, '1f4a30', 'co', loai)
        self.Cy('thongB', x, z, 8 * k, 12 * k, 5 * k, '1f4a30', 'co', loai)
        self.Cy('thongC', x, z, 12 * k, 15.5 * k, 3 * k, '235336', 'co', loai)

    def Xich(self, x0, x1, z, y):
        """chuỗi xích dọc X, mắt xen to/nhỏ, hai màu."""
        i, x = 0, x0
        while x <= x1 + 1e-9:
            sz = .4 if i % 2 == 0 else .25
            self.B('xich', x - .25, x + .25, y, y + .18, z - sz / 2, z + sz / 2, '2d3036' if i % 2 == 0 else '4a4d52', 'kim_loai', 'vat')
            x += .6; i += 1

    def NapMo(self, hx, hy, hz, w, l, deg, hex_='4a3524'):
        """nắp hầm mở quanh bản lề (hx,hy,hz) theo trục X; rộng w (x), dài l (z); deg=100 gần dựng đứng."""
        a = math.radians(-deg)

        def diem(oy, oz):   # điểm cục bộ (0, oy, oz) quay quanh X góc a, rồi dời tới bản lề
            return (hx, hy + oy * math.cos(a) - oz * math.sin(a), hz + oy * math.sin(a) + oz * math.cos(a))
        self.HopXoay('nap', diem(.2, l / 2), (w, .4, l), (a, 0, 0), hex_, 'van_go', 'vat')
        for i, z in enumerate((l * .2, l * .8)):
            self.HopXoay(f'dai-nap{i + 1}', diem(.46, z), (w + .1, .12, .5), (a, 0, 0), '2d3036', 'kim_loai', 'vat')
        self.B('ban-le', hx - w / 2, hx + w / 2, hy - .175, hy + .175, hz - .175, hz + .175, '2d3036', 'kim_loai', 'vat')

    # ---- xuất ----------------------------------------------------------------------------------------
    # ---- texture (chỉ three.js) ----------------------------------------------------------------------
    def Tex(self, ten, nguon, xam=False, lap=4.0, mau=None, so=None):
        """khai báo texture Poly Haven `nguon` (CC0) với tên ngắn `ten`. xam=True: đổi xám, màu hex của khối nhuộm lên.
        nguon='tt:<mẫu>': texture thủ tục vẽ canvas trong trang (xem_canh.py, TT): 'tt:tho_cam' (mau=[nền, sọc, điểm, viền]),
        'tt:tua' (tua trong suốt, mau=[sợi, nút], so=số sợi). Khối mang texture màu thật nên để hex 'ffffff'. lap = cỡ 1 ô (stud)."""
        self.tex[ten] = dict(nguon=nguon, xam=bool(xam), lap=float(lap))
        if mau: self.tex[ten]['mau'] = list(mau)
        if so: self.tex[ten]['so'] = int(so)
        return ten

    def gan_tex(self, ten_tex, *tien_to):
        """gắn texture cho mọi khối có tên = tiền tố hoặc bắt đầu bằng 'tiền tố-'. -> số khối đã gắn."""
        assert ten_tex in self.tex, ten_tex; n = 0
        for k in self.khoi:
            if any(k[0] == t or k[0].startswith(t + '-') for t in tien_to):
                if len(k) < 10: k.append({})
                k[9]['tex'] = ten_tex; n += 1
        return n

    def xuat(self, hop_cu=False, ma=None, bac_ghi_de=None, he_so=None):
        """-> dict một bối cảnh cho canh.json. hop_cu=True: tách thanh và vòng thành chuỗi hộp nhỏ để bộ vẽ cũ (chỉ biết hộp) không vẽ thành khối to."""
        khoi = [m for k in self.khoi for m in (_tach_thanh(k) if hop_cu else [k])]
        xs = [v for k in khoi for v in k[2:4]]; zs = [v for k in khoi for v in k[6:8]]
        ra = dict(ten=self.ten, goc=[self.ox, 0], hop=[min(xs), max(xs), min(zs), max(zs)] if khoi else [0, 0, 0, 0], khoi=khoi, den=self.den)
        if ma: ra['ma'] = ma
        if self.tex: ra['tex'] = self.tex
        if bac_ghi_de: ra['bac_ghi_de'] = dict(bac_ghi_de)   # {tên | 'tiền_tố*': bậc}, đặt TRƯỚC gan_bac; dựng lại không mất
        if he_so is not None: ra['he_so'] = he_so
        bm = _nap_bac()
        if bm: ra = bm.gan_bac(copy.deepcopy(ra))   # ghi them.bac (+ bac_may, bac_ly_do); bac= ghi tay thắng; nen/xa không gán
        return ra

    def so_khoi(self):
        return len(self.khoi)


def noi(c, s, giu=(), bo=(), san=None, co_do=1.0):
    """Nới cả bối cảnh c (dict canh.json) quanh gốc (0,0,0), GIỮ cỡ đồ đạc: dùng sau khi chụp đúng góc ảnh gốc thấy phòng chật.
    s = số (đều 3 chiều) hoặc (sx, sy, sz) (vd ngang+sâu ×2, cao ×1,3).
    giu = [(tiền tố, (ox, oy, oz))]: khối tên = tiền tố hoặc bắt đầu 'tiền tố-' chỉ dời theo gốc đồ (o·(s-1)), không phóng.
    bo = tiền tố khối bỏ đi để người gọi dựng lại theo số mới (mái dốc, cầu thang: phóng lệch trục làm sai dốc/bậc).
    san = các mức sàn (trước nới), vd (1.0, 12.3): khi nới lệch trục, khối loai 'vat' không có trong giu cũng giữ cỡ,
    dời tâm XZ ×s và dời Y theo mức sàn ngay dưới chân nó (đồ chồng nhau dời cùng nhau).
    co_do = hệ số phóng cỡ đồ đạc (đồ trong giu + đồ lẻ theo san) quanh gốc đồ đã dời (chân đồ vẫn trên sàn); 1 = giữ cỡ.
    Còn lại (tường, sàn, cửa, đèn, góc máy, mặt bằng, ô cửa game) phóng theo trục. Ghi c['noi'] = tích các lần nới."""
    import copy
    S = [float(s)] * 3 if isinstance(s, (int, float)) else [float(v) for v in s]
    deu = S[0] == S[1] == S[2]
    c = copy.deepcopy(c); ds = [(t, o) for t, o in giu]
    def khop(ten, t): return ten == t or ten.startswith(t + '-')
    def tim(ten):
        for t, o in ds:
            if khop(ten, t): return o
    if bo: c['khoi'] = [k for k in c['khoi'] if not any(khop(k[0], t) for t in bo)]
    def doi(k, t, d, g=None):
        """dời d; g = gốc đồ (sau khi dời) để phóng cỡ ×co_do."""
        f = co_do if g is not None else 1.0
        P = lambda v, j: g[j] + (v + d[j] - g[j]) * f if f != 1.0 else v + d[j]
        k[2:8] = [P(k[2 + i], i // 2) for i in range(6)]
        if t:
            for q in ('tam', 'a', 'b'):
                if q in t: t[q] = [P(t[q][j], j) for j in range(3)]
            if 'dinh' in t: t['dinh'] = [[round(P(p[j], j), 4) for j in range(3)] for p in t['dinh']]
            if 'bien' in t: t['bien'] = [[round(r * f, 4), round(P(y, 1), 4)] for r, y in t['bien']]
            if f != 1.0:
                if 'co' in t: t['co'] = [v * f for v in t['co']]
                if 'day' in t: t['day'] *= f
                if 'R' in t: t['R'] *= f
    for k in c['khoi']:
        o = tim(k[0]); t = k[9] if len(k) > 9 else None
        if o is not None:
            doi(k, t, [o[j] * (S[j] - 1) for j in range(3)], [o[j] * S[j] for j in range(3)])
        elif not deu and san is not None and k[1] == 'vat':
            f = max([v for v in san if v <= k[4] + .05] or [0]); cx, cz = (k[2] + k[3]) / 2, (k[6] + k[7]) / 2
            doi(k, t, [cx * (S[0] - 1), f * (S[1] - 1), cz * (S[2] - 1)], [cx * S[0], f * S[1], cz * S[2]])
        else:
            k[2:8] = [k[2 + i] * S[i // 2] for i in range(6)]
            if t:
                for q in ('tam', 'a', 'b'):
                    if q in t: t[q] = [t[q][j] * S[j] for j in range(3)]
                if 'co' in t: t['co'] = [t['co'][j] * S[j] for j in range(3)]
                if 'day' in t: t['day'] *= min(S)
                if 'dinh' in t: t['dinh'] = [[round(p[j] * S[j], 4) for j in range(3)] for p in t['dinh']]
                if 'bien' in t: t['bien'] = [[round(r * min(S[0], S[2]), 4), round(y * S[1], 4)] for r, y in t['bien']]
                if 'R' in t: t['R'] *= min(S)
                if t.get('hinh') == 'vong': k[2:8] = _hop_vong(t)   # vòng giữ tròn khi nới lệch trục: hộp tính lại theo tâm, R, ống
        k[2:8] = [round(v, 4) for v in k[2:8]]
    for l in c.get('den', []): l['p'] = [l['p'][j] * S[j] for j in range(3)]; l['tam'] = l.get('tam', 16) * max(S)
    for m in c.get('may', []):
        for q in ('p', 't'): m[q] = [m[q][j] * S[j] for j in range(3)]
    for m in c.get('mat_bang', []): m['hop'] = [v * S[0 if i < 2 else 2] for i, v in enumerate(m['hop'])]
    for d in c.get('cua', []): d['lo'] = [v * S[i // 2] for i, v in enumerate(d['lo'])]
    if 'hop' in c: c['hop'] = [v * S[0 if i < 2 else 2] for i, v in enumerate(c['hop'])]
    cu = c.get('noi', 1); cu = [cu] * 3 if isinstance(cu, (int, float)) else cu
    moi = [round(cu[j] * S[j], 4) for j in range(3)]
    c['noi'] = moi[0] if moi[0] == moi[1] == moi[2] else moi
    if co_do != 1.0 or 'co_do' in c: c['co_do'] = round(c.get('co_do', 1.0) * co_do, 4)
    return c


def _tach_thanh(k):
    t = k[9] if len(k) > 9 else {}
    if t.get('hinh') == 'thanh':
        a, b, d = t['a'], t['b'], t['day']; L = math.dist(a, b); n = max(1, math.ceil(L / max(d, .25)))
        diem = [[a[j] + (b[j] - a[j]) * (i + .5) / n for j in range(3)] for i in range(n)]
    elif t.get('hinh') == 'vong':
        d, cung = t['day'], t.get('cung', 360); n = max(1, math.ceil(t['R'] * math.radians(cung) / max(d, .25)))
        diem = [_diem_vong(t, t.get('tu', 0) + cung * (i + .5) / n) for i in range(n)]
    else:
        return [k]
    ra = []
    for p in diem:
        s = max(d, .25) / 2   # khối lập phương nối liền theo đường thanh / vòng
        ra.append([k[0], k[1], round(p[0] - s, 3), round(p[0] + s, 3), round(p[1] - s, 3), round(p[1] + s, 3), round(p[2] - s, 3), round(p[2] + s, 3), k[8]]
                  + ([{x: y for x, y in t.items() if x in ('vl', 'sang', 'trong')}] if any(x in t for x in ('vl', 'sang', 'trong')) else []))
    return ra


# ---- hình học: vòng, lưới, dời, quay ----------------------------------------------------------------------
def _diem_vong(t, goc):
    """điểm trên đường tâm ống ở góc `goc` độ."""
    u, v, _ = HE_VONG[t['truc']]; a = math.radians(goc)
    return [t['tam'][j] + t['R'] * (u[j] * math.cos(a) + v[j] * math.sin(a)) for j in range(3)]


def _hop_vong(t):
    """hộp bao đúng của (đoạn) xuyến: cực trị nằm ở hai đầu cung hoặc ở các góc bội 90°, mép trong / ngoài ống."""
    u, v, n = HE_VONG[t['truc']]; tu, cung, R, r = t.get('tu') or 0, t.get('cung', 360), t['R'], t['day'] / 2
    goc = [tu, tu + cung] + [g for g in range(int(math.floor(tu / 90)) * 90, int(math.ceil((tu + cung) / 90)) * 90 + 1, 90) if tu <= g <= tu + cung]
    ds = [[rho * (u[j] * math.cos(math.radians(g)) + v[j] * math.sin(math.radians(g))) for j in range(3)] for g in goc for rho in (R - r, R + r)]
    ra = []
    for j in range(3):
        lo, hi = (-r, r) if n[j] else (min(p[j] for p in ds), max(p[j] for p in ds))
        ra += [round(t['tam'][j] + lo, 3), round(t['tam'][j] + hi, 3)]
    return ra


def _kiem_luoi(dinh, mat):
    """kiểm lưới kín, cùng chiều; trả danh sách mặt đã quay ra ngoài."""
    mat = [[int(i) for i in f] for f in mat]
    canh = set(); dung = set()
    for f in mat:
        assert len(f) >= 3 and len(set(f)) == len(f) and all(0 <= i < len(dinh) for i in f), f'mặt sai: {f}'
        for a, b in zip(f, f[1:] + f[:1]):
            assert (a, b) not in canh, f'lưới lệch chiều hoặc một cạnh có hơn hai mặt: {a}-{b}'
            canh.add((a, b)); dung.add(a)
    assert all((b, a) in canh for a, b in canh), 'lưới hở: có cạnh chỉ thuộc một mặt'
    assert len(dung) == len(dinh), 'có đỉnh không thuộc mặt nào'
    the_tich = 0.0
    for f in mat:
        p = dinh[f[0]]
        for i in range(1, len(f) - 1):
            q, r = dinh[f[i]], dinh[f[i + 1]]
            the_tich += p[0] * (q[1] * r[2] - q[2] * r[1]) - p[1] * (q[0] * r[2] - q[2] * r[0]) + p[2] * (q[0] * r[1] - q[1] * r[0])
    return mat if the_tich >= 0 else [f[::-1] for f in mat]


def _chia_mot(V, F):
    """một nấc Catmull-Clark (lưới kín). Khớp chiaMot trong tools/hinh_chung/hinh.js."""
    tb = lambda ds: [sum(p[j] for p in ds) / len(ds) for j in range(3)]
    tam_mat = [tb([V[i] for i in f]) for f in F]
    canh = {}
    for m, f in enumerate(F):
        for a, b in zip(f, f[1:] + f[:1]): canh.setdefault((min(a, b), max(a, b)), []).append(m)
    mat_cua = [[] for _ in V]; giua = [[] for _ in V]
    for m, f in enumerate(F):
        for i in f: mat_cua[i].append(tam_mat[m])
    diem_canh = []; chi = {}
    for (a, b), ms in canh.items():
        g = tb([V[a], V[b]]); giua[a].append(g); giua[b].append(g)
        chi[(a, b)] = len(diem_canh); diem_canh.append(tb([V[a], V[b], tam_mat[ms[0]], tam_mat[ms[1]]]))
    moi_v = []
    for i, p in enumerate(V):
        n = len(giua[i])
        Q, R = tb(mat_cua[i]), tb(giua[i])
        moi_v.append([(Q[j] + 2 * R[j] + (n - 3) * p[j]) / n for j in range(3)])
    g1, g2 = len(V), len(V) + len(F)
    moi_f = []
    for m, f in enumerate(F):
        L = len(f)
        e = [g2 + chi[(min(f[j], f[(j + 1) % L]), max(f[j], f[(j + 1) % L]))] for j in range(L)]
        moi_f += [[f[j], e[j], g1 + m, e[j - 1]] for j in range(L)]
    return moi_v + tam_mat + diem_canh, moi_f


def _hop_luoi(t):
    V, F = t['dinh'], t['mat']
    for _ in range(t.get('cap', 2)): V, F = _chia_mot(V, F)
    return [round(f(p[j] for p in V), 4) for j in range(3) for f in (min, max)]


def _khung_goi(mep, nam=False):
    """khung gối trong [-1,1]³ (dày theo y): vỏ hộp chia 6×2×6; mép (đường may) mỏng, phồng nhanh vào giữa; cạnh thắt vào, bốn góc nhô.
    nam=True: nửa dưới nông và bẹt (gối đè lên mặt đỡ)."""
    XS = (-1, -.82, -.45, 0, .45, .82, 1); YS = (-1, 0, 1); N = (len(XS) - 1, len(YS) - 1, len(XS) - 1)
    dinh, so = [], {}

    def v(i, j, k):
        if (i, j, k) not in so:
            x, y, z = XS[i], YS[j], XS[k]
            vom = (1 - x * x) * (1 - z * z)
            day = mep + (1 - mep) * vom ** .23
            if nam and y < 0:
                sau = 1 - .45 * (1 - mep)                   # đáy nông hơn mặt trên (mep .9 ≈ đối xứng)
                day = mep * sau + (1 - mep) * sau * vom ** .23
            so[(i, j, k)] = len(dinh)
            dinh.append([x * (1 - .12 * (1 - mep) * (1 - z * z)), y * day, z * (1 - .12 * (1 - mep) * (1 - x * x))])
        return so[(i, j, k)]
    mat = []
    for truc in range(3):
        a, b = (truc + 1) % 3, (truc + 2) % 3          # a × b = +truc
        for dau in (0, 1):
            for i in range(N[a]):
                for j in range(N[b]):
                    q = []
                    for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1)):
                        c = [0, 0, 0]; c[truc] = N[truc] * dau; c[a] = i + di; c[b] = j + dj; q.append(v(*c))
                    mat.append(q if dau else q[::-1])
    return dinh, mat


def _lam_tron(x, n=4):
    x = round(x, n)
    return 0.0 if x == 0 else x


def _tinh_tien(k, d):
    """dời một khối tại chỗ theo d, kể cả a/b/tam/dinh/bien."""
    for i in range(6): k[2 + i] = _lam_tron(k[2 + i] + d[i // 2])
    t = k[9] if len(k) > 9 else None
    if not t: return k
    for q in ('tam', 'a', 'b'):
        if q in t: t[q] = [_lam_tron(t[q][j] + d[j]) for j in range(3)]
    if 'dinh' in t: t['dinh'] = [[_lam_tron(p[j] + d[j]) for j in range(3)] for p in t['dinh']]
    if 'bien' in t: t['bien'] = [[r, _lam_tron(y + d[1])] for r, y in t['bien']]
    return k


def _bao_that(k):
    t = k[9] if len(k) > 9 else {}
    if t.get('hinh') != 'thanh': return k[2:8]
    a, b, r = t['a'], t['b'], t['day'] / 2; L = math.dist(a, b) or 1.0
    ra = []
    for j in range(3):
        e = r * math.sqrt(max(0.0, 1 - ((b[j] - a[j]) / L) ** 2))
        ra += [min(a[j], b[j]) - e, max(a[j], b[j]) + e]
    return ra


def _mt_truc(truc, goc):
    c, s = math.cos(math.radians(goc)), math.sin(math.radians(goc))
    c, s = (round(c), round(s)) if abs(goc / 90 - round(goc / 90)) < 1e-9 else (c, s)
    return {'x': [[1, 0, 0], [0, c, -s], [0, s, c]], 'y': [[c, 0, s], [0, 1, 0], [-s, 0, c]], 'z': [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[truc]


def _nhan(M, v): return [sum(M[i][j] * v[j] for j in range(3)) for i in range(3)]


def _quay_khoi(k, T, truc, goc):
    """bản sao của khối k quay `goc` độ quanh trục `truc` qua điểm T (toạ độ thế giới)."""
    M = _mt_truc(truc, goc)
    P = lambda p: [_lam_tron(T[i] + v) for i, v in enumerate(_nhan(M, [p[j] - T[j] for j in range(3)]))]
    m = copy.deepcopy(k)
    t = m[9] if len(m) > 9 else {}
    h = t.get('hinh', 'hop')
    tam = [(m[2] + m[3]) / 2, (m[4] + m[5]) / 2, (m[6] + m[7]) / 2]
    co = [m[3] - m[2], m[5] - m[4], m[7] - m[6]]
    # ma trận hoán vị (góc bội 90°) thì hộp trục vẫn là hộp trục
    thang = lambda Q: all(min(abs(v), abs(abs(v) - 1)) < 1e-9 for hang in Q for v in hang)
    hop = lambda c, s: [_lam_tron(c[j] + dau * s[j] / 2, 3) for j in range(3) for dau in (-1, 1)]
    i_truc = 'xyz'.index(truc)
    if h == 'thanh':
        t['a'], t['b'] = P(t['a']), P(t['b']); r = t['day'] / 2
        m[2:8] = [_lam_tron(f(t['a'][j], t['b'][j]) + dau * r, 3) for j in range(3) for f, dau in ((min, -1), (max, 1))]
    elif h == 'luoi':
        t['dinh'] = [P(p) for p in t['dinh']]; m[2:8] = _hop_luoi(t)
    elif h == 'vong':
        u, v, n = HE_VONG[t['truc']]; tu, cung = t.get('tu') or 0, t.get('cung', 360)
        huong = lambda g: _nhan(M, [u[j] * math.cos(math.radians(g)) + v[j] * math.sin(math.radians(g)) for j in range(3)])
        n2 = _nhan(M, n)
        moi = [c for c in 'xyz' if abs(abs(n2['xyz'.index(c)]) - 1) < 1e-6]
        assert moi, f'vòng {k[0]!r}: quay {goc:g}° quanh {truc} làm trục vòng lệch, không ghi được (chỉ quay quanh trục của vòng hoặc góc bội 90°)'
        u2, v2, e = HE_VONG[moi[0]]
        s = huong(tu if sum(n2[j] * e[j] for j in range(3)) > 0 else tu + cung)   # trục lật ngược thì cung đi chiều kia
        a = math.degrees(math.atan2(sum(s[j] * v2[j] for j in range(3)), sum(s[j] * u2[j] for j in range(3))))
        t['truc'], t['tam'] = moi[0], P(t['tam'])
        t.pop('tu', None)
        if cung < 360 and abs(a) > 1e-6: t['tu'] = round(a, 4)
        m[2:8] = _hop_vong(t)
    elif h == 'hop_xoay' or h == 'hop':
        c0, s0, x0 = (t['tam'], t['co'], t['xoay']) if h == 'hop_xoay' else (tam, co, [0, 0, 0])
        rx, ry, rz = x0
        cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
        R0 = [[cy * cz, -cy * sz, sy],
              [sx * sy * cz + cx * sz, -sx * sy * sz + cx * cz, -sx * cy],
              [-cx * sy * cz + sx * sz, cx * sy * sz + sx * cz, cx * cy]]
        Q = [[sum(M[i][q] * R0[q][j] for q in range(3)) for j in range(3)] for i in range(3)]
        c1 = P(c0)
        for key in ('tam', 'co', 'xoay', 'hinh'): t.pop(key, None)
        if thang(Q):
            m[2:8] = hop(c1, [sum(abs(Q[i][j]) * s0[j] for j in range(3)) for i in range(3)])
        else:   # tách góc Euler XYZ (như three.js)
            ey = math.asin(max(-1.0, min(1.0, Q[0][2])))
            if abs(Q[0][2]) < .9999999: ex, ez = math.atan2(-Q[1][2], Q[2][2]), math.atan2(-Q[0][1], Q[0][0])
            else: ex, ez = math.atan2(Q[2][1], Q[1][1]), 0.0
            xoay = [round(ex, 5), round(ey, 5), round(ez, 5)]
            t.update(hinh='hop_xoay', tam=c1, co=[_lam_tron(v) for v in s0], xoay=xoay)
            m[2:8] = [_lam_tron(v, 3) for v in Canh._bao_xoay(c1, s0, xoay)]
    elif h in ('tru', 'tien', 'cau'):
        c1 = P(tam); a, b = (i_truc + 1) % 3, (i_truc + 2) % 3
        tron = abs(co[a] - co[b]) < 1e-6                                   # tròn quanh trục quay
        if h == 'cau':
            if tron: s1 = co
            else:
                assert thang(M), f'cầu dẹt {k[0]!r} chỉ quay được góc bội 90°'
                s1 = [sum(abs(M[i][j]) * co[j] for j in range(3)) for i in range(3)]
            m[2:8] = hop(c1, s1)
        elif truc == 'y':
            if abs(co[0] - co[2]) < 1e-6: s1 = co
            else:
                assert thang(M), f'trụ dẹt {k[0]!r} chỉ quay được góc bội 90°'
                s1 = [sum(abs(M[i][j]) * co[j] for j in range(3)) for i in range(3)]
            m[2:8] = hop(c1, s1)
            if h == 'tien': t['bien'] = [[r, _lam_tron(y + c1[1] - tam[1])] for r, y in t['bien']]
        elif abs(goc % 360) < 1e-9:
            pass
        else:
            assert h == 'tru' and abs(co[0] - co[2]) < 1e-6, f'{h} {k[0]!r} không nghiêng được (chỉ quay quanh trục y)'
            day = round(co[0], 4)
            t.update(hinh='thanh', tron=True, day=day, a=P([tam[0], m[4], tam[2]]), b=P([tam[0], m[5], tam[2]]))
            m[2:8] = [_lam_tron(f(t['a'][j], t['b'][j]) + dau * day / 2, 3) for j in range(3) for f, dau in ((min, -1), (max, 1))]
    if len(m) > 9 and not m[9]: del m[9:]
    elif len(m) == 9 and t: m.append(t)
    return m


def ghi(canh, duong, khoa):
    """thêm/thay bối cảnh `khoa` vào file canh.json (tạo mới nếu chưa có)."""
    import pathlib
    p = pathlib.Path(duong); d = json.loads(p.read_text(encoding='utf8')) if p.exists() else {}
    d[khoa] = canh
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding='utf8')
    return p
