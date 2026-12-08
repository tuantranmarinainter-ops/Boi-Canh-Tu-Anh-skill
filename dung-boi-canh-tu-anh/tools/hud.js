/* HUD chung cho trang xem 3D: skill A (tools/boi_canh/xem_canh.py) và skill B (tools/the_gioi/may.js).
   Script thường (không module), nhúng TRƯỚC code trang. Tạo bảng điều khiển một kiểu cho cả hai:
   - PC: bảng bên phải, hàng thẻ ở đầu (Máy · Hiển thị · Môi trường · Hậu kỳ · Độ mềm · Lưu & xuất), chân bảng có số liệu.
   - Điện thoại (≤700px hoặc màn cảm ứng thấp): bảng trượt từ đáy, nút ☰ tròn ở góc phải dưới, nút ≥44px.
   - Phím H hoặc nút 👁 ẩn/hiện toàn bộ giao diện; nút — thu gọn bảng chỉ còn thanh đầu.
   Dùng:
     var hud = HUD.tao({ten:'Lớp học', goiY:'kéo trái: xoay …'});
     hud.nhom('may').innerHTML = '…';        // thẻ chuẩn: may, hien, moi, hau, mem, muot, xuat (id khác: hud.nhom(id, nhan, icon))
     hud.nhan('Đang xem góc K01'); hud.thongKe('60 fps · 12k tam giác'); hud.dongDT();
   Mưa/tuyết: HUD.thoiTiet({scene:S, cam:()=>cam}) sau khi dựng cảnh (thêm 7 cấp vào thẻ Môi trường).
   Bắt sự kiện: hud.P là gốc #bang chứa mọi thẻ, trang cứ addEventListener('click'/'input') lên đó như cũ.
   Id dùng nội bộ đều có tiền tố hud- (trừ #bang, #n, #dang, #mo_bang giữ cho bài kiểm cũ). */
(function () {
  if (window.HUD && window.HUD.P) return;
  var CHUAN = { may: ['Máy', '🎥'], hien: ['Hiển thị', '👁'], moi: ['Môi trường', '☀'], hau: ['Hậu kỳ', '🎨'], mem: ['Độ mềm', '◐'], muot: ['Làm mượt', '✨'], xuat: ['Lưu & xuất', '💾'] };
  var THU_TU = ['may', 'hien', 'moi', 'hau', 'mem', 'muot', 'xuat'];
  var NHAN = '#7cc4ff';
  var CSS = [
    'html,body{margin:0;height:100%;overflow:hidden;background:#0d0f12;color:#ddd;font:13px system-ui,sans-serif;color-scheme:dark}',
    '#n{position:fixed;left:10px;top:8px;z-index:4;background:#0b0d10d9;border:1px solid #2a2f36;padding:6px 10px;border-radius:8px;pointer-events:none;max-width:min(60vw,560px)}',
    '#n b{color:#fff}#dang{color:' + NHAN + ';margin-left:6px}#n .goiy{display:block;color:#9aa4b0;font-size:12px;margin-top:2px}',
    '#bang{position:fixed;right:8px;top:8px;z-index:5;display:flex;flex-direction:column;width:300px;max-height:calc(100% - 16px);background:#0b0d10ee;border:1px solid #2a2f36;border-radius:10px;box-sizing:border-box;box-shadow:0 6px 24px #0008}',
    '#bang .hud-dau{display:flex;align-items:center;gap:6px;padding:6px 8px 4px 12px;border-bottom:1px solid #20252c}',
    '#bang .hud-dau b{flex:1;font-size:13px;color:#cfd8e3;font-weight:600}',
    '#bang .hud-dau button{width:30px;height:30px;padding:0;font-size:14px;background:transparent;border-color:transparent}',
    '#bang .hud-dau button:hover{background:#232b36}',
    '#bang .hud-the{display:flex;gap:4px;padding:6px 8px;overflow-x:auto;scrollbar-width:none;border-bottom:1px solid #20252c}#bang .hud-the::-webkit-scrollbar{display:none}',
    '#bang .hud-the button{flex:1 1 0;display:flex;flex-direction:column;align-items:center;gap:1px;min-width:0;padding:4px 2px;white-space:normal;line-height:1.1;text-align:center;letter-spacing:-.2px;background:transparent;border:1px solid transparent;color:#9aa6b4;font-size:10.5px}',
    '#bang .hud-the button i{font-style:normal;font-size:16px;line-height:18px}',
    '#bang .hud-the button.on{background:#1b2b3b;border-color:' + NHAN + ';color:#fff}',
    '#bang .hud-dau,#bang .hud-the,#bang .hud-chan{flex-shrink:0}',
    '#bang .hud-than{flex:1 1 auto;min-height:0;overflow:auto;padding:4px 12px 8px}',
    '#bang .hud-nhom{display:none}#bang .hud-nhom.on,body.hud-het #bang .hud-nhom{display:block}',
    'body.hud-het #bang .hud-nhom::before{content:attr(data-nhan);display:block;margin:10px 0 2px;color:' + NHAN + ';font-weight:700}',
    '#bang .hud-chan{padding:5px 12px;border-top:1px solid #20252c;font-size:12px;color:#9aa4b0;min-height:14px}#bang .hud-chan:empty{display:none}',
    '#bang.thu{width:auto}#bang.thu .hud-the,#bang.thu .hud-than,#bang.thu .hud-chan{display:none}#bang.thu .hud-dau{border:0}',
    '#bang .nh{margin:10px 0 4px;color:#8fb3d9;font-size:12px;font-weight:600}#bang .nh:first-child{margin-top:4px}',
    '#bang .hang{display:flex;flex-wrap:wrap;gap:4px;margin:4px 0;align-items:center}',
    '#bang button,#bang select,#bang textarea{background:#1d242e;color:#e6e9ee;border:1px solid #364152;border-radius:6px;padding:5px 8px;font:12px system-ui;cursor:pointer;touch-action:manipulation;box-sizing:border-box}',
    '#bang select,#bang textarea{max-width:100%}#bang textarea{width:100%;cursor:text}',
    '#bang button:hover{background:#2a3442}',
    '#bang button.on,#bang button.bat{background:#1b2b3b;border-color:' + NHAN + ';color:#fff}',
    '#bang button.tat{background:#141619;color:#6c737c;text-decoration:line-through;border-color:#2a2f36}',
    '#bang button.phu{border-color:#8a6a3a;color:#f0d8b0}',
    '#bang label{font-size:12px;color:#b9c2cd}#bang input[type=range]{flex:1;min-width:110px;accent-color:' + NHAN + '}',
    '#bang .so{color:#fc6;min-width:38px;display:inline-block;text-align:right;font-variant-numeric:tabular-nums}',
    '#bang details{margin:2px 0}#bang summary{cursor:pointer;padding:4px 0;color:#cfd8e3}',
    '#bang .ghi{font-size:11px;color:#7d8794}',
    'body.sach #bang,body.sach #n{display:none}',
    '#mo_bang{display:none;position:fixed;right:10px;bottom:calc(10px + env(safe-area-inset-bottom));z-index:6;width:52px;height:52px;border-radius:26px;font-size:22px;background:#1d242ef0;color:#eee;border:1px solid #364152;padding:0;cursor:pointer}',
    '@media (max-width:700px),(pointer:coarse) and (max-height:500px){',
    ' #mo_bang{display:block}body.sach #mo_bang{opacity:.5}',
    ' #n{font-size:12px;max-width:calc(100% - 20px);top:calc(6px + env(safe-area-inset-top));left:6px;padding:4px 8px}#n .goiy{display:none}',
    ' #bang{left:0;right:0;top:auto;bottom:0;width:auto;max-height:55%;border-radius:14px 14px 0 0;padding-bottom:calc(66px + env(safe-area-inset-bottom));font-size:14px;transform:translateY(105%);transition:transform .2s}',
    ' body.mo #bang{transform:none}#bang .hud-dau .hud-thu{display:none}',
    ' #bang .hud-dau button{width:44px;height:44px;font-size:18px}',
    ' #bang .hud-the button{min-height:48px;min-width:0;font-size:11px}',
    ' #bang button,#bang select{min-height:44px;padding:6px 12px;font-size:14px}#bang label{font-size:14px}#bang .nh{font-size:14px;margin:12px 0 4px}',
    ' #bang .hud-chan{font-size:13px}#bang input[type=range]{min-width:140px;height:44px}#bang summary{min-height:40px;line-height:40px;font-size:14px}',
    '}'
  ].join('\n');

  function tao(o) {
    o = o || {};
    if (window.HUD && window.HUD.P) return window.HUD;
    var st = document.createElement('style'); st.id = 'hud-css'; st.textContent = CSS; document.head.appendChild(st);
    var n = document.getElementById('n') || document.body.appendChild(document.createElement('div')); n.id = 'n';
    n.innerHTML = '<b></b><span id="dang"></span>' + (o.goiY ? '<span class="goiy"></span>' : '');
    n.querySelector('b').textContent = o.ten || ''; if (o.goiY) n.querySelector('.goiy').textContent = o.goiY;
    var P = document.getElementById('bang') || document.body.appendChild(document.createElement('div')); P.id = 'bang'; P.innerHTML = '';
    P.innerHTML = '<div class="hud-dau"><b>Điều khiển</b><button class="hud-thu" title="Thu gọn / mở bảng">—</button><button class="hud-an" title="Ẩn giao diện (phím H)">👁</button><button class="hud-dong" title="Đóng" hidden>✕</button></div>'
      + '<div class="hud-the" role="tablist"></div><div class="hud-than"></div><div class="hud-chan" id="hud-tk"></div>';
    var THE = P.querySelector('.hud-the'), THAN = P.querySelector('.hud-than'), CHAN = P.querySelector('.hud-chan');
    var fab = document.getElementById('mo_bang') || document.body.appendChild(document.createElement('button'));
    fab.id = 'mo_bang'; fab.textContent = '☰'; fab.title = 'Mở/đóng bảng điều khiển';
    var KHOA = 'hud_the_' + (o.khoa || location.pathname), NHOM = {}, CUR = null;
    function laDT() { return getComputedStyle(fab).display !== 'none'; }
    function moDT(b) { document.body.classList.remove('sach'); document.body.classList.toggle('mo', b); fab.textContent = b ? '✕' : '☰'; }
    function chon(id) {
      if (!NHOM[id]) return false; CUR = id;
      for (var k in NHOM) { NHOM[k].el.classList.toggle('on', k === id); NHOM[k].nut.classList.toggle('on', k === id); NHOM[k].nut.setAttribute('aria-selected', k === id); }
      try { localStorage.setItem(KHOA, id); } catch (e) {}
      THAN.scrollTop = 0; return true;
    }
    function nhom(id, nhan, icon) {
      if (NHOM[id]) return NHOM[id].el;
      var c = CHUAN[id] || [nhan || id, icon || '•']; nhan = nhan || c[0]; icon = icon || c[1];
      var el = document.createElement('div'); el.className = 'hud-nhom'; el.dataset.nhom = id; el.dataset.nhan = nhan;
      var nut = document.createElement('button'); nut.setAttribute('role', 'tab'); nut.dataset.hudThe = id; nut.innerHTML = '<i></i><span></span>';
      nut.querySelector('i').textContent = icon; nut.querySelector('span').textContent = nhan;
      // giữ thứ tự chuẩn dù trang tạo thẻ theo thứ tự nào
      var vt = THU_TU.indexOf(id), sau = null, ds = THE.children;
      if (vt >= 0) for (var i = 0; i < ds.length; i++) { var v2 = THU_TU.indexOf(ds[i].dataset.hudThe); if (v2 < 0 || v2 > vt) { sau = ds[i].dataset.hudThe; break; } }
      if (sau) { THE.insertBefore(nut, NHOM[sau].nut); THAN.insertBefore(el, NHOM[sau].el); } else { THE.appendChild(nut); THAN.appendChild(el); }
      NHOM[id] = { el: el, nut: nut };
      var nho = null; try { nho = localStorage.getItem(KHOA); } catch (e) {}
      if (!CUR || nho === id || (nho == null && vt >= 0 && THU_TU.indexOf(CUR) > vt)) chon(id);
      return el;
    }
    THE.addEventListener('click', function (e) { var b = e.target.closest('[data-hud-the]'); if (b) chon(b.dataset.hudThe); });
    P.querySelector('.hud-thu').addEventListener('click', function () { P.classList.toggle('thu'); this.textContent = P.classList.contains('thu') ? '▢' : '—'; });
    P.querySelector('.hud-an').addEventListener('click', function () { document.body.classList.add('sach'); });
    fab.addEventListener('click', function () { moDT(!document.body.classList.contains('mo')); });
    addEventListener('keydown', function (e) {
      var t = e.target.tagName; if (t === 'INPUT' || t === 'SELECT' || t === 'TEXTAREA') return;
      if (e.key === 'h' || e.key === 'H') document.body.classList.toggle('sach');
    });
    var api = {
      P: P, nhom: nhom, chon: chon, laDT: laDT,
      dang: function () { return CUR; },
      nhan: function (t) { var d = document.getElementById('dang'); if (d) d.textContent = t ? '· ' + t : ''; },
      thongKe: function (t) { CHAN.textContent = t || ''; },
      dongDT: function () { if (laDT()) moDT(false); },
      hienHet: function (b) { document.body.classList.toggle('hud-het', b !== false); }
    };
    window.HUD = Object.assign(window.HUD || {}, api);
    return window.HUD;
  }
  /* Thời tiết dùng chung (nguồn: tools/the_gioi/may.js — 7 cấp TT, MUC [phát hạt, gió, giảm tầm nhìn, đích ướt, đích tuyết]).
     HUD.thoiTiet({scene:S, cam:()=>camera, THREE?, kho?:[x0,x1,y0,y1,z0,z1], khoBat?:bool}) → thêm nút 7 cấp vào thẻ Môi trường.
     Hạt tính hết trong vertex shader (CPU chỉ gán uniform); mưa = vệt, tuyết = chấm mềm; điện thoại ít hạt hơn.
     "Trong nhà khô": hạt và ướt/tuyết bám bị loại trong hộp kho (mặc định hộp bao cảnh) → chỉ thấy mưa qua cửa sổ. */
  var TT = [['quang', 'Quang'], ['mua_1', 'Mưa nhẹ'], ['mua_2', 'Mưa vừa'], ['mua_3', 'Mưa lớn'], ['tuyet_1', 'Tuyết nhẹ'], ['tuyet_2', 'Tuyết vừa'], ['tuyet_3', 'Tuyết dày']];
  var MUC = { quang: [0, .1, 0, 0, 0], mua_1: [.25, .3, .1, .5, 0], mua_2: [.55, .5, .25, .8, 0], mua_3: [1, .9, .45, 1, 0], tuyet_1: [.25, .2, .1, 0, .35], tuyet_2: [.55, .4, .25, 0, .7], tuyet_3: [1, .7, .45, 0, 1] };
  function thoiTiet(o) {
    var T = o.THREE || window.THREE, S = o.scene, H = window.HUD; if (!T || !S || !H || !H.nhom) return null;
    var camF = typeof o.cam === 'function' ? o.cam : function () { return o.cam; };
    var bb = new T.Box3(); S.traverse(function (m) { if (m.isMesh && m.visible) bb.expandByObject(m); });
    if (bb.isEmpty()) bb.set(new T.Vector3(-1, 0, -1), new T.Vector3(1, 2, 1));
    var k = o.kho || [bb.min.x, bb.max.x, bb.min.y, bb.max.y, bb.min.z, bb.max.z];
    var sz = bb.getSize(new T.Vector3()), L = Math.max(sz.x, sz.y, sz.z, 2);
    var dt = matchMedia('(pointer:coarse)').matches || innerWidth <= 700, NM = dt ? 6000 : 20000, NT = dt ? 8000 : 30000;
    var hb = Math.max(L * 1.6, 8), tl = Math.max(L / 12, .25);   // hộp hạt bám máy; tỉ lệ tốc độ/cỡ theo cỡ cảnh (vật đơn 1 m ≠ phố 300 m)
    var U = { uT: { value: 0 }, uC: { value: new T.Vector3() }, uHB: { value: new T.Vector3(hb, hb * .7, hb) }, uGx: { value: 0 }, uH: { value: 720 }, uTL: { value: tl },
      uK0: { value: new T.Vector3(k[0], k[2], k[4]) }, uK1: { value: new T.Vector3(k[1], k[3], k[5]) }, uKho: { value: o.khoBat ? 1 : 0 }, uUot: { value: 0 }, uTuyet: { value: 0 } };
    var VS = 'uniform float uT,uGx,uH,uTL,uKho,uTuyetHat;uniform vec3 uC,uHB,uK0,uK1;attribute vec4 aSeed;varying float vA;\n'
      + 'void main(){bool tuyet=uTuyetHat>.5;float sp=tuyet?(1.2+aSeed.x)*uTL:(7.+aSeed.x*3.)*uTL*2.;vec3 v=vec3(uGx*uTL*(tuyet?.6:2.),-sp,0.);vec3 o=uC-uHB*.5;'
      + 'vec3 p=o+mod(aSeed.xyz*uHB+v*uT-o,uHB);if(tuyet){p.x+=sin(uT*.8+aSeed.w*40.)*.3*uTL;p.z+=cos(uT*.6+aSeed.w*27.)*.3*uTL;}'
      + 'vec3 q=(p-uC)/uHB;float fe=smoothstep(0.,.1,min(.5-abs(q.x),min(.5-abs(q.y),.5-abs(q.z))));'
      + 'float tr=uKho*step(uK0.x,p.x)*step(p.x,uK1.x)*step(uK0.y,p.y)*step(p.y,uK1.y)*step(uK0.z,p.z)*step(p.z,uK1.z);'
      + 'vec4 mv=viewMatrix*vec4(p,1.);vA=fe*(1.-tr)*smoothstep(.05*uTL,.6*uTL,-mv.z);gl_Position=projectionMatrix*mv;'
      + 'gl_PointSize=clamp((tuyet?.06:.5)*uTL*uH*projectionMatrix[1][1]*.5/max(-mv.z,.01),1.,tuyet?24.:48.);}';
    var FS = 'uniform vec3 uCol;uniform float uOp,uTuyetHat;varying float vA;void main(){vec2 c=gl_PointCoord-.5;float a;'
      + 'if(uTuyetHat>.5)a=smoothstep(.5,.1,length(c));else a=smoothstep(.06,0.,abs(c.x))*(.4+.6*(.5-c.y));'
      + 'a*=uOp*vA;if(a<.01)discard;gl_FragColor=vec4(uCol,a);}';
    function lop(n, tuyet, mau, op) {
      var g = new T.BufferGeometry(), sd = new Float32Array(n * 4); for (var i = 0; i < sd.length; i++) sd[i] = Math.random();
      g.setAttribute('position', new T.BufferAttribute(new Float32Array(n * 3), 3)); g.setAttribute('aSeed', new T.BufferAttribute(sd, 4)); g.setDrawRange(0, 0);
      var u = Object.assign({}, U, { uTuyetHat: { value: tuyet ? 1 : 0 }, uCol: { value: new T.Color(mau) }, uOp: { value: op } });
      var m = new T.Points(g, new T.ShaderMaterial({ vertexShader: VS, fragmentShader: FS, uniforms: u, transparent: true, depthWrite: false }));
      m.frustumCulled = false; m.visible = false; m.name = 'hud-thoi-tiet'; m.userData.boQua = 1;
      m.onBeforeRender = function (r) { var rt = r.getRenderTarget(); U.uH.value = rt ? rt.height : r.getDrawingBufferSize(new T.Vector2()).y; };
      S.add(m); return m;
    }
    var mua = lop(NM, false, 0xc4d6ea, .55), tuyet = lop(NT, true, 0xf4f8ff, .9);
    // ướt / tuyết bám: chèn vào vật liệu chuẩn khi lần đầu đổi khỏi Quang (đỡ biên dịch lại nếu không dùng)
    var daChen = false;
    function chen() {
      if (daChen) return; daChen = true;
      S.traverse(function (m) {
        if (!m.isMesh || m.userData.boQua) return;
        [].concat(m.material).forEach(function (mt) {
          if (!mt || !(mt.isMeshStandardMaterial || mt.isMeshLambertMaterial || mt.isMeshPhongMaterial) || mt.userData.hudTT) return;
          mt.userData.hudTT = 1; var cu = mt.onBeforeCompile;
          mt.onBeforeCompile = function (sh, r) {
            if (cu) cu.call(this, sh, r);
            sh.uniforms.uUot = U.uUot; sh.uniforms.uTuyet = U.uTuyet; sh.uniforms.uK0 = U.uK0; sh.uniforms.uK1 = U.uK1; sh.uniforms.uKho = U.uKho;
            sh.vertexShader = 'varying vec3 hWP,hWN;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nhWP=(modelMatrix*vec4(transformed,1.)).xyz;hWN=normalize(mat3(modelMatrix)*objectNormal);');
            sh.fragmentShader = 'uniform float uUot,uTuyet,uKho;uniform vec3 uK0,uK1;varying vec3 hWP,hWN;\n' + sh.fragmentShader.replace('#include <color_fragment>',
              '#include <color_fragment>\n{vec3 e=vec3(.02);float tr=uKho*step(uK0.x-e.x,hWP.x)*step(hWP.x,uK1.x+e.x)*step(uK0.y-e.y,hWP.y)*step(hWP.y,uK1.y+e.y)*step(uK0.z-e.z,hWP.z)*step(hWP.z,uK1.z+e.z);'
              + 'float len=smoothstep(.55,.85,hWN.y)*(1.-tr);diffuseColor.rgb*=mix(1.,.55,uUot*(1.-tr)*(len>0.?1.:.5));'
              + 'float sn=fract(sin(dot(floor(hWP.xz*14.),vec2(12.9898,78.233)))*43758.5453);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.95,.97,1.),clamp(uTuyet*1.6,0.,1.)*len*smoothstep(.15,.6,sn*.5+uTuyet));}');
          };
          var ck = mt.customProgramCacheKey; mt.customProgramCacheKey = function () { return (ck ? ck.call(this) : '') + '|hudTT'; };
          mt.needsUpdate = true;
        });
      });
    }
    var cur = 'quang', t0 = performance.now(), last = t0, ma = mua.material.uniforms, mt2 = tuyet.material.uniforms;
    function dat(id) {
      cur = MUC[id] ? id : 'quang'; var m = MUC[cur], la = cur.indexOf('tuyet') === 0;
      if (cur !== 'quang') chen();
      mua.visible = !la && m[0] > 0; tuyet.visible = la && m[0] > 0;
      mua.geometry.setDrawRange(0, Math.round(NM * m[0])); tuyet.geometry.setDrawRange(0, Math.round(NT * m[0]));
      U.uGx.value = m[1] * 3;
      var ns = H.P.querySelectorAll('[data-hud-tt]'); for (var i = 0; i < ns.length; i++) ns[i].classList.toggle('on', ns[i].dataset.hudTt === cur);
    }
    (function tick(now) {
      var d = Math.min((now - last) / 1000, .1); last = now; U.uT.value = (now - t0) / 1000;
      var c = camF(); if (c) U.uC.value.copy(c.position);
      var m = MUC[cur]; U.uUot.value += Math.max(-d * .05, Math.min(d * .08, m[3] - U.uUot.value)); U.uTuyet.value += Math.max(-d * .03, Math.min(d * .04, m[4] - U.uTuyet.value));
      requestAnimationFrame(tick);
    })(t0);
    var el = H.nhom('moi'), box = document.createElement('div');
    box.innerHTML = '<div class="nh">Thời tiết</div><div class="hang">' + TT.map(function (t) { return '<button data-hud-tt="' + t[0] + '">' + t[1] + '</button>'; }).join('') + '</div>'
      + '<div class="hang"><label><input type="checkbox" data-hud-kho' + (o.khoBat ? ' checked' : '') + '> Trong nhà khô (chỉ mưa/tuyết ngoài phòng)</label></div>';
    el.appendChild(box);
    box.addEventListener('click', function (e) { var b = e.target.closest('[data-hud-tt]'); if (b) dat(b.dataset.hudTt); });
    box.querySelector('[data-hud-kho]').addEventListener('change', function () { U.uKho.value = this.checked ? 1 : 0; });
    dat(o.thoiTiet || 'quang');
    var api = { dat: dat, dang: function () { return cur; }, U: U, TT: TT, MUC: MUC };
    H.tt = api; return api;
  }
  window.HUD = { tao: tao, CHUAN: CHUAN, thoiTiet: function (o) { return thoiTiet(o); } };
})();
