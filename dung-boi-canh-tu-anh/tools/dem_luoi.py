"""Đếm tam giác của một trang three.js (xem_canh.py --html) theo nhóm tên + loại hình, in nhóm tốn nhất và tổng.
Dùng: python -X utf8 .claude/skills/dung-boi-canh-tu-anh/tools/dem_luoi.py <trang.html> [số dòng=30] [--ngan <tổng tối đa>]
Chạy từ gốc repo. Có tools/phim/three_r187.py thì chặn mạng, nạp three r187 vendor; không có thì trang tự nạp (bản thường nhúng sẵn three). Mã thoát 1 khi tổng vượt --ngan."""
import sys, pathlib; sys.path.insert(0, 'tools/phim')
try: import three_r187 as T3
except ImportError: T3 = None
from playwright.sync_api import sync_playwright
a = [x for x in sys.argv[1:] if not x.startswith('--')]; ngan = int(sys.argv[sys.argv.index('--ngan') + 1]) if '--ngan' in sys.argv else 0
if ngan: a = [x for x in a if x != str(ngan)]
f = pathlib.Path(a[0]).resolve().as_uri(); n = int(a[1]) if len(a) > 1 else 30
JS = r'''()=>{const R={};let T=0;window.S.traverse(o=>{if(!o.isMesh||!o.visible)return;const g=o.geometry,t=g.index?g.index.count/3:g.attributes.position.count/3;T+=t;
const ten=String((o.userData&&(o.userData.ten||o.userData.k&&o.userData.k[0]))||o.name);const k=ten.replace(/\d+/g,'#').split('-').slice(0,2).join('-')+' | '+g.type;R[k]=R[k]||[0,0];R[k][0]+=t;R[k][1]++});return {R,T}}'''
with sync_playwright() as pw:
    br = pw.chromium.launch(channel='chrome', args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = br.new_page(); T3 and T3.route(pg); pg.goto(f); pg.wait_for_timeout(9000); r = pg.evaluate(JS); br.close()
for k, v in sorted(r['R'].items(), key=lambda x: -x[1][0])[:n]: print(f'{v[0]:>7} {v[1]:>4}  {round(v[0] / v[1]):>5}/khối  {k}')
print('TỔNG', r['T']); sys.exit(1 if ngan and r['T'] > ngan else 0)
