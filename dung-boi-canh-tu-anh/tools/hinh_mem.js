/* hinh_mem.js — bộ dựng hình làm mềm dùng chung (skill A three.js r128, skill B kit_dx.js r187).
   Thuần JS, không phụ thuộc THREE. Mọi hàm trả {p: Float32Array (x,y,z), i: Uint32Array (chỉ số tam giác)}.
   UMD: module.exports khi có, ngược lại window.HINH_MEM / globalThis.HINH_MEM. */
(function (goc, tao) {
  var M = tao();
  if (typeof module === 'object' && module.exports) module.exports = M;
  goc.HINH_MEM = M;
})(typeof globalThis !== 'undefined' ? globalThis : (typeof window !== 'undefined' ? window : this), function () {
  'use strict';
  var PI = Math.PI, sin = Math.sin, cos = Math.cos, sqrt = Math.sqrt;

  /* ---------- bộ góp ---------- */
  function Luoi() { this.v = []; this.t = []; this.n = []; this.fn = null; this.c = [0, 0, 0]; }
  Luoi.prototype = {
    vt: function (x, y, z, nx, ny, nz) {   // pháp tuyến: truyền tay, hoặc this.fn(x,y,z) giải tích, hoặc để 0 (dap tự tính sau)
      var q = nx !== undefined ? [nx, ny, nz] : this.fn ? this.fn(x, y, z) : [0, 0, 0];
      this.v.push(x, y, z); this.n.push(q[0], q[1], q[2]); return this.v.length / 3 - 1;
    },
    tri: function (a, b, c) { this.t.push(a, b, c); },
    quad: function (a, b, c, d) { this.t.push(a, b, c, a, c, d); },
    // tam giác quay mặt ra xa tâm this.c (khối lồi)
    triO: function (a, b, c) {
      var v = this.v, o = this.c, ax = v[a * 3], ay = v[a * 3 + 1], az = v[a * 3 + 2],
        ux = v[b * 3] - ax, uy = v[b * 3 + 1] - ay, uz = v[b * 3 + 2] - az, wx = v[c * 3] - ax, wy = v[c * 3 + 1] - ay, wz = v[c * 3 + 2] - az,
        dx = (ax + v[b * 3] + v[c * 3]) / 3 - o[0], dy = (ay + v[b * 3 + 1] + v[c * 3 + 1]) / 3 - o[1], dz = (az + v[b * 3 + 2] + v[c * 3 + 2]) / 3 - o[2];
      if ((uy * wz - uz * wy) * dx + (uz * wx - ux * wz) * dy + (ux * wy - uy * wx) * dz < 0) this.t.push(a, c, b); else this.t.push(a, b, c);
    },
    quadO: function (a, b, c, d) { this.triO(a, b, c); this.triO(a, c, d); },
    ra: function () { return { p: new Float32Array(this.v), i: new Uint32Array(this.t), n: new Float32Array(this.n) }; }
  };
  function soTamGiac(g) { return g.i.length / 3; }

  /* ---------- hộp bo (port hopPc, kit_dx.js) ---------- */
  var BANG = {};
  function bang(n) { if (BANG[n]) return BANG[n]; var o = [], k = 0; for (var i = 0; i <= n; i++) { o.push([]); for (var j = 0; j <= n - i; j++) o[i].push(k++); } o.so = k; return BANG[n] = o; }
  /* tâm 0, nửa cỡ hx,hy,hz, bán kính r (tự kẹp ≤ 0,45 × cạnh nhỏ nhất), seg đoạn. seg 0 = 12, 1 = 44, 2 = 92 tam giác. */
  function hopBo(hx, hy, hz, r, seg) {
    var pc = new Luoi(), sx, sy, sz, i, j;
    r = Math.min(r || 0, .45 * 2 * Math.min(hx, hy, hz));
    if (r < 1e-4 || !(seg >= 1)) {      // 24 đỉnh không dùng chung: mỗi mặt có pháp tuyến trục riêng
      var hh = [hx, hy, hz];
      for (var ax = 0; ax < 3; ax++) for (var sg = -1; sg <= 1; sg += 2) {
        var a1 = (ax + 1) % 3, a2 = (ax + 2) % 3, nn = [0, 0, 0], qd = []; nn[ax] = sg;
        for (var c4 = 0; c4 < 4; c4++) { var P = [0, 0, 0]; P[ax] = sg * hh[ax]; P[a1] = c4 & 1 ? hh[a1] : -hh[a1]; P[a2] = c4 & 2 ? hh[a2] : -hh[a2]; qd.push(pc.vt(P[0], P[1], P[2], nn[0], nn[1], nn[2])); }
        pc.quadO(qd[0], qd[1], qd[3], qd[2]);
      }
      return pc.ra();
    }
    pc.fn = function (x, y, z) {   // pháp tuyến giải tích: vector từ lõi (hộp thu nhỏ) ra đỉnh
      var dx = x - kep(x, -ix0, ix0), dy = y - kep(y, -iy0, iy0), dz = z - kep(z, -iz0, iz0), l = sqrt(dx * dx + dy * dy + dz * dz) || 1;
      return [dx / l, dy / l, dz / l];
    };
    var n = seg | 0, O = bang(n), ix = hx - r, iy = hy - r, iz = hz - r, ix0 = ix, iy0 = iy, iz0 = iz, B = [];
    for (var ci = 0; ci < 8; ci++) {
      sx = ci & 4 ? 1 : -1; sy = ci & 2 ? 1 : -1; sz = ci & 1 ? 1 : -1; B.push(pc.v.length / 3);
      for (i = 0; i <= n; i++) for (j = 0; j <= n - i; j++) { var k = n - i - j, l = r / sqrt(i * i + j * j + k * k); pc.vt(sx * (ix + i * l), sy * (iy + j * l), sz * (iz + k * l)); }
      var b = B[ci];
      for (i = 0; i < n; i++) for (j = 0; j < n - i; j++) { pc.triO(b + O[i][j], b + O[i + 1][j], b + O[i][j + 1]); if (j < n - i - 1) pc.triO(b + O[i + 1][j], b + O[i + 1][j + 1], b + O[i][j + 1]); }
    }
    function id(ci, i, j) { return B[ci] + O[i][j]; }
    for (var a = 0; a < 4; a++) for (j = 0; j < n; j++) {
      var p = a & 2 ? 1 : 0, q2 = a & 1;
      pc.quadO(id(p * 2 + q2, 0, j), id(p * 2 + q2, 0, j + 1), id(4 + p * 2 + q2, 0, j + 1), id(4 + p * 2 + q2, 0, j));
      pc.quadO(id(p * 4 + q2, j, 0), id(p * 4 + q2, j + 1, 0), id(p * 4 + 2 + q2, j + 1, 0), id(p * 4 + 2 + q2, j, 0));
      pc.quadO(id(p * 4 + q2 * 2, j, n - j), id(p * 4 + q2 * 2, j + 1, n - j - 1), id(p * 4 + q2 * 2 + 1, j + 1, n - j - 1), id(p * 4 + q2 * 2 + 1, j, n - j));
    }
    for (var s = 0; s < 2; s++) {
      pc.quadO(id(s * 4, n, 0), id(s * 4 + 1, n, 0), id(s * 4 + 3, n, 0), id(s * 4 + 2, n, 0));
      pc.quadO(id(s * 2, 0, n), id(s * 2 + 1, 0, n), id(s * 2 + 5, 0, n), id(s * 2 + 4, 0, n));
      pc.quadO(id(s, 0, 0), id(s + 2, 0, 0), id(s + 6, 0, 0), id(s + 4, 0, 0));
    }
    return pc.ra();
  }

  /* ---------- trụ vát: trục y, tâm 0, bán kính rx, nửa cao h, vát r, n đoạn quanh ---------- */
  function truVat(rx, h, r, n) {
    var pc = new Luoi(), k, m;
    n = Math.max(3, n | 0 || 12); r = Math.min(r || 0, .45 * Math.min(rx, 2 * h));
    var vat = r >= 1e-4, ri = rx - r, hi0 = h - r;
    // vát: pháp tuyến = hướng từ lõi (bán kính ri, cao ±hi0) ra đỉnh; r=0: thân và nắp tách đỉnh riêng
    if (vat) pc.fn = function (x, y, z) {
      var rd = sqrt(x * x + z * z), rc = Math.min(rd, ri), dr = rd - rc, dy = y - kep(y, -hi0, hi0), l = sqrt(dr * dr + dy * dy) || 1, c = rd > 1e-9 ? dr / l / rd : 0;
      return [x * c, dy / l, z * c];
    };
    function vong(q, ny, rad) { var o = []; for (k = 0; k < n; k++) { var a = 2 * PI * k / n, ca = cos(a), sa = sin(a); o.push(vat ? pc.vt(q[0] * ca, q[1], q[0] * sa) : pc.vt(q[0] * ca, q[1], q[0] * sa, rad ? ca : 0, rad ? 0 : ny, rad ? sa : 0)); } return o; }
    var ring = vat ? [[ri, -h], [rx, -h + r], [rx, h - r], [ri, h]].map(function (q) { return vong(q); }) : [vong([rx, -h], 0, true), vong([rx, h], 0, true)];
    for (m = 0; m < ring.length - 1; m++) for (k = 0; k < n; k++) pc.quadO(ring[m][k], ring[m][(k + 1) % n], ring[m + 1][(k + 1) % n], ring[m + 1][k]);
    var lo = ring[0], hi = ring[ring.length - 1];
    if (!vat) { lo = vong([rx, -h], -1); hi = vong([rx, h], 1); }
    var cd = vat ? pc.vt(0, -h, 0) : pc.vt(0, -h, 0, 0, -1, 0), ct = vat ? pc.vt(0, h, 0) : pc.vt(0, h, 0, 0, 1, 0);
    for (k = 0; k < n; k++) { pc.triO(cd, lo[k], lo[(k + 1) % n]); pc.triO(ct, hi[k], hi[(k + 1) % n]); }
    return pc.ra();
  }

  /* ---------- tấm tuyết dap ---------- */
  function ss(t) { t = t < 0 ? 0 : t > 1 ? 1 : t; return t * t * (3 - 2 * t); }
  function kep(x, a, b) { return x < a ? a : x > b ? b : x; }
  function nluoi(x) { return Math.max(6, Math.min(32, Math.round(x / .5))); }
  function bamHat(h) { h = Math.imul(h | 0, 2654435761) >>> 0; var o = []; for (var k = 0; k < 8; k++) { h = (Math.imul(h ^ (h >>> 15), 2246822519) + 374761393) >>> 0; o.push((h & 0xffff) / 65536); } return o; }

  /* co [w, dày, d]; opt {ru, che:["x0"|"x1"|"z0"|"z1"], dong, hat}. Hệ cục bộ: đáy y=0, tâm x,z=0.
     Mặt trên lưới nu×nv; mỗi đỉnh biên có 6 vòng hồ sơ: đỉnh → cuộn ra → rủ → đáy; đáy phẳng quạt về tâm. */
  function dap(co, opt) {
    opt = opt || {};
    var w = co[0], day = co[1], d = co[2], ru = opt.ru != null ? opt.ru : .6 * day, che = opt.che || [], dong = !!opt.dong;
    var R = bamHat(opt.hat == null ? 1 : opt.hat), nu = nluoi(w), nv = nluoi(d), pc = new Luoi(), i, j, k;
    var ch = { x0: che.indexOf('x0') >= 0, x1: che.indexOf('x1') >= 0, z0: che.indexOf('z0') >= 0, z1: che.indexOf('z1') >= 0 };
    if (dong) ch = { x0: false, x1: false, z0: false, z1: false };
    var rr = .45 * day, rrx = Math.min(rr, w * .2), rrz = Math.min(rr, d * .2);       // cuộn tối đa ra phía ngoài
    var xa = -w / 2 + (ch.x0 ? 0 : rrx), xb = w / 2 - (ch.x1 ? 0 : rrx), za = -d / 2 + (ch.z0 ? 0 : rrz), zb = d / 2 - (ch.z1 ? 0 : rrz);
    var dai = 1.5 * day, bo = .55;
    var fx = 1.7 + 3 * R[0], fz = 1.7 + 3 * R[1];
    function nhieu(u, v) {   // [-1,1], 2–3 bướu mỗi cạnh dài
      var nx = Math.max(2, Math.min(4, w / 1.6)), nz = Math.max(2, Math.min(4, d / 1.6));
      return .5 * sin(2 * PI * (nx * u * (fx / 3) + R[2])) * sin(2 * PI * (nz * v * (fz / 3) + R[3]) + 1) + .3 * sin(2 * PI * (1.4 * u + .8 * v) + 6.28 * R[4]) + .2 * sin(2 * PI * (2.1 * v - 1.3 * u) + 6.28 * R[5]);
    }
    function f(x, z) {      // khoảng cách tới từng cạnh (stud) -> hệ số độ cao
      var g = 1, dd = [x - (-w / 2), w / 2 - x, z - (-d / 2), d / 2 - z], c = [ch.x0, ch.x1, ch.z0, ch.z1];
      for (var s = 0; s < 4; s++) {
        var t = dd[s] / dai;
        g *= c[s] ? .02 + .98 * kep(t, 0, 1) : bo + (1 - bo) * ss(t);
      }
      return g;
    }
    var ox = (R[6] - .5) * .24, oz = (R[7] - .5) * .24;
    // lưới đỉnh mặt trên
    var T = [], H = [];
    for (i = 0; i <= nu; i++) { T.push([]); H.push([]); for (j = 0; j <= nv; j++) {
      var u = i / nu, v = j / nv, x = xa + (xb - xa) * u, z = za + (zb - za) * v;
      var xx = -w / 2 + w * u, zz = -d / 2 + d * v;      // vị trí chuẩn (không co) để tính khoảng cách
      var h = day * f(xx, zz) * (1 + .12 * nhieu(u, v));
      if (dong) { var ru2 = ((u - .5 - ox) / .55) * ((u - .5 - ox) / .55) + ((v - .5 - oz) / .55) * ((v - .5 - oz) / .55); h *= kep(1 - ru2, 0, 1) * .5 + .5 * kep(1 - ru2, 0, 1) * kep(1 - ru2, 0, 1) + .02; }
      H[i].push(h); T[i].push(pc.vt(x, h, z));
    } }
    for (i = 0; i < nu; i++) for (j = 0; j < nv; j++) { pc.tri(T[i][j], T[i][j + 1], T[i + 1][j]); pc.tri(T[i + 1][j], T[i][j + 1], T[i + 1][j + 1]); }
    // chu vi, ngược chiều kim đồng hồ nhìn từ trên (khớp mép lưới mặt trên)
    var per = [];
    for (i = 0; i < nu; i++) per.push([i, 0]);
    for (j = 0; j < nv; j++) per.push([nu, j]);
    for (i = nu; i > 0; i--) per.push([i, nv]);
    for (j = nv; j > 0; j--) per.push([0, j]);
    var P = per.length, NK = 6, ringId = [];
    // hồ sơ (a: ra ngoài/độ lệch ngang, y theo công thức)
    for (k = 0; k < NK; k++) ringId.push([]);
    for (var m = 0; m < P; m++) {
      i = per[m][0]; j = per[m][1];
      var vx = pc.v[T[i][j] * 3], vz = pc.v[T[i][j] * 3 + 2], he = H[i][j];
      var ex = 0, ez = 0;
      if (i === 0 && !ch.x0) ex -= 1; if (i === nu && !ch.x1) ex += 1;
      if (j === 0 && !ch.z0) ez -= 1; if (j === nv && !ch.z1) ez += 1;
      var tl = kep(he / (bo * day), 0, 1), arc = m / P;
      var mod = .85 + .3 * kep(.5 + .5 * sin(2 * PI * (2 * arc + R[2])) * sin(2 * PI * (3 * arc + R[3]) + 1), 0, 1);
      var ax = ex * rrx * tl, az = ez * rrz * tl, rv = .45 * he, yd = -ru * mod * tl;
      var prof = [[0, he], [.78, he - .2 * rv], [1, he - rv], [.95, (he - rv + yd) / 2], [.8, yd], [.45, 0]];
      // đỉnh đầu (k=0) là chính đỉnh lưới; đỉnh đáy (k=5) về y=0
      for (k = 0; k < NK; k++) {
        var pk = prof[k];
        ringId[k].push(k === 0 ? T[i][j] : pc.vt(vx + ax * pk[0], pk[1], vz + az * pk[0]));
      }
    }
    for (k = 0; k < NK - 1; k++) for (var m2 = 0; m2 < P; m2++) { var m3 = (m2 + 1) % P; pc.tri(ringId[k][m2], ringId[k + 1][m3], ringId[k + 1][m2]); pc.tri(ringId[k][m2], ringId[k][m3], ringId[k + 1][m3]); }
    var tam = pc.vt(0, 0, 0), dy = ringId[NK - 1];
    for (var m4 = 0; m4 < P; m4++) pc.tri(tam, dy[m4], dy[(m4 + 1) % P]);
    var g = pc.ra(), p = g.p, t = g.i, nn = g.n; nn.fill(0);       // pháp tuyến đỉnh = trung bình theo diện tích
    for (var q = 0; q < t.length; q += 3) {
      var a = t[q] * 3, b = t[q + 1] * 3, c = t[q + 2] * 3, ux = p[b] - p[a], uy = p[b + 1] - p[a + 1], uz = p[b + 2] - p[a + 2], wx = p[c] - p[a], wy = p[c + 1] - p[a + 1], wz = p[c + 2] - p[a + 2];
      var fx2 = uy * wz - uz * wy, fy2 = uz * wx - ux * wz, fz2 = ux * wy - uy * wx;
      for (var e = 0; e < 3; e++) { var o = t[q + e] * 3; nn[o] += fx2; nn[o + 1] += fy2; nn[o + 2] += fz2; }
    }
    for (var o2 = 0; o2 < nn.length; o2 += 3) { var l2 = sqrt(nn[o2] * nn[o2] + nn[o2 + 1] * nn[o2 + 1] + nn[o2 + 2] * nn[o2 + 2]); if (l2 < 1e-12) { nn[o2] = 0; nn[o2 + 1] = 1; nn[o2 + 2] = 0; } else { nn[o2] /= l2; nn[o2 + 1] /= l2; nn[o2 + 2] /= l2; } }
    return g;
  }

  return { hopBo: hopBo, truVat: truVat, dap: dap, soTamGiac: soTamGiac };
});
