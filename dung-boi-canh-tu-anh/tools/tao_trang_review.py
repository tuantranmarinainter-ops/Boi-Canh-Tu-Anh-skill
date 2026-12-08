"""Sinh trang review (artifact claude.ai) cho một bối cảnh dựng bằng skill, cùng kiểu trang Tiệm len.

    python -I -X utf8 tao_trang_review.py <canh.json> <KHOÁ> <thư mục ra> --du-lieu review.json [--kiem] [--kpi-tu-dong]

Máy tự làm: xem3d.html (three r187 từ CDN, HUD đủ thẻ, nút Vật liệu Mới/Cũ), tex_mau.js (bộ vẽ texture để vẽ ô mẫu),
thẻ Texture (đếm khối theo vl, màu mẫu = trung vị màu khối), chép + nén ảnh sang anh/*.webp, ẩn thẻ không có dữ liệu.
Claude điền review.json (mọi khoá đều tuỳ chọn):
  tieu_de_tab, tieu_de (kết luận chính), phu_de, cach_doc,
  kpi [[tên, số, ghi]], thanh1 {tieu_de, ds [[tên, điểm]]}, thanh2 {tieu_de, ds [[tên, chữ, điểm]]},
  xem3d {tieu_de, cach_doc}, vat_don {tieu_de, cach_doc, anh [[ảnh, tên, ghi]]}, phong {... như vat_don},
  mon [[mã, tên, ảnh, ghi]] (thẻ Sửa đồ: tick + ghi chú lưu trên máy người xem, bấm chép dán vào chat), khoa_luu,
  texture {tieu_de, cach_doc, can [[ảnh cận cũ|mới, tên]], ten {vl: tên}, ghi {vl: ghi}}, thieu [chuỗi], cach_sua.
Đường dẫn ảnh tính từ thư mục chứa review.json. --kiem: chạy cổng kiểm của skill tao-artifact (PC 1440 + điện thoại 390) nếu có.
Đăng: Artifact publish index.html, files = xem3d.html, tex_mau.js, anh/*.
"""
import argparse, json, pathlib, re, shutil, statistics, subprocess, sys

DAY = pathlib.Path(__file__).resolve().parent
KHUON = next(d / 'mau_review' / 'index.html' for d in (DAY, DAY.parent) if (d / 'mau_review').is_dir())   # nguon: tools/boi_canh/mau_review; ban cai: <skill>/mau_review
TEN_VL = {'go': 'Gỗ (đồ gỗ)', 'van_go': 'Ván gỗ (tường, sàn)', 'da': 'Đá', 'kim_loai': 'Kim loại', 'nhua': 'Nhựa', 'dat': 'Đất',
          'vai': 'Len đan / vải', 'tho_cam': 'Thổ cẩm', 'tua': 'Tua (trong suốt)'}
VL_CO = ['go', 'van_go', 'da', 'kim_loai', 'nhua', 'dat', 'vai']   # khớp bảng VLT trong xem_canh.py


def _xc():
    sys.path.insert(0, str(DAY)); import xem_canh; return xem_canh


def tex_mau_js(xc):
    """Cắt bộ vẽ texture (hs…texVL + TT) ra khỏi JS của xem_canh để trang vẽ ô mẫu mà không cần three."""
    J = xc.JS; a = J.index('function hs('); b = J.index('\n', J.index('function texVL(')); c = J.index('var TT={'); e = J.index('function tex(n)')
    return ('// Sinh từ xem_canh.py (bộ vẽ texture theo vl) để vẽ ô mẫu trên trang.\n'
            'var C={},TC={},THREE={RepeatWrapping:1000,CanvasTexture:function(c){this.image=c}};\n' + J[a:b] + '\n' + J[c:e] + '\n')


def mau_texture(c, R):
    dem, mau = {}, {}
    for b in c.get('khoi', []):
        t = b[9] if len(b) > 9 and isinstance(b[9], dict) else {}
        vl = t.get('vl')
        if t.get('tex') or t.get('sang') or t.get('trong') or vl not in VL_CO: continue
        dem[vl] = dem.get(vl, 0) + 1; mau.setdefault(vl, []).append(str(b[8]))
    T = R.get('texture') or {}; ten = {**TEN_VL, **(T.get('ten') or {})}; ghi = T.get('ghi') or {}
    ra = []
    for vl in VL_CO:
        if vl not in dem: continue
        rgb = [statistics.median(int(h[i:i + 2], 16) for h in mau[vl] if len(h) == 6) for i in (0, 2, 4)]
        ra.append([vl, ten[vl], '%02x%02x%02x' % tuple(int(v) for v in rgb), ghi.get(vl, f'{dem[vl]} khối')])
    tt = {str(d.get('nguon', ''))[3:] for d in (c.get('tex') or {}).values() if str(d.get('nguon', '')).startswith('tt:')}
    for k in ('tho_cam', 'tua'):
        if k in tt: ra.append([k, ten[k], None, ghi.get(k, 'texture riêng')])
    return ra


def chep_anh(p, goc, ra, da):
    """Ảnh bất kỳ → ra/anh/<tên>.webp (nén 82). Trả đường tương đối dùng trong trang."""
    if not p: return p
    f = pathlib.Path(p); f = f if f.is_absolute() else goc / f
    if not f.exists(): print('  ⚠ thiếu ảnh', p); return p
    ten = f.stem; i = 2
    while ten in da and da[ten] != f: ten = f'{f.stem}_{i}'; i += 1
    da[ten] = f; dich = ra / 'anh' / f'{ten}.webp'; dich.parent.mkdir(parents=True, exist_ok=True)
    if f.resolve() != dich.resolve():
        from PIL import Image
        im = Image.open(f); im = im.convert('RGBA' if im.mode in ('RGBA', 'LA', 'P') else 'RGB')
        if im.width > 1800: im = im.resize((1800, round(im.height * 1800 / im.width)))
        im.save(dich, quality=82)
    return f'anh/{ten}.webp'


def main():
    a = argparse.ArgumentParser(); a.add_argument('canh'); a.add_argument('khoa'); a.add_argument('ra')
    a.add_argument('--du-lieu', required=True); a.add_argument('--kiem', action='store_true')
    a.add_argument('--kpi-tu-dong', action='store_true', help='thêm ô KPI "Cả cảnh: khối" đếm từ canh.json')
    g = a.parse_args(); ra = pathlib.Path(g.ra); ra.mkdir(parents=True, exist_ok=True)
    c = json.loads(pathlib.Path(g.canh).read_text(encoding='utf8'))[g.khoa]
    rj = pathlib.Path(g.du_lieu); R = json.loads(rj.read_text(encoding='utf8')); goc = rj.parent; da = {}
    for k in ('vat_don', 'phong'):
        for r in (R.get(k) or {}).get('anh', []): r[0] = chep_anh(r[0], goc, ra, da)
    for r in R.get('mon', []): r[2] = chep_anh(r[2], goc, ra, da)
    T = R.setdefault('texture', {})
    for r in T.get('can', []): r[0] = chep_anh(r[0], goc, ra, da)
    T['mau'] = mau_texture(c, R)
    if g.kpi_tu_dong: R.setdefault('kpi', []).append(['Cả cảnh: khối', f"{len(c.get('khoi', [])):,}".replace(',', ' '), g.khoa])
    xc = _xc()
    (ra / 'xem3d.html').write_text(xc.trang_html(c, 'ngay', artifact=True), encoding='utf8')
    (ra / 'tex_mau.js').write_text(tex_mau_js(xc), encoding='utf8')
    du = json.dumps(R, ensure_ascii=False).replace('</', '<\\/')
    h = KHUON.read_text(encoding='utf8').replace('__TITLE__', R.get('tieu_de_tab') or f'Review {g.khoa}').replace('__DU_LIEU__', du)
    (ra / 'index.html').write_text(h, encoding='utf8')
    print('trang', ra / 'index.html', '·', len(T['mau']), 'ô texture ·', len(da), 'ảnh')
    if g.kiem:
        k = DAY.parents[1] / 'tao-artifact' / 'scripts' / 'kiem_artifact.py'
        if not k.exists(): print('  (không thấy skill tao-artifact, bỏ cổng kiểm)'); return
        r = subprocess.run([sys.executable, '-I', '-X', 'utf8', str(k), str(ra / 'index.html'), '--ra', str(ra / '_kiem')], capture_output=True, text=True, encoding='utf8')
        print((r.stdout or r.stderr).strip().splitlines()[-1]); sys.exit(r.returncode)


if __name__ == '__main__':
    main()
