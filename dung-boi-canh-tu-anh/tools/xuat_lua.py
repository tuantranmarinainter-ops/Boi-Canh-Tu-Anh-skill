"""Xuất bối cảnh canh.json (dạng skill dung-boi-canh-tu-anh, DAC_TA.md) sang Lua kiểu E5 để dựng lại trong Roblox Studio.
  python -I -X utf8 tools/boi_canh/xuat_lua.py <canh.json> <KHOÁ> <thư mục ra> [--ox X] [--oy Y] [--oz Z] [--lo 500]
        [--thu-muc Tên_Folder] [--chu chu.json]
Ra:
  <ra>/lo_XX.lua  mỗi lô tự chứa (đầu E5 + bảng dữ liệu), chạy bằng execute_luau / Command Bar; dựng vào Folder ngoài
                  DataModel rồi mới gắn Parent (nhẹ cho Studio). Lô 00 xoá Folder cũ cùng tên trước khi dựng.
  <ra>/<KHOÁ>.lua  gộp mọi lô, task.wait() giữa các lô (chạy một lần trong plugin/Command Bar).
  <ra>/dem.json    số khối mỗi nhóm (tiền tố tên trước dấu '-') + số đèn, để đối chiếu sau khi dựng.
Ánh xạ (ANH_XA.md mục 1, 3): hop→E.B, tru→E.Cy, thanh→E.Bar, cau→E.Cau (Ball hoặc mesh cầu), hop_xoay→E.X
(CFrame.fromEulerAnglesXYZ = Euler XYZ của three.js), sang/neon→Material Neon, trong→Transparency, den→PointLight.
vl→Enum.Material theo ANH_XA mục 3; texture Poly Haven đổi sang Material gần nhất (TEX_VL). Decal ảnh cục bộ chưa
upload thì thay bằng SurfaceGui + TextLabel nếu --chu cho chữ: {"<nguồn tex>": "chữ"}.
Toạ độ: three.js và Roblox cùng hệ tay phải, Y lên -> chép thẳng, cộng (ox, oy, oz)."""
import json, math, pathlib, sys

VL = {'van_go': 'WoodPlanks', 'go': 'Wood', 'kim_loai': 'Metal', 'gi': 'CorrodedMetal', 'da': 'Slate', 'kinh': 'Glass',
      'co': 'Grass', 'dat': 'Ground', 'nhua': 'SmoothPlastic', 'neon': 'Neon', 'vai': 'Fabric'}
TEX_VL = [('cobblestone', 'Cobblestone'), ('asphalt', 'Asphalt'), ('brick', 'Brick'), ('plaster', 'Plaster'),
          ('grass', 'Grass'), ('soil', 'Ground'), ('roof_tiles', 'Slate'), ('pavers', 'Pavement'), ('marble', 'Marble'),
          ('parquet', 'WoodPlanks'), ('wood_floor', 'WoodPlanks'), ('plank', 'WoodPlanks'), ('veneer', 'Wood'),
          ('linen', 'Fabric'), ('tiles', 'Pavement'), ('stone_wall', 'Rock')]

DAU = r'''-- Dựng bằng tools/boi_canh/xuat_lua.py (skill dung-boi-canh-tu-anh) · kiểu E5: E.B, E.Cy, E.Bar, E.Cau, E.X, E.Neon
local M, C = Enum.Material, Color3.fromHex
local E = {}
local function mk(par, name, size, cf, hex, mat, shape)
  local p = Instance.new("Part"); p.Name = name; p.Anchored = true; p.Size = size; p.CFrame = cf
  p.Color = C(hex); p.Material = M[mat] or M.SmoothPlastic; p.TopSurface = Enum.SurfaceType.Smooth; p.BottomSurface = Enum.SurfaceType.Smooth
  if shape then p.Shape = shape end
  if math.max(size.X, size.Y, size.Z) < 1 then p.CastShadow = false end
  p.Parent = par; return p
end
function E.B(name,x0,x1,y0,y1,z0,z1,hex,mat,par)
  return mk(par,name,Vector3.new(math.max(x1-x0,.05),math.max(y1-y0,.05),math.max(z1-z0,.05)),CFrame.new((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),hex,mat)
end
function E.Cy(name,cx,cz,y0,y1,diam,hex,mat,par)
  return mk(par,name,Vector3.new(math.max(y1-y0,.05),diam,diam),CFrame.new(cx,(y0+y1)/2,cz)*CFrame.Angles(0,0,math.pi/2),hex,mat,Enum.PartType.Cylinder)
end
function E.Bar(name,ax,ay,az,bx,by,bz,thick,hex,mat,par)
  local a,b = Vector3.new(ax,ay,az),Vector3.new(bx,by,bz); local L = (b-a).Magnitude
  local cf = (L < 1e-4) and CFrame.new(a) or CFrame.lookAt((a+b)/2,b)
  return mk(par,name,Vector3.new(thick,thick,math.max(L,.05)),cf,hex,mat)
end
function E.Cau(name,x0,x1,y0,y1,z0,z1,hex,mat,par)
  local s = Vector3.new(x1-x0,y1-y0,z1-z0); local cf = CFrame.new((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)
  if math.abs(s.X-s.Y) < .01 and math.abs(s.X-s.Z) < .01 then return mk(par,name,s,cf,hex,mat,Enum.PartType.Ball) end
  local p = mk(par,name,s,cf,hex,mat); local m = Instance.new("SpecialMesh"); m.MeshType = Enum.MeshType.Sphere; m.Parent = p; return p
end
function E.X(name,cx,cy,cz,sx,sy,sz,rx,ry,rz,hex,mat,par)
  return mk(par,name,Vector3.new(sx,sy,sz),CFrame.new(cx,cy,cz)*CFrame.fromEulerAnglesXYZ(rx,ry,rz),hex,mat)
end
function E.Neon(name,x0,x1,y0,y1,z0,z1,hex,range,br,par)
  local p = E.B(name,x0,x1,y0,y1,z0,z1,hex,"Neon",par)
  local l = Instance.new("PointLight"); l.Color = C(hex); l.Range = range or 16; l.Brightness = br or 2; l.Parent = p; return p
end
local function chu(p, text, mat)
  for _, f in ipairs(mat) do
    local g = Instance.new("SurfaceGui"); g.Face = Enum.NormalId[f]; g.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud; g.PixelsPerStud = 40
    local t = Instance.new("TextLabel"); t.Size = UDim2.fromScale(1,1); t.BackgroundTransparency = 1; t.Text = text
    t.TextScaled = true; t.Font = Enum.Font.GothamBold; t.TextColor3 = Color3.fromHex("fff4d6"); t.TextStrokeTransparency = .4; t.Parent = g
    g.Parent = p
  end
end
'''

THAN = r'''local ROOT_NAME, OX, OY, OZ = %s, %r, %r, %r
local root = workspace:FindFirstChild(ROOT_NAME)
%s
if not root then root = Instance.new("Folder"); root.Name = ROOT_NAME; root.Parent = workspace end
local D = %s
local tam, nhom = {}, {}
local function lay(n) local f = tam[n]; if not f then f = root:FindFirstChild(n) or Instance.new("Folder"); f.Name = n; tam[n] = f end; return f end
local dem = 0
for _, k in ipairs(D) do
  local h, ten, g, hex, mat, tr, sang = k[1], k[2], k[3], k[4], k[5], k[6], k[7]
  local par = lay(g); local v = k[8]; local p
  if h == "B" then p = E.B(ten, v[1]+OX,v[2]+OX, v[3]+OY,v[4]+OY, v[5]+OZ,v[6]+OZ, hex, mat, par)
  elseif h == "Cy" then p = E.Cy(ten, v[1]+OX, v[2]+OZ, v[3]+OY, v[4]+OY, v[5], hex, mat, par)
  elseif h == "Bar" then p = E.Bar(ten, v[1]+OX,v[2]+OY,v[3]+OZ, v[4]+OX,v[5]+OY,v[6]+OZ, v[7], hex, mat, par)
  elseif h == "Cau" then p = E.Cau(ten, v[1]+OX,v[2]+OX, v[3]+OY,v[4]+OY, v[5]+OZ,v[6]+OZ, hex, mat, par)
  elseif h == "X" then p = E.X(ten, v[1]+OX,v[2]+OY,v[3]+OZ, v[4],v[5],v[6], v[7],v[8],v[9], hex, mat, par)
  elseif h == "L" then p = E.B(ten, v[1]+OX-.1,v[1]+OX+.1, v[2]+OY-.1,v[2]+OY+.1, v[3]+OZ-.1,v[3]+OZ+.1, hex, "SmoothPlastic", par)
    p.Transparency = 1; p.CanCollide = false; p.CastShadow = false
    local l = Instance.new("PointLight"); l.Color = C(hex); l.Range = v[4]; l.Brightness = v[5]; l.Parent = p end
  if p and h ~= "L" then
    if tr and tr > 0 then p.Transparency = tr end
    if sang then p.Material = M.Neon end
    p.CanCollide = k[9] == 1
    if k[10] then chu(p, k[10][1], k[10][2]) end
  end
  dem += 1
end
for _, f in pairs(tam) do f.Parent = root end
return "lô xong: " .. dem .. " khối vào " .. ROOT_NAME
'''


def _lua(v):
    if isinstance(v, str): return json.dumps(v, ensure_ascii=False)
    if isinstance(v, bool): return 'true' if v else 'false'
    if v is None: return 'nil'
    if isinstance(v, (int, float)): return repr(round(v, 3)) if isinstance(v, float) else str(v)
    return '{' + ','.join(_lua(x) for x in v) + '}'


def vat_lieu(t, tex):
    """vl + texture -> tên Enum.Material."""
    if t.get('sang') or t.get('vl') == 'neon': return 'Neon'
    if t.get('vl') == 'kinh': return 'Glass'
    ng = (tex.get(t.get('tex')) or {}).get('nguon', '') if t.get('tex') else ''
    for k, m in TEX_VL:
        if k in ng: return m
    return VL.get(t.get('vl'), 'SmoothPlastic')


def mat_mong(b):
    """mặt SurfaceGui cho khối biển mỏng: hai mặt của trục mỏng nhất."""
    d = [b[3] - b[2], b[5] - b[4], b[7] - b[6]]; i = d.index(min(d))
    return [['Right', 'Left'], ['Top', 'Bottom'], ['Back', 'Front']][i]


def doi_khoi(b, tex, chu=None):
    """một khối canh.json -> bản ghi Lua {h, ten, nhom, hex, mat, trong, sang, so, va, chu}."""
    t = b[9] if len(b) > 9 and isinstance(b[9], dict) else {}
    ten, loai = b[0], b[1]; x0, x1, y0, y1, z0, z1 = b[2:8]; hex_ = b[8] or 'a0a0a0'
    g = ten.split('-')[0] or 'Khac'; h = t.get('hinh', 'hop'); mat = vat_lieu(t, tex)
    if h in ('tru', 'tien'): so = ['Cy', [(x0 + x1) / 2, (z0 + z1) / 2, y0, y1, min(x1 - x0, z1 - z0)]]
    elif h == 'thanh': so = ['Bar', list(t['a']) + list(t['b']) + [t.get('day', .3)]]
    elif h == 'cau': so = ['Cau', [x0, x1, y0, y1, z0, z1]]
    elif h == 'hop_xoay': so = ['X', list(t['tam']) + list(t['co']) + list(t['xoay'])]
    else: so = ['B', [x0, x1, y0, y1, z0, z1]]
    va = 0 if loai == 'xa' or t.get('trong', 0) >= .3 else 1
    ng = (tex.get(t.get('tex')) or {}).get('nguon') if t.get('tex') else None
    c = [chu[ng], mat_mong(b)] if chu and ng in chu else None
    return [so[0], ten, g, hex_, mat, t.get('trong') or 0, bool(t.get('sang')), so[1], va, c]


def xuat(c, ox=0., oy=0., oz=0., lo=500, thu_muc='BoiCanh', chu=None):
    """-> (danh sách chuỗi Lua từng lô, dem). Đèn `den` thành khối ẩn có PointLight trong nhóm 'Den'."""
    tex = c.get('tex') or {}; ox, oy, oz = float(ox), float(oy), float(oz)
    ds = [doi_khoi(b, tex, chu) for b in c['khoi']]
    for i, d in enumerate(c.get('den') or []):
        ds.append(['L', f'den{i}', 'Den', d.get('mau', 'ffffff'), 'SmoothPlastic', 0, False, list(d['p']) + [d.get('tam', 16), d.get('do', 2)], 0, None])
    dem = {}
    for k in ds: dem[k[2]] = dem.get(k[2], 0) + 1
    lua = []
    for i in range(0, len(ds), lo):
        xoa = 'if root then root:Destroy(); root = nil end' if i == 0 else ''
        lua.append(DAU + THAN % (_lua(thu_muc), ox, oy, oz, xoa, '{\n' + ',\n'.join(_lua(k) for k in ds[i:i + lo]) + '\n}'))
    return lua, dict(tong=len(ds), nhom=dem, ox=ox, oy=oy, oz=oz, thu_muc=thu_muc, lo=len(lua))


def _R_lookat(a, b):
    """ma trận xoay 9 số (hàng) như CFrame.lookAt(giữa, b): cột Z = -(b-a)."""
    d = [b[i] - a[i] for i in range(3)]; L = math.sqrt(sum(v * v for v in d)) or 1; f = [v / L for v in d]
    up = [0, 1, 0] if abs(f[1]) < .999 else [1, 0, 0]
    r = [f[1] * up[2] - f[2] * up[1], f[2] * up[0] - f[0] * up[2], f[0] * up[1] - f[1] * up[0]]
    n = math.sqrt(sum(v * v for v in r)); r = [v / n for v in r]
    u = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]]
    z = [-v for v in f]
    return [r[0], u[0], z[0], r[1], u[1], z[1], r[2], u[2], z[2]]


def _R_xyz(rx, ry, rz):
    """Rx·Ry·Rz (Euler XYZ của three.js = CFrame.fromEulerAnglesXYZ), 9 số theo hàng."""
    cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    return [cy * cz, -cy * sz, sy,
            cx * sz + sx * sy * cz, cx * cz - sx * sy * sz, -sx * cy,
            sx * sz - cx * sy * cz, sx * cz + cx * sy * sz, cx * cy]


def hang_plugin(c, ox=0., oy=0., oz=0., goc='E5', chu=None):
    """-> (hàng JSON cho plugin DungBinhMinh, danh sách chữ biển, đèn).
    Hàng = [folder, tên mã hoá, hình 0 hộp|1 trụ|2 cầu|3 mesh cầu, x,y,z, R9|0, sx,sy,sz, màu int, vl, trong, va_chạm].
    Tên mã hoá 'tên|Material|sáng|chỉ số chữ' để bước hậu kỳ (hau_ky_lua) đặt Material/Neon/SurfaceGui rồi trả tên."""
    tex = c.get('tex') or {}; rows, chus = [], []
    for b in c['khoi']:
        k = doi_khoi(b, tex, chu); h, ten, g, hex_, mat, tr, sang, v, va, ch = k
        ci = ''
        if ch: chus.append(ch); ci = str(len(chus))
        R = 0
        if h == 'B': hh = 0; p = [(v[0] + v[1]) / 2, (v[2] + v[3]) / 2, (v[4] + v[5]) / 2]; s = [v[1] - v[0], v[3] - v[2], v[5] - v[4]]
        elif h == 'Cau':
            p = [(v[0] + v[1]) / 2, (v[2] + v[3]) / 2, (v[4] + v[5]) / 2]; s = [v[1] - v[0], v[3] - v[2], v[5] - v[4]]
            hh = 2 if max(s) - min(s) < .01 else 3
        elif h == 'Cy': hh = 1; p = [v[0], (v[2] + v[3]) / 2, v[1]]; s = [v[3] - v[2], v[4], v[4]]; R = [0, -1, 0, 1, 0, 0, 0, 0, 1]
        elif h == 'Bar':
            a, bb = v[0:3], v[3:6]; hh = 0; p = [(a[i] + bb[i]) / 2 for i in range(3)]
            s = [v[6], v[6], math.dist(a, bb) or .05]; R = _R_lookat(a, bb)
        else: hh = 0; p = v[0:3]; s = v[3:6]; R = _R_xyz(*v[6:9])
        p = [round(p[0] + ox, 3), round(p[1] + oy, 3), round(p[2] + oz, 3)]
        R = [round(x, 5) for x in R] if R else 0
        rows.append([f'{goc}/{g}', f'{ten}|{mat}|{1 if sang else 0}|{ci}', hh, *p, R, *[round(max(x, .05), 3) for x in s],
                     int(hex_, 16), 'nhua', tr, va])
    den = [[round(d['p'][0] + ox, 3), round(d['p'][1] + oy, 3), round(d['p'][2] + oz, 3), d.get('mau', 'ffffff'), d.get('tam', 16), d.get('do', 2)]
           for d in c.get('den') or []]
    return rows, chus, den


HAU_KY = r'''-- Hậu kỳ sau plugin DungBinhMinh (tools/boi_canh/xuat_lua.py): đặt Material/Neon/chữ biển, đèn, chuyển sang Folder riêng.
local M, C = Enum.Material, Color3.fromHex
local SRC, DICH = workspace:FindFirstChild("BinhMinh") and workspace.BinhMinh:FindFirstChild(%s), %s
local CHU, DEN, OX = %s, %s, %r
assert(SRC, "chưa có Folder nguồn (chạy plugin trước)")
local old = workspace:FindFirstChild(DICH); if old then old:Destroy() end
local n = 0
for _, p in ipairs(SRC:GetDescendants()) do
  if p:IsA("BasePart") then
    local ten, mat, sang, ci = string.match(p.Name, "^(.*)|(%%w+)|(%%d)|(%%d*)$")
    if ten then
      p.Name = ten; p.Material = M[mat]; if sang == "1" then p.Material = M.Neon end
      if ci ~= "" then local c = CHU[tonumber(ci)]
        for _, f in ipairs(c[2]) do
          local g = Instance.new("SurfaceGui"); g.Face = Enum.NormalId[f]; g.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud; g.PixelsPerStud = 40
          local t = Instance.new("TextLabel"); t.Size = UDim2.fromScale(1, 1); t.BackgroundTransparency = 1; t.Text = c[1]; t.TextScaled = true
          t.Font = Enum.Font.GothamBold; t.TextColor3 = C("fff4d6"); t.TextStrokeTransparency = .4; t.Parent = g; g.Parent = p
        end
      end
      n += 1; if n %% 600 == 0 then task.wait() end
    end
  end
end
local fd = Instance.new("Folder"); fd.Name = "Den"; fd.Parent = SRC
for i, d in ipairs(DEN) do
  local p = Instance.new("Part"); p.Name = "den" .. i; p.Anchored = true; p.CanCollide = false; p.CastShadow = false; p.Transparency = 1
  p.Size = Vector3.new(.2, .2, .2); p.Position = Vector3.new(d[1], d[2], d[3])
  local l = Instance.new("PointLight"); l.Color = C(d[4]); l.Range = d[5]; l.Brightness = d[6]; l.Parent = p; p.Parent = fd
end
SRC.Name = DICH; SRC.Parent = workspace
local dem = 0; for _, d in ipairs(SRC:GetDescendants()) do if d:IsA("BasePart") then dem += 1 end end
return "hậu kỳ xong: " .. n .. " khối, " .. #DEN .. " đèn, tổng Part " .. dem .. " trong workspace." .. DICH
'''


def main():
    a = sys.argv[1:]
    if len(a) < 3: print(__doc__); sys.exit(2)
    lay = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    c = json.loads(pathlib.Path(a[0]).read_text(encoding='utf8'))[a[1]]
    chu = json.loads(pathlib.Path(lay('--chu')).read_text(encoding='utf8')) if lay('--chu') else None
    lua, dem = xuat(c, float(lay('--ox', 0)), float(lay('--oy', 0)), float(lay('--oz', 0)), int(lay('--lo', 500)), lay('--thu-muc', a[1]), chu)
    ra = pathlib.Path(a[2]); ra.mkdir(parents=True, exist_ok=True)
    for f in ra.glob('lo_*.lua'): f.unlink()
    for i, s in enumerate(lua): (ra / f'lo_{i:02d}.lua').write_text(s, encoding='utf8')
    gop = '\n'.join(f'do\n{s}\nend\ntask.wait()' for s in [x.replace('\nreturn "lô xong', '\nprint("lô xong') for x in lua])
    (ra / f'{a[1]}.lua').write_text(gop.replace('" .. ROOT_NAME\n', '" .. ROOT_NAME)\n'), encoding='utf8')
    (ra / 'dem.json').write_text(json.dumps(dem, ensure_ascii=False, indent=1), encoding='utf8')
    sys.stdout.reconfigure(encoding='utf-8')
    if '--plugin' in a:   # đường nạp không cần dán Lua: lô JSON cho plugin DungBinhMinh + hậu kỳ
        rows, chus, den = hang_plugin(c, float(lay('--ox', 0)), float(lay('--oy', 0)), float(lay('--oz', 0)), 'E5', chu)
        pj = ra / 'plugin'; pj.mkdir(exist_ok=True)
        for f in pj.glob('lo_*.json'): f.unlink()
        n = 800; so = 0
        for i in range(0, len(rows), n): (pj / f'lo_{so:02d}.json').write_text(json.dumps(rows[i:i + n], ensure_ascii=False), encoding='utf8'); so += 1
        (pj / 'hau_ky.lua').write_text(HAU_KY % (_lua('E5'), _lua(lay('--thu-muc', a[1])), _lua(chus), _lua(den), float(lay('--ox', 0))), encoding='utf8')
        print(f'plugin: {so} lô JSON (0-{so - 1}) + hau_ky.lua -> {pj}')
    print(f'{len(lua)} lô, {dem["tong"]} khối -> {ra}', json.dumps(dem['nhom'], ensure_ascii=False))


if __name__ == '__main__':
    main()
