/* hinh.js — thư viện hình chung cho mọi trình vẽ three.js (r187; chạy được cả r128 của choi_canh).
   JS thuần, THREE truyền vào từ ngoài: window.HINH_CHUNG (trang) hoặc require() (node).
     soMatTru(d, xa)                        số mặt của trụ / thanh tròn đường kính d
     soMatVong(R, day, cung, xa)            [mặt quanh ống, đoạn dọc vòng]
     vong(THREE, R, day, truc, cung, tu, xa) xuyến tâm (0,0,0); cung < 360 thì bịt hai đầu ống
     chia(dinh, mat, cap)                   Catmull-Clark cho lưới kín -> {dinh, mat}
     luoi(THREE, dinh, mat, cap, goc)       BufferGeometry đã chia, pháp tuyến mượt; goc = điểm trừ khỏi toạ độ đỉnh
   Công thức số mặt phải khớp tools/lam_mem/bac.py. */
(function (g, f) { if (typeof module === 'object' && module.exports) module.exports = f(); else g.HINH_CHUNG = f(); })(this, function () {
  var PI = Math.PI;
  function kep(x, a, b) { return Math.max(a, Math.min(b, x)); }

  function soMatTru(d, xa) { return xa ? kep(Math.round(d * 4), 10, 16) : kep(Math.round(d * 8), 24, 48); }

  function soMatVong(R, day, cung, xa) {
    // ống chia hết cho 4: có đỉnh đúng ở mép trong, mép ngoài và hai bên (lốp không hở vành)
    var ong = xa ? 8 : kep(4 * Math.round(4 + day * 4), 16, 32), tron = xa ? 24 : kep(Math.round(48 + (R + day / 2) * 24), 48, 96);
    return [ong, Math.max(4, Math.ceil(tron * Math.min(360, cung) / 360 - 1e-9))];
  }

  /* truc: 'y' = vòng nằm ngang (0° = +X, 90° = -Z) · 'x' = mặt YZ (0° = +Y, 90° = +Z) · 'z' = mặt XY (0° = +X, 90° = +Y). tu, cung: độ. */
  function vong(THREE, R, day, truc, cung, tu, xa) {
    cung = cung == null ? 360 : Math.min(360, cung); tu = (tu || 0) * PI / 180;
    var r = day / 2, s = soMatVong(R, day, cung, xa), arc = cung * PI / 180;
    var g = new THREE.TorusGeometry(R, r, s[0], s[1], arc);
    if (cung < 360) g = bitDau(THREE, g, R, r, s[0], arc);
    g.rotateZ(tu);
    if (truc === 'y') g.rotateX(-PI / 2);
    else if (truc === 'x') g.applyMatrix4(new THREE.Matrix4().makeBasis(new THREE.Vector3(0, 1, 0), new THREE.Vector3(0, 0, 1), new THREE.Vector3(1, 0, 0)));
    return g;
  }

  /* thêm hai đĩa tròn ở đầu và cuối cung (đĩa có đỉnh riêng để cạnh đầu ống sắc) */
  function bitDau(THREE, g, R, r, n, arc) {
    var p = Array.prototype.slice.call(g.attributes.position.array), nr = Array.prototype.slice.call(g.attributes.normal.array),
      uv = Array.prototype.slice.call(g.attributes.uv.array), I = Array.prototype.slice.call(g.index.array);
    [[0, -1], [arc, 1]].forEach(function (dau) {
      var a = dau[0], h = dau[1], ca = Math.cos(a), sa = Math.sin(a), t = [-sa * h, ca * h, 0], goc = p.length / 3;
      function them(x, y, z, u, v) { p.push(x, y, z); nr.push(t[0], t[1], t[2]); uv.push(u, v); }
      them(R * ca, R * sa, 0, .5, .5);
      for (var j = 0; j < n; j++) { var v = 2 * PI * j / n, q = R + r * Math.cos(v); them(q * ca, q * sa, r * Math.sin(v), .5 + .5 * Math.cos(v), .5 + .5 * Math.sin(v)); }
      for (var k = 0; k < n; k++) { var b = goc + 1 + k, c = goc + 1 + (k + 1) % n; if (h < 0) I.push(goc, b, c); else I.push(goc, c, b); }
    });
    var o = new THREE.BufferGeometry();
    o.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); o.setAttribute('normal', new THREE.Float32BufferAttribute(nr, 3));
    o.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); o.setIndex(I);
    g.dispose(); return o;
  }

  /* một nấc Catmull-Clark trên lưới kín (mỗi cạnh đúng hai mặt). Khớp _chia_mot trong dung_canh.py. */
  function chiaMot(V, F) {
    var nv = V.length, tamMat = [], canh = {}, dsCanh = [], i, j, k, c;
    function cong(a, b, h) { a[0] += b[0] * h; a[1] += b[1] * h; a[2] += b[2] * h; return a; }
    function khoa(a, b) { return a < b ? a + '_' + b : b + '_' + a; }
    for (i = 0; i < F.length; i++) {
      var m = F[i], t = [0, 0, 0];
      for (j = 0; j < m.length; j++) cong(t, V[m[j]], 1 / m.length);
      tamMat.push(t);
      for (j = 0; j < m.length; j++) {
        var a = m[j], b = m[(j + 1) % m.length]; k = khoa(a, b);
        if (!canh[k]) { canh[k] = { a: a, b: b, mat: [] }; dsCanh.push(canh[k]); }
        canh[k].mat.push(i);
      }
    }
    var Q = [], R = [], bac = [], matDinh = [];
    for (i = 0; i < nv; i++) { Q.push([0, 0, 0]); R.push([0, 0, 0]); bac.push(0); matDinh.push(0); }
    for (i = 0; i < F.length; i++) for (j = 0; j < F[i].length; j++) { cong(Q[F[i][j]], tamMat[i], 1); matDinh[F[i][j]]++; }
    var diemCanh = [];
    for (i = 0; i < dsCanh.length; i++) {
      c = dsCanh[i];
      var giua = cong(cong([0, 0, 0], V[c.a], .5), V[c.b], .5), e = [0, 0, 0];
      cong(R[c.a], giua, 1); cong(R[c.b], giua, 1); bac[c.a]++; bac[c.b]++;
      cong(e, V[c.a], .25); cong(e, V[c.b], .25); cong(e, tamMat[c.mat[0]], .25); cong(e, tamMat[c.mat[1]], .25);
      c.chi = i; diemCanh.push(e);
    }
    var ra = [];
    for (i = 0; i < nv; i++) {
      var n = bac[i], p = [0, 0, 0];
      if (!n) { ra.push(V[i]); continue; }
      cong(p, Q[i], 1 / matDinh[i] / n); cong(p, R[i], 2 / n / n); cong(p, V[i], (n - 3) / n);
      ra.push(p);
    }
    var gocTam = nv, gocCanh = nv + F.length, moi = [];
    ra = ra.concat(tamMat, diemCanh);
    for (i = 0; i < F.length; i++) {
      var f = F[i], L = f.length;
      for (j = 0; j < L; j++) moi.push([f[j], gocCanh + canh[khoa(f[j], f[(j + 1) % L])].chi, gocTam + i, gocCanh + canh[khoa(f[(j + L - 1) % L], f[j])].chi]);
    }
    return { dinh: ra, mat: moi };
  }

  function chia(dinh, mat, cap) {
    var o = { dinh: dinh, mat: mat };
    for (var i = 0; i < (cap || 0); i++) o = chiaMot(o.dinh, o.mat);
    return o;
  }

  function luoi(THREE, dinh, mat, cap, goc) {
    var o = chia(dinh, mat, cap == null ? 2 : cap), G = goc || [0, 0, 0], p = [], I = [], i, j;
    for (i = 0; i < o.dinh.length; i++) p.push(o.dinh[i][0] - G[0], o.dinh[i][1] - G[1], o.dinh[i][2] - G[2]);
    for (i = 0; i < o.mat.length; i++) { var m = o.mat[i]; for (j = 1; j < m.length - 1; j++) I.push(m[0], m[j], m[j + 1]); }
    var g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setIndex(I); g.computeVertexNormals();
    return g;
  }

  return { soMatTru: soMatTru, soMatVong: soMatVong, vong: vong, chia: chia, luoi: luoi };
});
