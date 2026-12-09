"""Xuất vài khối của canh.json ra dữ liệu cho plugin Studio DungCanh (đường "giữ bo" sang Roblox).

Lấy hình ĐÃ LÀM MỀM y như trang three.js: dựng trang bằng xem_canh.py của skill dung-boi-canh-tu-anh (chỉ đọc) trong
Playwright, rồi đọc BufferGeometry (đỉnh, pháp tuyến, UV, chỉ số) + ma trận thế giới + màu + texture (canvas) của từng mesh.

  python -I -X utf8 tools/plugin_canh/xuat_mau.py <canh.json> <KHOÁ> <thư mục ra> --ten A,B,C [--doi 3000,0,3000]
         [--may x,y,z,tx,ty,tz,fov ...] [--skill <thư mục tools của skill>]

Ra (<ra>/):
  du_lieu.json   {"o":[dx,dy,dz], "khoi":[...], "tex":{...}}   plugin đọc qua http://127.0.0.1:<cổng>/du_lieu.json
     khoi mesh: {ten, loai:"mesh", cf:[x,y,z], hash, nv, nt, p,n,u (base64 float32), i (base64 uint32), mau, vl, tex, alpha}
     khoi part: {ten, loai:"part", cf:[x,y,z], r9:[...], size:[sx,sy,sz], mau, vl}
     tex: {ten: {w, h, hash, rgba (base64 RGBA8)}}  (đã nhân màu khối như three.js: map × color; với --nhuom thì ảnh gốc, khối mesh có nhuom:true và mau = màu nhuộm)
  ref_<i>.png    ảnh three.js ở từng --may (toạ độ canh.json, CHƯA cộng --doi)
  bao_cao.json   số tam giác, số đỉnh, cỡ texture
Toạ độ: trục three.js = trục Roblox, 1 đơn vị = 1 stud (như canh_sang_world.py). --doi cộng thêm vào mọi toạ độ (đặt cảnh xa bản dựng cũ).
"""
import argparse, base64, hashlib, importlib.util, io, json, pathlib, struct, sys

DAY = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(DAY))


def tim_skill(canh, tu_chon):
    if tu_chon: return pathlib.Path(tu_chon)
    for d in [canh.resolve().parent, *canh.resolve().parents]:
        f = d / '.claude/skills/dung-boi-canh-tu-anh/tools/xem_canh.py'
        if f.exists(): return f.parent
    raise FileNotFoundError('không thấy .claude/skills/dung-boi-canh-tu-anh/tools/xem_canh.py phía trên canh.json')


def nap(f):
    sp = importlib.util.spec_from_file_location(f.stem, f); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


DOC_JS = r'''(ten)=>{var ra=[];window.S.updateMatrixWorld(true);window.S.children.forEach(function(o){if(!o.isMesh||ten.indexOf(o.name)<0)return;
 var g=o.geometry,m=o.material,mp=null;
 if(m.map&&m.map.image){var im=m.map.image;if(im.toDataURL)mp=im.toDataURL('image/png');else{var cv=document.createElement('canvas');cv.width=im.width;cv.height=im.height;cv.getContext('2d').drawImage(im,0,0);mp=cv.toDataURL('image/png')}}
 ra.push({ten:o.name,p:Array.from(g.attributes.position.array),n:Array.from(g.attributes.normal.array),u:g.attributes.uv?Array.from(g.attributes.uv.array):null,
  i:g.index?Array.from(g.index.array):null,mw:o.matrixWorld.elements.slice(),mau:m.color.getHexString(),map:mp,
  rep:m.map?[m.map.repeat.x,m.map.repeat.y,m.map.offset.x,m.map.offset.y,m.map.flipY?1:0]:null,alpha:m.alphaTest||0,hai_mat:m.side===2})});return ra}'''


def b64(fmt, arr):
    return base64.b64encode(struct.pack('<%d%s' % (len(arr), fmt), *arr)).decode()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('canh'); ap.add_argument('khoa'); ap.add_argument('ra')
    ap.add_argument('--ten', help='tên khối, phẩy ngăn')
    ap.add_argument('--loc', help='regex tên khối được lấy (thay cho --ten)')
    ap.add_argument('--bo', help='regex tên khối bỏ')
    ap.add_argument('--kich-toi-da', type=float, default=200, help='bỏ khối có cạnh hộp bao lớn hơn (nền 900)')
    ap.add_argument('--gop', action='store_true', help='gộp lưới cùng texture / cùng màu+vật liệu (gop_luoi.py)')
    ap.add_argument('--nhuom', action='store_true', help='không nhân màu vào ảnh: các khối cùng vật liệu dùng chung 1 ảnh, màu nhuộm ở plugin (SurfaceAppearance.Color); cần --gop')
    ap.add_argument('--doi', default='0,0,0')
    ap.add_argument('--may', action='append', default=[], help='x,y,z,tx,ty,tz,fov (lặp được; dùng --may=... khi số âm)')
    ap.add_argument('--skill'); ap.add_argument('--w', type=int, default=960); ap.add_argument('--h', type=int, default=720)
    ap.add_argument('--tex-toi-da', type=int, default=512)
    a = ap.parse_args()
    nhuom = a.nhuom and a.gop
    if a.nhuom and not a.gop: print('cảnh báo: --nhuom chỉ có tác dụng cùng --gop, bỏ qua')
    from PIL import Image
    from playwright.sync_api import sync_playwright
    canh = pathlib.Path(a.canh); ra = pathlib.Path(a.ra); ra.mkdir(parents=True, exist_ok=True)
    sk = tim_skill(canh, a.skill); X = nap(sk / 'xem_canh.py')
    C = json.loads(canh.read_text(encoding='utf8'))[a.khoa]
    import re
    if a.ten:
        ten = [t.strip() for t in a.ten.split(',') if t.strip()]
        khoi = [b for b in C['khoi'] if b[0] in ten]
        thieu = set(ten) - {b[0] for b in khoi}
        if thieu: sys.exit('thiếu khối: %s' % ', '.join(sorted(thieu)))
    else:
        khoi = [b for b in C['khoi'] if re.search(a.loc or '.', b[0])]
    if a.bo: khoi = [b for b in khoi if not re.search(a.bo, b[0])]
    khoi = [b for b in khoi if max(b[3] - b[2], b[5] - b[4], b[7] - b[6]) <= a.kich_toi_da]
    ten = sorted({b[0] for b in khoi})
    c2 = dict(C); c2['khoi'] = khoi
    dx, dy, dz = [float(v) for v in a.doi.split(',')]
    T = X._t187(); loi = []
    html = '<!doctype html><meta charset="utf-8"><body style="margin:0">' + T.code_cu(X.js_canh(c2, 'ngay')) + T.goi() + '</body>'
    with sync_playwright() as pw:
        try: br = pw.chromium.launch(channel='msedge', args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        except Exception: br = pw.chromium.launch(channel='chrome', args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        pg = br.new_page(); pg.on('pageerror', lambda e: loi.append(str(e)[:300]))
        pg.set_content(html, wait_until='load', timeout=180000)
        pg.wait_for_function("document.title==='san'", timeout=90000)
        GL = pg.evaluate(DOC_JS, ten)
        L = []
        for s in a.may:
            v = [float(x) for x in s.split(',')]
            L.append(dict(x=v[0], y=v[1], z=v[2], tx=v[3], ty=v[4], tz=v[5], fov=v[6], an=[], o=0))
        anh = pg.evaluate('([L,W,H])=>chup(L,W,H)', [L, a.w, a.h]) if L else []
        br.close()
    if loi: print('lỗi trang:', loi[:3])
    for k, u in enumerate(anh):
        Image.open(io.BytesIO(base64.b64decode(u.split(',', 1)[1]))).convert('RGB').save(ra / f'ref_{k}.png')

    out = dict(o=[dx, dy, dz], khoi=[], tex={}); bc = dict(khoi=[], tex={}, thieu=[])
    from gop_luoi import gop as gop_luoi, tach_hop_xoay, khoa_gop
    cho_gop = []; hang = {}
    for x in GL: hang.setdefault(x['ten'], []).append(x)
    for b in khoi:
        t = b[9] if len(b) > 9 and isinstance(b[9], dict) else {}
        q = hang.get(b[0])   # hàng đợi theo tên: tên trùng giữ thứ tự
        g = q.pop(0) if q else None
        if g is None: bc['thieu'].append(b[0]); continue
        bac, hinh = t.get('bac'), t.get('hinh', 'hop')
        if hinh == 'hop' and bac in (None, 'sac') and not t.get('tex') and not g['map']:   # three.js có map theo vl thì giữ texture (vào lưới gộp)
            out['khoi'].append(dict(ten=b[0], loai='part', cf=[(b[2] + b[3]) / 2 + dx, (b[4] + b[5]) / 2 + dy, (b[6] + b[7]) / 2 + dz],
                                    size=[b[3] - b[2], b[5] - b[4], b[7] - b[6]], mau=b[8], vl=t.get('vl', '')))
            bc['khoi'].append(dict(ten=b[0], loai='part')); continue
        M = g['mw']   # cột chính (three.js): M[0..3] cột 0
        P, N = g['p'], g['n']; nv = len(P) // 3
        if a.gop and hinh == 'hop_xoay' and bac in (None, 'sac') and not g['map']:
            cf, r9, size = tach_hop_xoay(M, P)
            out['khoi'].append(dict(ten=b[0], loai='part', cf=[cf[0] + dx, cf[1] + dy, cf[2] + dz], r9=r9, size=size, mau=g['mau'], vl=t.get('vl', '')))
            bc['khoi'].append(dict(ten=b[0], loai='part_xoay')); continue
        W = []
        for j in range(nv):
            x, y, z = P[3 * j:3 * j + 3]
            W.append((M[0] * x + M[4] * y + M[8] * z + M[12], M[1] * x + M[5] * y + M[9] * z + M[13], M[2] * x + M[6] * y + M[10] * z + M[14]))
        lo = [min(w[k] for w in W) for k in range(3)]; hi = [max(w[k] for w in W) for k in range(3)]
        c = [(lo[k] + hi[k]) / 2 for k in range(3)]
        pl = [v for w in W for v in (w[0] - c[0], w[1] - c[1], w[2] - c[2])]
        # pháp tuyến: ma trận thế giới chỉ có quay + co đều trong canh -> dùng phần 3x3 rồi chuẩn hoá (đủ cho hop_bo/luoi)
        nl = []
        for j in range(nv):
            x, y, z = N[3 * j:3 * j + 3]
            v = (M[0] * x + M[4] * y + M[8] * z, M[1] * x + M[5] * y + M[9] * z, M[2] * x + M[6] * y + M[10] * z)
            d = max((v[0] ** 2 + v[1] ** 2 + v[2] ** 2) ** .5, 1e-9); nl += [v[0] / d, v[1] / d, v[2] / d]
        U = g['u'] or [0.0] * (2 * nv)
        rp = g['rep'] or [1, 1, 0, 0, 1]
        ul = []
        for j in range(nv):
            uu, vv = U[2 * j] * rp[0] + rp[2], U[2 * j + 1] * rp[1] + rp[3]
            ul += [uu, 1 - vv if rp[4] else vv]   # three.js flipY: v=0 ở đáy ảnh; Roblox: v=0 ở đỉnh ảnh
        I = g['i'] or list(range(nv))
        hs = hashlib.sha1()
        for arr, f in ((pl, 'f'), (nl, 'f'), (ul, 'f'), (I, 'I')): hs.update(struct.pack('<%d%s' % (len(arr), f), *arr))
        tname = None
        if g['map']:
            im = Image.open(io.BytesIO(base64.b64decode(g['map'].split(',', 1)[1]))).convert('RGBA')
            if max(im.size) > a.tex_toi_da: im = im.resize((a.tex_toi_da, a.tex_toi_da), Image.LANCZOS)
            r0, g0, b0 = (int(g['mau'][k:k + 2], 16) / 255 for k in (0, 2, 4))
            if not nhuom:
                ch = im.split(); im = Image.merge('RGBA', (ch[0].point(lambda v: round(v * r0)), ch[1].point(lambda v: round(v * g0)), ch[2].point(lambda v: round(v * b0)), ch[3]))
            raw = im.tobytes(); th = hashlib.sha1(raw).hexdigest()[:16]
            tname = (t.get('tex') or ('vl_' + t.get('vl', ''))) + '_' + th[:6]
            if tname not in out['tex']:
                out['tex'][tname] = dict(w=im.size[0], h=im.size[1], hash=th, rgba=base64.b64encode(raw).decode())
                im.save(ra / f'tex_{tname}.png'); bc['tex'][tname] = list(im.size)
        if a.gop:
            khoa = khoa_gop(tname, g['mau'], t.get('vl', ''), g['alpha'] > 0, g['hai_mat'], nhuom)
            cho_gop.append(dict(khoa=khoa, W=W, N=[tuple(nl[3 * q:3 * q + 3]) for q in range(nv)], U=[tuple(ul[2 * q:2 * q + 2]) for q in range(nv)], I=I,
                                mau=g['mau'] if (nhuom or not tname) else 'ffffff', nhuom=bool(nhuom and tname), vl=t.get('vl', ''), tex=tname, alpha=g['alpha'] > 0, hai_mat=g['hai_mat'], bac=bac))
            continue
        out['khoi'].append(dict(ten=b[0], loai='mesh', cf=[c[0] + dx, c[1] + dy, c[2] + dz], hash=hs.hexdigest()[:16], nv=nv, nt=len(I) // 3,
                                p=b64('f', pl), n=b64('f', nl), u=b64('f', ul), i=b64('I', I), mau=g['mau'], vl=t.get('vl', ''),
                                tex=tname, alpha=g['alpha'] > 0, hai_mat=g['hai_mat'], bac=bac, size=[hi[k] - lo[k] for k in range(3)]))
        bc['khoi'].append(dict(ten=b[0], loai='mesh', bac=bac, hinh=hinh, dinh=nv, tam_giac=len(I) // 3, tex=tname))
    if cho_gop:
        tt = {}
        for x in cho_gop: tt.setdefault(x['khoa'], x)
        for k, c in enumerate(gop_luoi(cho_gop)):
            x = tt[c['khoa']]
            out['khoi'].append(dict(ten='G%03d_%s' % (k, c['khoa'][:40]), loai='mesh', cf=[c['tam'][0] + dx, c['tam'][1] + dy, c['tam'][2] + dz], hash=c['hash'],
                                    nv=c['nv'], nt=c['nt'], p=b64('f', c['P']), n=b64('f', c['N']), u=b64('f', c['U']), i=b64('I', c['I']),
                                    mau=x['mau'], nhuom=x['nhuom'], vl=x['vl'], tex=x['tex'], alpha=x['alpha'], hai_mat=x['hai_mat'], bac='gop', size=c['size']))
            bc['khoi'].append(dict(ten='G%03d' % k, loai='mesh_gop', khoa=c['khoa'], dinh=c['nv'], tam_giac=c['nt']))
    (ra / 'du_lieu.json').write_text(json.dumps(out, ensure_ascii=False), encoding='utf8')
    (ra / 'bao_cao.json').write_text(json.dumps(bc, ensure_ascii=False, indent=1), encoding='utf8')
    from collections import Counter
    print('khối:', dict(Counter(x['loai'] for x in bc['khoi'])), 'tex:', len(bc['tex']), 'thiếu:', len(bc['thieu']), bc['thieu'][:5])
    print('tam giác lưới:', sum(x.get('tam_giac', 0) for x in bc['khoi']))
    print('du_lieu.json %.0f KB' % ((ra / 'du_lieu.json').stat().st_size / 1024))


if __name__ == '__main__':
    main()
