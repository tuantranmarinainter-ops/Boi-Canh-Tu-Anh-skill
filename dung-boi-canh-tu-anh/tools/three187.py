"""Nạp three r187 (ESM) vào một trang HTML tự chứa — dùng chung cho mọi trình xem 3D (skill A xem_canh.py, sau này khâu phim).
  goi(entry_js, artifact=False) -> chuỗi HTML (các <script>) chạy module `entry_js` (được import 'three' và 'three/addons/...').
  - Bản thường (bấm đúp mở file): three + addons nhúng dạng <script type="mod-src">, mồi đổi import thành blob URL (như tools/the_gioi/dung_trang.py).
  - artifact=True (claude.ai chặn module blob): importmap three@0.187 từ jsDelivr + module nhúng thẳng.
  CODE_CU: code ES5 cũ dùng biến toàn cục THREE thì bọc trong <script type="text/three-cu">; entry gọi chayCodeCu() sau khi gán window.THREE.
Vendor: biến THREE_VENDOR, hoặc <repo>/vendor/three, hoặc S:/3JS Studio/vendor/three."""
import os, pathlib, re

GOC = pathlib.Path(__file__).resolve().parents[2]
VENDOR = pathlib.Path(os.environ.get('THREE_VENDOR') or (GOC / 'vendor/three' if (GOC / 'vendor/three/three.module.js').exists() else 'S:/3JS Studio/vendor/three'))
CDN = 'https://cdn.jsdelivr.net/npm/three@0.187.0/'
IMP = re.compile(r"""(?:from\s*|import\s*\(?\s*)(['"])([^'"]+)\1""")
MOI = r"""(function(){var S={};document.querySelectorAll('script[type="mod-src"]').forEach(function(s){S[s.dataset.p]=s.textContent});var U={},D={};
function g(b,s){if(s==='three')return 'three.module.js';if(s.indexOf('three/addons/')===0)return 'addons/'+s.slice(13);if(s[0]==='.'){var p=b.split('/');p.pop();s.split('/').forEach(function(x){if(x==='.')return;if(x==='..')p.pop();else p.push(x)});return p.join('/')}return s}
function u(p){if(U[p])return U[p];D[p]=1;var m=S[p].replace(/((?:from\s*|import\s*\(?\s*))(['"])([^'"]+)\2/g,function(a,k,q,s){var r=g(p,s);return S[r]!==undefined&&(U[r]||!D[r])?k+q+u(r)+q:a});
U[p]=URL.createObjectURL(new Blob([m],{type:'text/javascript'}));return U[p]}
import(u('__vao__.js')).catch(function(e){document.body.insertAdjacentHTML('beforeend','<pre style="color:#f88;position:fixed;left:8px;bottom:8px;z-index:9">'+e+'</pre>');throw e})})();"""
# chạy lần lượt các khối code ES5 cũ sau khi đã có window.THREE (giữ thứ tự, chạy đồng bộ như <script> thường)
CHAY_CU = "window.chayCodeCu=function(){document.querySelectorAll('script[type=\"text/three-cu\"]').forEach(function(s){var e=document.createElement('script');e.textContent=s.textContent;document.body.appendChild(e)})};"
# entry chuẩn cho code ES5 cũ: THREE toàn cục + OrbitControls + hậu kỳ (bloom)
VAO_CU = """import * as T from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
window.THREE = Object.assign({}, T, { OrbitControls, EffectComposer, RenderPass, UnrealBloomPass, OutputPass });
window.chayCodeCu();
"""


def _giai(base, spec):
    if spec == 'three': return 'three.module.js'
    if spec.startswith('three/addons/'): return 'addons/' + spec[len('three/addons/'):]
    if spec.startswith('.'):
        p = base.split('/')[:-1]
        for s in spec.split('/'):
            if s == '.': continue
            if s == '..': p.pop()
            else: p.append(s)
        return '/'.join(p)
    return spec


def thu_module(entry_js):
    """entry + mọi module vendor nó kéo theo (đệ quy) -> {đường ảo: mã}."""
    if not (VENDOR / 'three.module.js').exists(): raise FileNotFoundError(f'thiếu three r187 vendor: {VENDOR}')
    ra = {}

    def doc(p, ma=None):
        if p in ra: return
        ma = ma if ma is not None else (VENDOR / p).read_text(encoding='utf8'); ra[p] = ma
        for _, spec in IMP.findall(ma): doc(_giai(p, spec))
    doc('__vao__.js', entry_js); return ra


def _js(s): return s.replace('</script', r'<\/script')


def goi(entry_js=VAO_CU, artifact=False):
    if artifact:
        import json
        im = json.dumps({'imports': {'three': CDN + 'build/three.module.js', 'three/addons/': CDN + 'examples/jsm/'}})
        return f'<script>{CHAY_CU}</script><script type="importmap">{im}</script>\n<script type="module">{_js(entry_js)}</script>'
    mods = ''.join(f'<script type="mod-src" data-p="{p}">{_js(m)}</script>\n' for p, m in thu_module(entry_js).items())
    return f'<script>{CHAY_CU}</script>{mods}<script>{MOI}</script>'


def code_cu(js):
    """bọc một khối code ES5 dùng THREE toàn cục, chạy sau khi three r187 nạp xong."""
    return f'<script type="text/three-cu">{_js(js)}</script>'
