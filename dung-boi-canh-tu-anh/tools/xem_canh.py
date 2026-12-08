"""Vẽ một bối cảnh (dạng canh.json, kể cả phần mở rộng của dung_canh.py: trụ, cầu, thanh, hộp xoay, vật liệu, Neon, đèn)
bằng three.js r187 (tools/hud_chung/three187.py) trong trình duyệt không giao diện, chụp ra PNG.

  python -I -X utf8 tools/boi_canh/xem_canh.py <canh.json> <khoá> <thư mục ra> [--goc truoc,cheo,tren,can] [--may x,y,z,tx,ty,tz,fov]
         [--w 540 --h 960] [--sang ngay|dem]
  import xem_canh as X; X.chup(canh_dict, [dict(ten, x,y,z, tx,ty,tz, fov)], w, h, sang) -> [PIL RGB]
Toạ độ máy là toạ độ THẾ GIỚI (như canh.json, đã cộng ox). Góc tự động tính từ hộp bao các khối 'cung'+'vat'
(bỏ 'nen', 'xa'), máy cách tâm ~1,3× cạnh lớn nhất (luật chụp cũ của dungboicanh.md mục 5).
Cần playwright + Edge/Chrome. three.js lấy từ biến môi trường THREE_JS, hoặc logs/chup_phat_thu/_cache/three_r128.min.js,
hoặc ~/.cache/boi_canh/three_r128.min.js (thiếu thì tải một lần từ cdnjs)."""
import argparse, base64, copy, importlib.util, io, json, math, os, pathlib, sys

CDN = 'https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js'   # chỉ còn choi_canh.py dùng (đợt 3 chuyển r187)
NEN = {'ngay': 0x9fc3e0, 'dem': 0x141a2c}
JS = r'''(function(){
var C=__C__,SANG=__SANG__,TX=__TEX__,CHO=0,XONG0=0,TL=new THREE.TextureLoader(),TC={};
function xong(){if(XONG0&&CHO===0)document.title='san'}
function ld(u){CHO++;var t=TL.load(u,function(){CHO--;xong()},undefined,function(){CHO--;xong()});t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=8;return t}
// texture thủ tục (chép từ tools/lam_muot_3js/lm_dung.js: hs, vn2, fbm, loangDiem, rnd, tex) + mẫu vải: tho_cam, tua (alpha)
function hs(i,j,k){var h=(i*374761393+j*668265263+k*1274126177)|0;h=(h^(h>>>13))*1274126177|0;return((h^(h>>>16))>>>0)/4294967295}
function vn2(x,y,P){var i=Math.floor(x),j=Math.floor(y),fx=x-i,fy=y-j;fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);function H(a,b){a=((a%P)+P)%P;b=((b%P)+P)%P;return hs(a,b,7)}
  return H(i,j)+(H(i+1,j)-H(i,j))*fx+(H(i,j+1)-H(i,j))*fy+(H(i,j)-H(i+1,j)-H(i,j+1)+H(i+1,j+1))*fx*fy}
function fbm(x,y,P,o){var s=0,a=.5,f=1;for(var k=0;k<(o||4);k++){s+=a*vn2(x*f,y*f,P*f);a*=.5;f*=2}return s}
function loangDiem(g,sz,P,bien,co){var im=g.getImageData(0,0,sz,sz),d=im.data;for(var y=0;y<sz;y++)for(var x=0;x<sz;x++){var v=(fbm(x/sz*P,y/sz*P,P,4)-.5)*bien,i=4*(y*sz+x);d[i]+=v;d[i+1]+=v;d[i+2]+=v*(co||1)}g.putImageData(im,0,0)}
function rnd(s){var x=Math.sin(s*12.9898)*43758.5453;return x-Math.floor(x)}
function texTT(sz,ve,lap,alpha){var cv=document.createElement('canvas');cv.width=cv.height=sz;var g=cv.getContext('2d');ve(g,sz);
  var im=g.getImageData(0,0,sz,sz),d=im.data;for(var i=0;i<d.length;i+=4){var n=(hs(i,3,1)-.5)*(lap||8);d[i]=Math.max(0,Math.min(255,d[i]+n));d[i+1]=Math.max(0,Math.min(255,d[i+1]+n));d[i+2]=Math.max(0,Math.min(255,d[i+2]+n))}
  g.putImageData(im,0,0);var t=new THREE.CanvasTexture(cv);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=8;return t}
function hx(c){return '#'+c}
// vật liệu vẽ bằng code theo vl (07/12 Tiệm len): ảnh xám ~235 nhân màu khối, map = bumpMap; [stud mỗi ô, bumpScale]
window.VLM=C.vl_moi!==false;
var VLT={go:[3,.015],van_go:[4,.02],da:[4,.02],kim_loai:[2.5,.008],nhua:[3,.004],dat:[3,.03],vai:[.9,.025]};
function xamIm(g,S,f){var im=g.createImageData(S,S),d=im.data;for(var y=0;y<S;y++)for(var x=0;x<S;x++){var v=f(x,y),i=4*(y*S+x);d[i]=d[i+1]=d[i+2]=v;d[i+3]=255}g.putImageData(im,0,0)}
function vanGo(g,S,tam){xamIm(g,S,function(x,y){var pl=tam?Math.floor(y/(S/4)):0,w=fbm(x/S*2,y/S*8+pl*3,2,3),v=246+(tam?(rnd(pl*7.3)-.5)*14:0)+5*Math.sin(y/S*Math.PI*10+w*8+pl)+7*(fbm(x/S*16,y/S*64,16,2)-.5);if(tam&&y%(S/4)<2)v=196;return v});
 if(tam){g.fillStyle='rgba(200,200,200,.9)';for(var k=0;k<4;k++){var x=(rnd(k+3)*S)|0;g.fillRect(x,k*S/4,2,S/4)}}}
var TV={
 go:function(){return texTT(256,function(g,S){vanGo(g,S,0)},6)},
 van_go:function(){return texTT(256,function(g,S){vanGo(g,S,0)},6)},
 da:function(){return texTT(256,function(g,S){xamIm(g,S,function(x,y){var f=fbm(x/S*4,y/S*4,4,5),ve=Math.abs(Math.sin((x+y)/S*Math.PI*2+f*7));return 248-Math.pow(1-ve,10)*28-(f-.5)*16});loangDiem(g,S,8,10)},8)},
 kim_loai:function(){return texTT(256,function(g,S){for(var y=0;y<S;y++){var v=244+(rnd(y*3.1)-.5)*14|0;g.fillStyle='rgb('+v+','+v+','+v+')';g.fillRect(0,y,S,1)}loangDiem(g,S,4,16)},6)},
 nhua:function(){return texTT(128,function(g,S){g.fillStyle='rgb(248,248,248)';g.fillRect(0,0,S,S);loangDiem(g,S,4,8)},4)},
 dat:function(){return texTT(128,function(g,S){g.fillStyle='rgb(222,222,222)';g.fillRect(0,0,S,S);loangDiem(g,S,8,50)},30)},
 // len đan: mỗi mũi 2 chân chữ V, 8 cột × 10 hàng mỗi ô
 vai:function(){return texTT(256,function(g,S){g.fillStyle='rgb(206,206,206)';g.fillRect(0,0,S,S);var n=8,M=10,w=S/n,h=S/M;
  for(var r=-1;r<=M;r++)for(var c=0;c<n;c++)for(var s=-1;s<=1;s+=2){var cx=(c+.5)*w+s*w*.22,cy=(r+.5)*h,v=252+(rnd(r*13+c*7+s)-.5)*6|0;
   var gr=g.createLinearGradient(cx,cy-h*.62,cx,cy+h*.62);gr.addColorStop(0,'rgb('+(v-22)+','+(v-22)+','+(v-22)+')');gr.addColorStop(.45,'rgb('+v+','+v+','+v+')');gr.addColorStop(1,'rgb('+(v-30)+','+(v-30)+','+(v-30)+')');
   g.fillStyle=gr;g.beginPath();g.ellipse(cx,cy,w*.27,h*.64,s*.55,0,7);g.fill()}loangDiem(g,S,4,10)},4)}
};
function texVL(vl){var k='vl:'+vl;if(!TC[k]){var q=VLT[vl];TC[k]={map:TV[vl](),lap:q[0],bump:q[1]}}return TC[k]}
window.DAT_VL=function(on){window.VLM=on;SC_VL.forEach(function(m){var q=m.userData.vt;m.map=on?q.map:null;m.bumpMap=on?q.map:null;m.bumpScale=q.bump;m.needsUpdate=true})};
var SC_VL=[];
var TT={
 // thổ cẩm: 1 ô = bề ngang khăn; dải sọc mảnh, hàng thoi lồng, dải zigzag; sợi dệt ngang + loang nhẹ
 tho_cam:function(d){var M=d.mau||['b82c34','efe0c0','d8a038','2c2a3a'];return texTT(512,function(g,S){
  g.fillStyle=hx(M[0]);g.fillRect(0,0,S,S);
  function soc(y,h,c){g.fillStyle=hx(c);g.fillRect(0,y,S,h)}
  soc(S*.02,S*.025,M[1]);soc(S*.065,S*.012,M[2]);soc(S*.09,S*.025,M[1]);
  var y0=S*.16,h=S*.16,n=6,w=S/n;g.fillStyle=hx(M[3]||M[1]);g.fillRect(0,y0-S*.008,S,S*.008);g.fillRect(0,y0+h,S,S*.008);
  for(var k=0;k<n;k++){var cx=(k+.5)*w,cy=y0+h/2;g.fillStyle=hx(M[1]);g.beginPath();g.moveTo(cx,y0+3);g.lineTo(cx+w/2-3,cy);g.lineTo(cx,y0+h-3);g.lineTo(cx-w/2+3,cy);g.fill();
   g.fillStyle=hx(M[2]);g.beginPath();g.moveTo(cx,y0+h*.22);g.lineTo(cx+w*.28,cy);g.lineTo(cx,y0+h*.78);g.lineTo(cx-w*.28,cy);g.fill();
   g.fillStyle=hx(M[0]);g.fillRect(cx-w*.06,cy-w*.06,w*.12,w*.12)}
  soc(S*.37,S*.012,M[2]);soc(S*.395,S*.03,M[1]);soc(S*.44,S*.012,M[2]);
  g.strokeStyle=hx(M[2]);g.lineWidth=S*.018;g.beginPath();var zy=S*.52,za=S*.035,zn=12;for(var k=0;k<=zn;k++){var x=k*S/zn,y=zy+(k%2?za:-za);k?g.lineTo(x,y):g.moveTo(x,y)}g.stroke();
  g.strokeStyle=hx(M[1]);g.lineWidth=S*.008;g.beginPath();for(var k=0;k<=zn;k++){var x=k*S/zn,y=zy+S*.06+(k%2?za:-za);k?g.lineTo(x,y):g.moveTo(x,y)}g.stroke();
  soc(S*.64,S*.025,M[1]);soc(S*.68,S*.012,M[3]||M[2]);
  for(var k=0;k<n*2;k++){var cx=(k+.5)*S/n/2,cy=S*.8;g.fillStyle=hx(k%2?M[1]:M[2]);g.beginPath();g.moveTo(cx,cy-S*.03);g.lineTo(cx+S*.03,cy);g.lineTo(cx,cy+S*.03);g.lineTo(cx-S*.03,cy);g.fill()}
  soc(S*.9,S*.025,M[1]);
  var im=g.getImageData(0,0,S,S),D=im.data;for(var y=0;y<S;y++){var r=((y>>1)%2?6:-6)+(rnd(y*3.1)-.5)*10;for(var x=0;x<S;x++){var i=4*(y*S+x),c=((x>>1)%2?4:-4)+r;D[i]+=c;D[i+1]+=c;D[i+2]+=c}}g.putImageData(im,0,0);
  loangDiem(g,S,4,14)},10)},
 // tua: nền trong suốt, sợi dọc hơi lượn, mép trên có dải nút
 tua:function(d){var M=d.mau||['efe0c0','d8a038'];return texTT(256,function(g,S){g.clearRect(0,0,S,S);var n=d.so||18,w=S/n;
  g.fillStyle=hx(M[1]||M[0]);g.fillRect(0,0,S,S*.12);
  for(var k=0;k<n;k++){var x=(k+.5)*w,L=S*(.72+rnd(k*5.3)*.26);g.strokeStyle=hx(k%3?M[0]:(M[1]||M[0]));g.lineWidth=w*.42;g.lineCap='round';g.beginPath();g.moveTo(x,S*.08);
   g.quadraticCurveTo(x+(rnd(k*7.7)-.5)*w*1.4,L*.55,x+(rnd(k*2.9)-.5)*w,L);g.stroke()}},6)}};
function tex(n){if(!n||!TX[n])return null;if(!TC[n]){var d=TX[n];TC[n]=d.tt?{map:TT[d.tt](d),lap:d.lap||4,bump:d.tt!=='tua',alpha:d.tt==='tua'}:{map:ld(d.diff),nor:d.nor?ld(d.nor):null,lap:d.lap||4}}return TC[n]}
function uvb(g,w,y,z,L){var u=g.attributes.uv,s=[[z,y],[z,y],[w,z],[w,z],[w,y],[w,y]];for(var i=0;i<u.count;i++){var f=s[Math.min(5,i>>2)];u.setXY(i,u.getX(i)*f[0]/L,u.getY(i)*f[1]/L)}u.needsUpdate=true}
function uvt(g,w,y,L){var u=g.attributes.uv;for(var i=0;i<u.count;i++)u.setXY(i,u.getX(i)*Math.PI*w/L,u.getY(i)*y/L);u.needsUpdate=true}
var VL={go:[.85,0],van_go:[.8,0],kim_loai:[.5,.3],gi:[.9,.15],da:[.95,0],kinh:[.1,.1],co:[1,0],dat:[1,0],nhua:[.6,0],neon:[.5,0],vai:[1,0]};
function vat(b,t){var v=VL[t.vl]||[.8,0],o_={color:parseInt(b[8],16),roughness:v[0],metalness:v[1]},m=t.vl==='vai'?new THREE.MeshPhysicalMaterial(Object.assign(o_,{sheen:1,sheenRoughness:.75,sheenColor:new THREE.Color(0xffffff)})):new THREE.MeshStandardMaterial(o_);
 if(t.sang){m.emissive=new THREE.Color(parseInt(b[8],16));m.emissiveIntensity=1.2}
 if(t.trong){m.transparent=true;m.opacity=1-t.trong;m.depthWrite=false}
 var T=tex(t.tex);if(T){m.map=T.map;if(T.nor){m.normalMap=T.nor;m.normalScale=new THREE.Vector2(.8,.8)}if(T.bump){m.bumpMap=T.map;m.bumpScale=.035}if(T.alpha){m.alphaTest=.62;m.side=THREE.DoubleSide}m.userData.L=T.lap}
 else if(VLT[t.vl]&&!t.sang&&!t.trong){var Q=texVL(t.vl);m.userData.vt=Q;m.userData.L=Q.lap;SC_VL.push(m);if(window.VLM){m.map=Q.map;m.bumpMap=Q.map;m.bumpScale=Q.bump}}return m}
var R187=+THREE.REVISION>=155,PI_L=R187?Math.PI*1.035:1;// ×π: r187 bỏ đèn legacy; ×1,035: bù phần khuếch tán r187 trừ cho phản xạ (đo 12 khung lớp học)
if(THREE.ColorManagement)THREE.ColorManagement.enabled=false;window.PI_L=PI_L;
if(R187&&!THREE.ShaderChunk.__cu){var LC=THREE.ShaderChunk.lights_pars_begin,i0=LC.indexOf('float getDistanceAttenuation'),i1=LC.indexOf('float getSpotAttenuation');
 if(i0>=0&&i1>i0)THREE.ShaderChunk.lights_pars_begin=LC.slice(0,i0)+'float getDistanceAttenuation(const in float lightDistance,const in float cutoffDistance,const in float decayExponent){if(cutoffDistance>0.0&&decayExponent>0.0)return pow(saturate(-lightDistance/cutoffDistance+1.0),decayExponent);return 1.0;}\n'+LC.slice(i1);THREE.ShaderChunk.__cu=1}
var S=new THREE.Scene();S.background=new THREE.Color(__NEN__);
if(SANG==='dem'){S.add(new THREE.HemisphereLight(0x697db9,0x1a1a24,.55*PI_L));var d=new THREE.DirectionalLight(0xb8c8ff,.35*PI_L);d.position.set(-30,60,-40);S.add(d)}
else{S.add(new THREE.HemisphereLight(0xffffff,0x55606a,.8*PI_L));var d=new THREE.DirectionalLight(0xfff3dd,.95*PI_L);d.position.set(30,60,40);S.add(d);var d2=new THREE.DirectionalLight(0xdfe8ff,.35*PI_L);d2.position.set(-30,40,-50);S.add(d2)}
var HM=window.HINH_MEM,BG=__BANG__,OPT={he_so:C.he_so||1,tat:[],tho:false,ghi_de:{}};
function ham(s){var h=2166136261;for(var i=0;i<s.length;i++){h^=s.charCodeAt(i);h=Math.imul(h,16777619)}return h>>>0}
function ghiDe(ten,gd){if(!gd)return null;if(gd[ten])return gd[ten];for(var k in gd)if(k.charAt(k.length-1)==='*'&&ten.indexOf(k.slice(0,-1))===0)return gd[k];return null}
function kt(b,t){if(t.hinh==='hop_xoay'&&t.co)return t.co.map(Math.abs);if(t.hinh==='thanh'&&t.a&&t.b){var d=t.day!=null?t.day:.2;return [d,d,Math.sqrt(Math.pow(t.a[0]-t.b[0],2)+Math.pow(t.a[1]-t.b[1],2)+Math.pow(t.a[2]-t.b[2],2))]}return [Math.abs(b[3]-b[2]),Math.abs(b[5]-b[4]),Math.abs(b[7]-b[6])]}
function banKinh(b,t,bac,he){var q=BG&&BG.bac[bac];if(!q||!q.seg)return [0,0];var m=Math.min.apply(null,kt(b,t)),r=q.r_ti_le!=null?Math.min(q.r_ti_le*m,q.r_toi_da):Math.min(q.r,q.r_toi_da_ti_le*m);return [Math.min(r*he,BG.he_so_toi_da*m),q.nho&&m<q.nho.duoi?q.nho.seg:q.seg]}
function geo(d,L){var g=new THREE.BufferGeometry(),p=d.p,n=d.n;g.setAttribute('position',new THREE.BufferAttribute(p,3));g.setAttribute('normal',new THREE.BufferAttribute(n,3));g.setIndex(new THREE.BufferAttribute(d.i,1));
 if(L){var u=new Float32Array(p.length/3*2),B=[1e9,1e9,1e9,-1e9,-1e9,-1e9];for(var k=0;k<p.length;k++){B[k%3]=Math.min(B[k%3],p[k]);B[3+k%3]=Math.max(B[3+k%3],p[k])}for(var i=0;i<p.length/3;i++){var ax=Math.abs(n[i*3]),ay=Math.abs(n[i*3+1]),az=Math.abs(n[i*3+2]),x=p[i*3],y=p[i*3+1],z=p[i*3+2],s,t;
  if(ay>=ax&&ay>=az){s=x-B[0];t=n[i*3+1]>0?B[5]-z:z-B[2]}else if(ax>=az){s=n[i*3]>0?B[5]-z:z-B[2];t=y-B[1]}else{s=n[i*3+2]>0?x-B[0]:B[3]-x;t=y-B[1]}u[i*2]=s/L;u[i*2+1]=t/L}g.setAttribute('uv',new THREE.BufferAttribute(u,2))}return g}
function segCau(w,y,z,xa){var d=[w,y,z],M=Math.max.apply(null,d),r=Math.min.apply(null,d)/M,ws=xa?12:Math.max(12,Math.min(24,Math.round(8+8*M)));return [ws,Math.max(5,Math.round(ws*.6*Math.min(1,3*r)))]}  // cầu theo cỡ + độ dẹt; nền xa 12 mặt (khớp bac.py so_mat_cau)
var HC=window.HINH_CHUNG;
function veCu(b,t,m){var h=t.hinh||'hop',g,o,w=Math.max(b[3]-b[2],.02),y=Math.max(b[5]-b[4],.02),z=Math.max(b[7]-b[6],.02),xa=b[1]==='xa';
 if(h==='vong'){g=HC.vong(THREE,t.R,t.day,t.truc,t.cung,t.tu,xa);if(m.userData.L)uvt(g,t.R*(t.cung!=null?t.cung:360)/180,Math.PI*t.day,m.userData.L);o=new THREE.Mesh(g,m);o.position.set(t.tam[0],t.tam[1],t.tam[2])}
 else if(h==='luoi'){var c=[(b[2]+b[3])/2,(b[4]+b[5])/2,(b[6]+b[7])/2];g=HC.luoi(THREE,t.dinh,t.mat,t.cap,c);if(m.userData.L){var gu=geo({p:g.attributes.position.array,n:g.attributes.normal.array,i:g.index.array},m.userData.L);g=gu}o=new THREE.Mesh(g,m);o.position.set(c[0],c[1],c[2])}
 else if(h==='tru'){g=new THREE.CylinderGeometry(w/2,w/2,y,HC.soMatTru(w,xa));if(m.userData.L)uvt(g,w,y,m.userData.L);o=new THREE.Mesh(g,m);o.position.set((b[2]+b[3])/2,(b[4]+b[5])/2,(b[6]+b[7])/2);o.scale.z=z/w}
 else if(h==='cau'){var sc=segCau(w,y,z,b[1]==='xa');o=new THREE.Mesh(new THREE.SphereGeometry(w/2,sc[0],sc[1]),m);o.position.set((b[2]+b[3])/2,(b[4]+b[5])/2,(b[6]+b[7])/2);o.scale.set(1,y/w,z/w)}
 else if(h==='tien'){var cy0=(b[4]+b[5])/2,RM=Math.max(b[3]-b[2],b[7]-b[6])/2;g=new THREE.LatheGeometry(t.bien.map(function(p){return new THREE.Vector2(p[0],p[1]-cy0)}),Math.max(16,Math.min(48,Math.round(12+RM*40))));
  if(m.userData.L)uvt(g,2*RM,y,m.userData.L);o=new THREE.Mesh(g,m);o.position.set((b[2]+b[3])/2,cy0,(b[6]+b[7])/2)}
 else if(h==='thanh'){var A=new THREE.Vector3(t.a[0],t.a[1],t.a[2]),B=new THREE.Vector3(t.b[0],t.b[1],t.b[2]),L=A.distanceTo(B);
  if(t.tron){g=new THREE.CylinderGeometry(t.day/2,t.day/2,Math.max(L,.02),HC.soMatTru(t.day,xa));if(m.userData.L)uvt(g,t.day,L,m.userData.L)}
  else{g=new THREE.BoxGeometry(t.day,Math.max(L,.02),t.day);if(m.userData.L)uvb(g,t.day,L,t.day,m.userData.L)}o=new THREE.Mesh(g,m);o.position.copy(A).add(B).multiplyScalar(.5);
  if(L>1e-6)o.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),B.clone().sub(A).normalize())}
 else if(h==='hop_xoay'){g=new THREE.BoxGeometry(t.co[0],t.co[1],t.co[2]);if(m.userData.L)uvb(g,t.co[0],t.co[1],t.co[2],m.userData.L);o=new THREE.Mesh(g,m);o.position.set(t.tam[0],t.tam[1],t.tam[2]);o.rotation.set(t.xoay[0],t.xoay[1],t.xoay[2])}
 else{g=new THREE.BoxGeometry(w,y,z);if(m.userData.L)uvb(g,w,y,z,m.userData.L);o=new THREE.Mesh(g,m);o.position.set((b[2]+b[3])/2,(b[4]+b[5])/2,(b[6]+b[7])/2)}
 return o}
function veMem(b,t,m,bac,he){var h=t.hinh||'hop',L=m.userData.L,w=Math.max(b[3]-b[2],.02),y=Math.max(b[5]-b[4],.02),z=Math.max(b[7]-b[6],.02),c=[(b[2]+b[3])/2,(b[4]+b[5])/2,(b[6]+b[7])/2],rs=banKinh(b,t,bac,he),r=rs[0],s=rs[1],o,g;
 if(h==='vong'||h==='luoi')return veCu(b,t,m);
 if(bac==='dap'){var co=h==='hop_xoay'&&t.co?t.co:[w,y,z],d=HM.dap(co,{ru:(t.ru!=null?t.ru:.6*co[1])*he,che:t.che,dong:t.dong,hat:ham(b[0])});g=geo(d,L);g.translate(0,-co[1]/2,0);o=new THREE.Mesh(g,m);
  if(h==='hop_xoay'&&t.tam){o.position.set(t.tam[0],t.tam[1],t.tam[2]);o.rotation.set(t.xoay[0],t.xoay[1],t.xoay[2])}else o.position.set(c[0],c[1],c[2])}
 else if(h==='cau'||h==='tien'||(h==='thanh'&&t.tron))return veCu(b,t,m);
 else if(h==='tru'){g=geo(HM.truVat(w/2,y/2,r,HC.soMatTru(w,b[1]==='xa')),L);o=new THREE.Mesh(g,m);o.position.set(c[0],c[1],c[2]);o.scale.z=z/w}
 else if(h==='thanh'){var A=new THREE.Vector3(t.a[0],t.a[1],t.a[2]),B=new THREE.Vector3(t.b[0],t.b[1],t.b[2]),Ln=A.distanceTo(B);
  g=geo(HM.hopBo(t.day/2,Math.max(Ln,.02)/2,t.day/2,r,s),L);o=new THREE.Mesh(g,m);o.position.copy(A).add(B).multiplyScalar(.5);
  if(Ln>1e-6)o.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),B.clone().sub(A).normalize())}
 else if(h==='hop_xoay'){g=geo(HM.hopBo(t.co[0]/2,t.co[1]/2,t.co[2]/2,r,s),L);o=new THREE.Mesh(g,m);o.position.set(t.tam[0],t.tam[1],t.tam[2]);o.rotation.set(t.xoay[0],t.xoay[1],t.xoay[2])}
 else{g=geo(HM.hopBo(w/2,y/2,z/2,r,s),L);o=new THREE.Mesh(g,m);o.position.set(c[0],c[1],c[2])}
 o.userData.r=r;o.userData.seg=s;return o}
window.VE=function(b,opt){opt=opt||OPT;var t=b[9]||{},m=vat(b,t),bac=t.bac,ly=t.bac_ly_do,he=opt.he_so!=null?opt.he_so:1,gd=ghiDe(b[0],opt.ghi_de);if(gd){bac=gd;ly='ghi_de'}
 var tat=(opt.tat||[]).indexOf(bac)>=0,o;
 if(!opt.tho&&bac&&BG&&HM&&!tat)o=veMem(b,t,m,bac,he);else{o=veCu(b,t,m);if(tat&&bac==='dap'){m.transparent=true;m.opacity=.35;m.depthWrite=false}}
 o.name=b[0];o.userData.ten=b[0];o.userData.bac=bac;o.userData.bac_may=t.bac_may;o.userData.ly_do=ly;return o};
window.DUNG_LAI=function(opt){opt=opt||{};var o2={he_so:opt.he_so!=null?opt.he_so:(C.he_so||1),tat:opt.tat||[],tho:!!opt.tho,ghi_de:opt.ghi_de||{}},tg=0;
 S.children.filter(function(o){return o.isMesh&&o.userData.ten!==undefined}).forEach(function(o){S.remove(o);o.geometry.dispose();o.material.dispose()});
 C.khoi.forEach(function(b){var o=window.VE(b,o2);tg+=o.geometry.index.count/3;S.add(o)});
 window.GHI_DE_CANH=C.bac_ghi_de||{};window.OPT_DUNG=o2;window.TAM_GIAC=tg;if(window.SAU_DUNG)window.SAU_DUNG();return tg};
window.DUNG_LAI({});
(C.den||[]).forEach(function(l){var p=new THREE.PointLight(parseInt(l.mau,16),(l.do||2)*PI_L,l.tam||16,1.6);p.position.set(l.p[0],l.p[1],l.p[2]);S.add(p)});
window.S=S;if(window.XEM)return;var R=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});if(R187)R.outputColorSpace=THREE.LinearSRGBColorSpace;else R.physicallyCorrectLights=false;
window.chup=function(L,W,H){R.setSize(W,H,false);return L.map(function(x){S.children.forEach(function(o){if(o.isMesh)o.visible=!(x.an||[]).some(function(t){return o.name===t||o.name.indexOf(t+'-')===0})});var cam;if(x.o){cam=new THREE.OrthographicCamera(-x.o*W/H,x.o*W/H,x.o,-x.o,.05,2000);if(Math.abs(x.x-x.tx)+Math.abs(x.z-x.tz)<1e-3)cam.up.set(0,0,-1)}else cam=new THREE.PerspectiveCamera(x.fov,W/H,.05,2000);cam.position.set(x.x,x.y,x.z);cam.lookAt(x.tx,x.ty,x.tz);R.render(S,cam);return R.domElement.toDataURL('image/png')})};
XONG0=1;xong();})();'''


def _t187():
    """bộ nạp three r187 dùng chung: cùng thư mục (bản cài trong skill) hoặc <repo>/tools/hud_chung/three187.py."""
    aqui = pathlib.Path(__file__).resolve().parent
    for f in (aqui / 'three187.py', aqui.parent / 'hud_chung/three187.py'):
        if f.exists():
            sp = importlib.util.spec_from_file_location('three187', f); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
    raise FileNotFoundError('thiếu three187.py (tools/hud_chung/three187.py)')


def _three():
    for p in (os.environ.get('THREE_JS'), pathlib.Path.cwd() / 'logs/chup_phat_thu/_cache/three_r128.min.js',
              pathlib.Path(__file__).resolve().parents[2] / 'logs/chup_phat_thu/_cache/three_r128.min.js'):
        if p and pathlib.Path(p).exists(): return pathlib.Path(p)
    return pathlib.Path.home() / '.cache/boi_canh/three_r128.min.js'


TEX_API = 'https://api.polyhaven.com/files/'


def _tex_file(nguon, loai):
    """~/.cache/boi_canh/tex/<nguon>_<diff|nor>.jpg (bản 1k, CC0 Poly Haven); thiếu thì tải một lần."""
    p = pathlib.Path.home() / f'.cache/boi_canh/tex/{nguon}_{loai}.jpg'
    if not p.exists():
        import urllib.request; H = {'User-Agent': 'boi-canh-tool'}
        F = json.load(urllib.request.urlopen(urllib.request.Request(TEX_API + nguon, headers=H), timeout=30))
        k = {'diff': 'Diffuse', 'nor': 'nor_gl'}[loai]
        if k not in F: return None
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(urllib.request.urlopen(urllib.request.Request(F[k]['1k']['jpg']['url'], headers=H), timeout=60).read())
    return p


def nhung_tex(c, co=1024):
    """mục "tex" của bối cảnh -> {ten: {diff, nor, lap}} dạng data URL. xam: đổi xám, kéo trung bình về ~0,85 để màu hex nhuộm lên."""
    from PIL import Image, ImageOps
    ra = {}
    for ten, d in (c.get('tex') or {}).items():
        o = {'lap': d.get('lap', 4)}
        if str(d.get('nguon', '')).startswith('tt:'):   # texture thủ tục vẽ bằng canvas trong trang (TT trong JS): tho_cam, tua
            o.update(tt=d['nguon'][3:], **{k: v for k, v in d.items() if k in ('mau', 'so')}); ra[ten] = o; continue
        for loai in ('diff', 'nor'):
            f = _tex_file(d['nguon'], loai)
            if not f: continue
            im = Image.open(f).convert('RGB')
            if im.width > co: im = im.resize((co, co))
            if loai == 'diff' and d.get('xam'):
                g = ImageOps.grayscale(im); tb = sum(i * n for i, n in enumerate(g.histogram())) / (g.width * g.height)
                im = g.point(lambda v: max(0, min(255, round(217 + (v - tb) * .9)))).convert('RGB')
            b = io.BytesIO(); im.save(b, 'JPEG', quality=85); o[loai] = 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()
        ra[ten] = o
    return ra


def _tim_mem(ten):
    """file bậc làm mềm: cùng thư mục với file này (bản cài trong skill), không thấy thì <repo>/tools/lam_mem/ (bản nguồn)."""
    aqui = pathlib.Path(__file__).resolve().parent
    for d in (aqui, aqui.parent / 'lam_mem'):
        if (d / ten).exists(): return d / ten


def _bac_mod():
    f = _tim_mem('bac.py')
    if not f or not _tim_mem('bac_lam_mem.json'): return None
    sp = importlib.util.spec_from_file_location('bac_lam_mem', f); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


def _hinh_js():
    """thư viện hình chung (window.HINH_CHUNG): cùng thư mục với file này (bản cài trong skill), không thấy thì <repo>/tools/hinh_chung/hinh.js."""
    aqui = pathlib.Path(__file__).resolve().parent
    for f in (aqui / 'hinh.js', aqui.parent / 'hinh_chung/hinh.js'):
        if f.exists(): return f.read_text(encoding='utf8')
    raise FileNotFoundError('thiếu hinh.js (tools/hinh_chung/hinh.js)')


def js_canh(c, sang):
    """JS vẽ bối cảnh. Khối vẽ theo bậc làm mềm (hộp bo / trụ vát / tấm tuyết dap): nhúng hinh_mem.js + bảng bậc; khối chưa có bac (canh.json cũ)
    thì gán trên bản sao bằng bac.gan_bac (cùng luật với Canh.xuat). Thiếu bac.py / hinh_mem.js thì vẽ như cũ."""
    cc = {k: v for k, v in c.items() if k != 'tex'}; bm = _bac_mod(); hm = _tim_mem('hinh_mem.js'); bang = None
    if bm and hm:
        cc = copy.deepcopy(cc); b0 = bm.nap_bang(); bm.gan_bac(cc, b0); bang = dict(bac=b0['bac'], he_so_toi_da=bm.HE_SO_TOI_DA)
    pre = _hinh_js() + '\n' + ((hm.read_text(encoding='utf8') + '\n') if bang else '')
    return (pre + JS.replace('__C__', json.dumps(cc, ensure_ascii=False)).replace('__SANG__', json.dumps(sang)).replace('__BANG__', json.dumps(bang))
            .replace('__NEN__', hex(NEN[sang])).replace('__TEX__', json.dumps(nhung_tex(c))))


def hop_bao(c, loai=('cung', 'vat')):
    k = [b for b in c['khoi'] if b[1] in loai] or c['khoi']
    return [min(b[2] for b in k), max(b[3] for b in k), min(b[4] for b in k), max(b[5] for b in k), min(b[6] for b in k), max(b[7] for b in k)]


def goc_tu_dong(c, ten, fov=70):
    """máy chuẩn mục 5 dungboicanh.md: truoc (+Z nhìn -Z), sau, phai, trai, cheo, tren (tren-xuong, cúi ~45°), thang (thang-mat, y=5),
    duoi (duoi-len), can (tâm vật chính, 0,5× khoảng; cận 10–18 stud thì tự đặt --may)."""
    x0, x1, y0, y1, z0, z1 = hop_bao(c); cx, cy, cz = (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2
    r = 1.3 * max(x1 - x0, y1 - y0, z1 - z0)
    v = {'truoc': (0, .25, 1), 'sau': (0, .25, -1), 'phai': (1, .25, 0), 'trai': (-1, .25, 0), 'cheo': (.7, .4, .7),
         'tren': (0, 1, 1), 'thang': None, 'duoi': (0, -.35, 1), 'can': (.35, .2, .9)}[ten]
    if ten == 'duoi': n = math.sqrt(sum(a * a for a in v)); return dict(ten=ten, x=cx + v[0] * r / n, y=max(.5, y0 + .5), z=cz + v[2] * r / n, tx=cx, ty=cy + .25 * (y1 - y0), tz=cz, fov=fov)
    if v is None: return dict(ten=ten, x=cx, y=5.0, z=cz + r, tx=cx, ty=5.0, tz=cz, fov=fov)
    n = math.sqrt(sum(a * a for a in v)); k = (.5 if ten == 'can' else 1) * r / n
    return dict(ten=ten, x=cx + v[0] * k, y=cy + v[1] * k, z=cz + v[2] * k, tx=cx, ty=cy, tz=cz, fov=fov)


def chup(c, may, w=540, h=960, sang='ngay'):
    from PIL import Image
    from playwright.sync_api import sync_playwright
    T = _t187(); loi = []; ra = []
    js = js_canh(c, sang)
    html = '<!doctype html><meta charset="utf-8"><body style="margin:0">' + T.code_cu(js) + T.goi() + '</body>'
    with sync_playwright() as pw:
        try: br = pw.chromium.launch(channel='msedge', args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        except Exception: br = pw.chromium.launch(channel='chrome', args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        pg = br.new_page(); pg.on('pageerror', lambda e: loi.append(str(e)[:300]))
        pg.set_content(html, wait_until='load', timeout=180000)
        try: pg.wait_for_function("document.title==='san'", timeout=60000)
        except Exception: br.close(); raise RuntimeError('trang vẽ bối cảnh không chạy: ' + '; '.join(loi[:3]))
        L = [dict({k: float(m[k]) for k in ('x', 'y', 'z', 'tx', 'ty', 'tz', 'fov')}, an=list(m.get('an', [])), o=float(m.get('o') or 0)) for m in may]   # an: tên khối ẩn khi chụp (thay LocalTransparencyModifier)
        for u in pg.evaluate('([L,W,H])=>chup(L,W,H)', [L, w, h]):
            ra.append(Image.open(io.BytesIO(base64.b64decode(u.split(',', 1)[1]))).convert('RGB'))
        br.close()
    if loi: raise RuntimeError('lỗi trang vẽ bối cảnh: ' + '; '.join(loi[:3]))
    return ra


XEM = r"""(function(){var S=window.S,U=__UI__,HD=window.HUD.tao({ten:__TEN__,goiY:'kéo trái: xoay · kéo phải / Shift+kéo: dời · cuộn: gần/xa · 2 ngón: dời/zoom · H: ẩn giao diện'}),R=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});if(+THREE.REVISION>=155)R.outputColorSpace=THREE.LinearSRGBColorSpace;R.setPixelRatio(Math.min(devicePixelRatio,2));document.body.appendChild(R.domElement);
var B=__BB__,cx=(B[0]+B[1])/2,cy=(B[2]+B[3])/2,cz=(B[4]+B[5])/2,r=1.4*Math.max(B[1]-B[0],B[3]-B[2],B[5]-B[4]);
var cam=new THREE.PerspectiveCamera(50,1,.1,5000);cam.position.set(cx+r*.55,cy+r*.35,cz+r*.75);
var ctl=new THREE.OrbitControls(cam,R.domElement);ctl.target.set(cx,cy,cz);ctl.enableDamping=true;ctl.dampingFactor=.12;
ctl.screenSpacePanning=true;ctl.minDistance=.3;ctl.maxDistance=r*6;ctl.maxPolarAngle=Math.PI*.98;ctl.update();
var oc=new THREE.OrthographicCamera(-1,1,1,-1,.1,5000),octl=new THREE.OrbitControls(oc,R.domElement);octl.enableRotate=false;octl.screenSpacePanning=true;octl.enabled=false;
var CUR=cam,CT=ctl,AN_NHOM={},AN_GOC=[],TEN='toan_canh';
window.cam=cam;window.ctl=ctl;
function khop(n,t){return n===t||n.indexOf(t+'-')===0}
function ap(){var a=[];for(var k in AN_NHOM)if(AN_NHOM[k])a=a.concat(AN_NHOM[k]);a=a.concat(AN_GOC);
 S.children.forEach(function(o){if(o.isMesh)o.visible=!a.some(function(t){return khop(o.name,t)})})}
function bongMesh(){S.children.forEach(function(o){if(o.isMesh){o.receiveShadow=true;o.castShadow=!o.material.transparent&&!o.material.emissiveIntensity}})}
if(U.bong){R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFSoftShadowMap;bongMesh();
 S.children.forEach(function(o){
  if(o.isDirectionalLight&&o.intensity>.5){o.castShadow=true;var h=Math.max(B[1]-B[0],B[5]-B[4])*.75;o.position.set(cx+40,90,cz+55);o.target.position.set(cx,0,cz);S.add(o.target);
   var sc=o.shadow.camera;sc.left=-h;sc.right=h;sc.top=h;sc.bottom=-h;sc.near=1;sc.far=300;o.shadow.mapSize.set(4096,4096);o.shadow.bias=-.0004;o.shadow.normalBias=.03}})}
window.apAn=ap;window.SAU_DUNG=function(){if(U.bong)bongMesh();ap();if(window.LM_CAPNHAT)window.LM_CAPNHAT()};
function co(){var W=innerWidth,H=innerHeight;R.setSize(W,H);cam.aspect=W/H;cam.updateProjectionMatrix();datOc(oc.userData.h||20)}
function datOc(h){oc.userData.h=h;var a=innerWidth/innerHeight;oc.left=-h*a;oc.right=h*a;oc.top=h;oc.bottom=-h;oc.updateProjectionMatrix()}
function persp(){CUR=cam;CT=ctl;ctl.enabled=true;octl.enabled=false}
window.diGoc=function(i){var g=U.may[i];persp();AN_GOC=g.an||[];ap();cam.fov=g.fov||60;cam.updateProjectionMatrix();
 cam.position.set(g.p[0],g.p[1],g.p[2]);ctl.target.set(g.t[0],g.t[1],g.t[2]);ctl.update();TEN=g.ten;nhan(g.nhom+' · '+g.ten);return g.ten};
window.matBang=function(i){var m=U.mat_bang[i];CUR=oc;CT=octl;ctl.enabled=false;octl.enabled=true;AN_GOC=m.an||[];ap();
 var x=(m.hop[0]+m.hop[1])/2,z=(m.hop[2]+m.hop[3])/2,h=Math.max((m.hop[3]-m.hop[2])/2,(m.hop[1]-m.hop[0])/2/(innerWidth/innerHeight))*1.08;
 oc.position.set(x,m.y||200,z);oc.up.set(0,0,-1);oc.zoom=1;oc.lookAt(x,0,z);octl.target.set(x,0,z);datOc(h);octl.update();TEN=m.ten;nhan('Mặt bằng · '+m.ten);return m.ten};
window.toanCanh=function(){persp();AN_GOC=[];ap();cam.fov=50;cam.updateProjectionMatrix();cam.position.set(cx+r*.55,cy+r*.35,cz+r*.75);ctl.target.set(cx,cy,cz);ctl.update();TEN='toan_canh';nhan('Toàn cảnh')};
window.batNhom=function(k,bat){AN_NHOM[k]=bat?null:U.nhom.filter(function(n){return n.ten===k})[0].tt;ap();
 var b=document.querySelector('[data-nhom="'+k+'"]');if(b)b.classList.toggle('tat',!bat);return !bat};
window.anhPNG=function(){R.render(S,CUR);return R.domElement.toDataURL('image/png')};
function tai(u,ten){var a=document.createElement('a');a.download=ten+'.png';a.href=u;document.body.appendChild(a);a.click();a.remove()}
window.luuPNG=function(){tai(anhPNG(),TEN.replace(/[^\wÀ-ỹ-]+/g,'_'))};
window.toKhung=function(nhom,cot){var L=U.may.map(function(g,i){return [g,i]}).filter(function(x){return x[0].nhom===nhom||(x[0].kem||[]).indexOf(nhom)>=0});
 var W=640,H=400,n=L.length,c=cot||(n>6?4:3),h=Math.ceil(n/c),cv=document.createElement('canvas');cv.width=W*c;cv.height=(H+26)*h;var g2=cv.getContext('2d');
 g2.fillStyle='#111';g2.fillRect(0,0,cv.width,cv.height);var dp=R.getPixelRatio(),sw=innerWidth,sh=innerHeight,ten0=TEN,an0=AN_GOC;R.setPixelRatio(1);R.setSize(W,H,false);
 L.forEach(function(x,k){var g=x[0],cm=new THREE.PerspectiveCamera(g.fov||60,W/H,.05,2000);cm.position.set(g.p[0],g.p[1],g.p[2]);cm.lookAt(g.t[0],g.t[1],g.t[2]);
  AN_GOC=g.an||[];ap();R.render(S,cm);var X=(k%c)*W,Y=Math.floor(k/c)*(H+26);g2.drawImage(R.domElement,X,Y+26,W,H);g2.fillStyle='#ddd';g2.font='16px system-ui';g2.fillText(g.nhom+' · '+g.ten,X+8,Y+19)});
 AN_GOC=an0;ap();R.setPixelRatio(dp);R.setSize(sw,sh);co();TEN=ten0;return cv.toDataURL('image/png')};
window.luuKhung=function(nhom){tai(toKhung(nhom),'to_khung_'+nhom.replace(/\s+/g,'_'))};
function nhan(t){HD.nhan(t)}
var NH_TEN=['Mái','Kết cấu gỗ','Tường','Ống khói','Cửa','Đồ gỗ','Đồ vải','Tuyết','Khác'],BAC5=['sac','vat','gon','mem','dap'],BAC4=['vat','gon','mem','sac'],TRAN_TG=300000;
function lamMem(P){
var HE=(window.OPT_DUNG||{}).he_so;if(HE==null)HE=1;var TAT=[],THO=false,LUOI=false,GD={},SEL=null,INIT={},MAY={},NH={},VIEN=null;
function dsMesh(){return S.children.filter(function(o){return o.isMesh&&o.userData.ten!==undefined&&o.userData.bac})}
function nhomCua(ten,may){var l=ten.toLowerCase(),s=l.split('-').map(function(x){return x.replace(/\d+$/,'')}),has=function(x){return s.indexOf(x)>=0};
 if(may==='dap')return 'Tuyết';
 if(has('mai')||has('ngoi'))return 'Mái';
 if(l.indexOf('don-tay')>=0||l.indexOf('lan-can')>=0||has('xa')||has('cot')||has('nep'))return 'Kết cấu gỗ';
 if(has('tuong')||has('vach'))return 'Tường';
 if(l.indexOf('ong-khoi')>=0)return 'Ống khói';
 if(s.some(function(x){return x.indexOf('cua')===0}))return 'Cửa';
 if(may==='gon')return 'Đồ gỗ';
 if(may==='mem')return 'Đồ vải';
 return 'Khác'}
dsMesh().forEach(function(o){var u=o.userData;INIT[u.ten]=u.bac;MAY[u.ten]=u.bac_may||u.bac;NH[u.ten]=nhomCua(u.ten,MAY[u.ten])});
var DEM={};Object.keys(NH).forEach(function(k){DEM[NH[k]]=(DEM[k=NH[k]]||0)+1});
function $(i){return document.getElementById(i)}
function ten0(m){return String(m).replace('.',',')}
var h='<div class="lm"><div class="nh">Cả cảnh</div><div class="hang">Cả cảnh <input type="range" id="lm-he" min="0" max="2" step="0.05" value="'+HE+'"> <span id="lm-hev"></span></div><div class="hang">';
BAC4.concat(['dap']).forEach(function(b){if(b!=='sac')h+='<button data-lm-tat="'+b+'">✓ '+b+'</button>'});
h+='</div><div class="nh">Nhóm</div><div class="hang"><select id="lm-nhom">';
NH_TEN.forEach(function(n){if(DEM[n])h+='<option value="'+n+'">'+n+' ('+DEM[n]+')</option>'});
h+='</select></div><div class="hang">';BAC4.forEach(function(b){h+='<button data-lm-nhom="'+b+'">'+b+'</button>'});
h+='</div><div class="hang"><button data-lm="tho">So trước/sau</button><button data-lm="luoi">Hiện lưới</button><button data-lm="vl">Vật liệu: Mới</button></div><div id="lm-chon" class="nh"></div><div class="hang">';
BAC5.forEach(function(b){h+='<button data-lm-chon="'+b+'">'+b+'</button>'});
h+='</div><div id="lm-tg" class="nh"></div><div class="hang"><button class="phu" data-lm="copy">Copy cấu hình bậc</button></div><textarea id="lm-json" readonly hidden rows="5"></textarea></div>';
HD.nhom('mem').innerHTML=h;
function cauHinh(){var g={};dsMesh().forEach(function(o){var u=o.userData;if(u.bac!==MAY[u.ten])g[u.ten]=u.bac});g=Object.assign({},window.GHI_DE_CANH||{},g);return {bac_ghi_de:g,he_so:HE}}
window.CAU_HINH_BAC=cauHinh;window.NHOM_BAC=NH;
function lai(){window.DUNG_LAI({he_so:HE,tat:TAT,tho:THO,ghi_de:GD})}
function datBac(ten,b){if(b===INIT[ten])delete GD[ten];else GD[ten]=b}
function datLuoi(){S.traverse(function(o){if(o.isMesh&&o.material)[].concat(o.material).forEach(function(m){m.wireframe=LUOI})});var n=P.querySelector('[data-lm=luoi]');if(n)n.classList.toggle('bat',LUOI)}
function capNhat(){datLuoi();var tg=window.TAM_GIAC||0,e=$('lm-tg');if(!e)return;e.textContent='Tam giác: '+Math.round(tg/1000)+' nghìn / '+TRAN_TG/1000+' nghìn';e.style.color=tg>TRAN_TG?'#f55':'';
 $('lm-hev').textContent='×'+ten0(HE.toFixed(1));
 P.querySelectorAll('[data-lm-tat]').forEach(function(b){var t=TAT.indexOf(b.dataset.lmTat)>=0;b.classList.toggle('tat',t);b.textContent=(t?'✗ ':'✓ ')+b.dataset.lmTat});
 P.querySelector('[data-lm="tho"]').classList.toggle('tat',THO);
 var m=SEL&&dsMesh().filter(function(o){return o.userData.ten===SEL})[0];
 if(VIEN){S.remove(VIEN);VIEN=null}
 if(m){VIEN=new THREE.BoxHelper(m,0xffdd33);S.add(VIEN);$('lm-chon').textContent='Đang chọn: '+SEL+' · '+m.userData.bac+' · '+(m.userData.ly_do||'')}
 else $('lm-chon').textContent='Đang chọn: (bấm một khối trong cảnh)'}
window.LM_CAPNHAT=capNhat;
window.CHON=function(ten){SEL=ten;capNhat();return SEL};
window.DOI_BAC=function(b){if(!SEL)return false;datBac(SEL,b);lai();return true};
window.DOI_NHOM=function(nh,b){dsMesh().forEach(function(o){if(NH[o.userData.ten]===nh)datBac(o.userData.ten,b)});lai()};
var he=$('lm-he');he.addEventListener('input',function(){HE=+he.value;capNhat()});he.addEventListener('change',function(){HE=+he.value;lai()});
P.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;var d=b.dataset;
 if(d.lmTat){var i=TAT.indexOf(d.lmTat);if(i>=0)TAT.splice(i,1);else TAT.push(d.lmTat);lai()}
 else if(d.lmNhom)window.DOI_NHOM($('lm-nhom').value,d.lmNhom);
 else if(d.lmChon)window.DOI_BAC(d.lmChon);
 else if(d.lm==='tho'){THO=!THO;lai()}
 else if(d.lm==='luoi'){LUOI=!LUOI;datLuoi()}
 else if(d.lm==='vl'){window.DAT_VL(!window.VLM);b.textContent='Vật liệu: '+(window.VLM?'Mới':'Cũ');b.classList.toggle('tat',!window.VLM)}
 else if(d.lm==='copy'){var j=JSON.stringify(cauHinh()),t=$('lm-json'),hien=function(){t.hidden=false;t.value=j;t.focus();t.select()};
  try{navigator.clipboard.writeText(j).then(function(){t.hidden=true},hien)}catch(x){hien()}}});
var dx=0,dy=0,cv=R.domElement,rc=new THREE.Raycaster();
cv.addEventListener('pointerdown',function(e){dx=e.clientX;dy=e.clientY});
function chonTai(cx,cy){var r=cv.getBoundingClientRect();S.updateMatrixWorld(true);CUR.updateMatrixWorld();rc.setFromCamera(new THREE.Vector2((cx-r.left)/r.width*2-1,-((cy-r.top)/r.height)*2+1),CUR);
 var kq=rc.intersectObjects(dsMesh().filter(function(o){return o.visible}),false)[0];if(kq){SEL=kq.object.userData.ten;capNhat()}return SEL}
window.CHON_TAI=chonTai;
cv.addEventListener('pointerup',function(e){if(Math.abs(e.clientX-dx)+Math.abs(e.clientY-dy)<6)chonTai(e.clientX,e.clientY)});
capNhat()}
// ---- giao diện (HUD chung tools/hud_chung/hud.js) ----
var P=HD.P;(function(){var h='';
 var G=[];U.may.forEach(function(g){if(G.indexOf(g.nhom)<0)G.push(g.nhom)});
 h+='<div class="hang"><button data-tc="1">Toàn cảnh</button></div>';
 G.forEach(function(nm){h+='<details'+(nm===G[0]?' open':'')+'><summary>'+nm+'</summary><div class="hang">';U.may.forEach(function(g,i){if(g.nhom===nm)h+='<button data-goc="'+i+'">'+g.ten+'</button>'});h+='</div></details>'});
 if(U.mat_bang.length){h+='<div class="nh">Mặt bằng</div><div class="hang">';U.mat_bang.forEach(function(m,i){h+='<button data-mb="'+i+'">'+m.ten+'</button>'});h+='</div>'}
 HD.nhom('may').innerHTML=h;
 if(U.nhom.length){h='<div class="nh">Bật / tắt nhóm</div><div class="hang">';U.nhom.forEach(function(n){h+='<button data-nhom="'+n.ten+'"'+(n.bat===false?' class="tat"':'')+'>'+n.ten+'</button>'});HD.nhom('hien').innerHTML=h+'</div>'}
 h='<div class="nh">Ảnh</div><div class="hang"><button class="phu" data-png="1">Lưu PNG góc này</button></div>';
 if(G.length){h+='<div class="nh">Tờ khung (mọi góc của nhóm)</div><div class="hang">';G.forEach(function(nm){h+='<button class="phu" data-khung="'+nm+'">'+nm+'</button>'});h+='</div>'}
 HD.nhom('xuat').innerHTML=h+'<div class="hang"><button data-an="1">Ẩn giao diện (H)</button></div>';
 P.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;var d=b.dataset;
  if(d.goc||d.mb||d.tc)HD.dongDT();
  if(d.nhom)batNhom(d.nhom,b.classList.contains('tat'));else if(d.goc)diGoc(+d.goc);else if(d.mb)matBang(+d.mb);else if(d.tc)toanCanh();else if(d.png)luuPNG();else if(d.khung)luuKhung(d.khung);else if(d.an)document.body.classList.add('sach')})})();
// ---- Môi trường + Hậu kỳ + Hiển thị thêm + Preset (đủ 6 thẻ HUD chung, r187) ----
(function(){var L=S.children,HE=L.filter(function(o){return o.isHemisphereLight}),DI=L.filter(function(o){return o.isDirectionalLight}),PO=L.filter(function(o){return o.isPointLight});
HE.concat(DI,PO).forEach(function(o){o.userData.i0=o.intensity});
var D0=DI.slice().sort(function(a,b){return b.intensity-a.intensity})[0],tg0=D0?D0.target.position.clone():new THREE.Vector3(),v0=D0?D0.position.clone().sub(tg0):new THREE.Vector3(30,60,40),RD=v0.length();
var M0={nang:1,az:Math.round(Math.atan2(v0.x,v0.z)*180/Math.PI),el:Math.round(Math.asin(v0.y/RD)*180/Math.PI),troi:1,den:1,nen:'#'+S.background.getHexString(),suong:0,tm:'0',phoi:1,bloom:0},M=JSON.parse(JSON.stringify(M0));
var KIEU={ngay:M0,chieu:{nang:1.15,az:-75,el:12,troi:.55,den:1.2,nen:'#d9a070',suong:.15},dem:{nang:.18,el:45,troi:.3,den:1.8,nen:'#141a2c',suong:0}};
var comp=null,rp=null,bp=null,grid=null,khung=false,KH='xc_'+(document.title||'').trim();
function coComp(){if(comp){comp.setPixelRatio(R.getPixelRatio());comp.setSize(innerWidth,innerHeight)}}addEventListener('resize',coComp);
window.veKhung=function(){if(comp&&M.bloom>0){rp.camera=CUR;comp.render()}else R.render(S,CUR)};
window.anhPNG=function(){veKhung();return R.domElement.toDataURL('image/png')};
function $(i){return document.getElementById(i)}
function veUI(){['nang','az','el','troi','den','suong','phoi','bloom'].forEach(function(k){var e=$('mt-'+k);if(e){e.value=M[k];$('mt-'+k+'S').textContent=(+M[k]).toFixed(k==='az'||k==='el'?0:2)}});
 if($('mt-nen'))$('mt-nen').value=M.nen;if($('mt-tm'))$('mt-tm').value=M.tm}
function apM(){HE.forEach(function(o){o.intensity=o.userData.i0*M.troi});DI.forEach(function(o){o.intensity=o.userData.i0*M.nang});PO.forEach(function(o){o.intensity=o.userData.i0*M.den});
 if(D0){var a=M.az*Math.PI/180,e=M.el*Math.PI/180;D0.position.set(tg0.x+RD*Math.cos(e)*Math.sin(a),tg0.y+RD*Math.sin(e),tg0.z+RD*Math.cos(e)*Math.cos(a))}
 S.background=new THREE.Color(M.nen);S.fog=M.suong>0?new THREE.FogExp2(S.background.getHex(),M.suong*1.5/r):null;
 var T=[THREE.NoToneMapping,THREE.LinearToneMapping,THREE.ACESFilmicToneMapping,THREE.AgXToneMapping,THREE.NeutralToneMapping];R.toneMapping=T[+M.tm]||0;R.toneMappingExposure=M.phoi;
 if(M.bloom>0&&!comp&&THREE.EffectComposer){comp=new THREE.EffectComposer(R);rp=new THREE.RenderPass(S,CUR);comp.addPass(rp);bp=new THREE.UnrealBloomPass(new THREE.Vector2(innerWidth,innerHeight),M.bloom,.4,.85);comp.addPass(bp);comp.addPass(new THREE.OutputPass());coComp()}
 if(bp)bp.strength=M.bloom;veUI()}
window.datMoi=function(o){Object.assign(M,o||{});apM();return M};window.moiTruong=function(){return JSON.parse(JSON.stringify(M))};
window.trangThaiXem=function(){var c=CUR===cam?cam:null;return {moiTruong:moiTruong(),may:c?{p:c.position.toArray(),t:ctl.target.toArray(),fov:c.fov}:null}};
window.moTrangThai=function(t){if(!t)return false;if(t.moiTruong)datMoi(t.moiTruong);if(t.may){persp();cam.position.fromArray(t.may.p);ctl.target.fromArray(t.may.t);cam.fov=t.may.fov||50;cam.updateProjectionMatrix();ctl.update()}return true};
var o=function(id,nh,mn,mx,st){return '<div class="hang"><label>'+nh+'</label><input type="range" id="mt-'+id+'" min="'+mn+'" max="'+mx+'" step="'+st+'"><span class="so" id="mt-'+id+'S"></span></div>'};
HD.nhom('moi').innerHTML='<div class="nh">Kiểu sáng</div><div class="hang"><button data-mt="ngay">Ngày</button><button data-mt="chieu">Chiều</button><button data-mt="dem">Đêm</button></div>'
 +'<div class="nh">Nắng</div>'+o('nang','Sáng nắng',0,2.5,.01)+o('az','Hướng',-180,180,1)+o('el','Độ cao',5,90,1)
 +'<div class="nh">Trời, đèn, sương</div>'+o('troi','Ánh trời',0,2.5,.01)+o('den','Đèn trong cảnh',0,3,.01)+'<div class="hang"><label>Màu nền</label><input type="color" id="mt-nen"></div>'+o('suong','Sương',0,1,.01);
HD.nhom('hau').innerHTML='<div class="hang"><label>Tone</label><select id="mt-tm"><option value="0">Không (như ảnh chụp)</option><option value="1">Tuyến tính</option><option value="2">ACES</option><option value="3">AgX</option><option value="4">Neutral</option></select></div>'
 +o('phoi','Phơi sáng',.3,2.5,.01)+o('bloom','Bloom',0,1.5,.01)+'<div class="ghi">Phơi sáng chỉ có tác dụng khi Tone khác "Không"; kéo phơi sáng sẽ tự chuyển sang Tuyến tính.</div>';
HD.nhom('hien').insertAdjacentHTML('beforeend','<div class="nh">Lưới</div><div class="hang"><button data-hl="khung">Khung lưới</button><button data-hl="san">Lưới sàn 1 m</button></div>');
HD.nhom('xuat').insertAdjacentHTML('beforeend','<div class="nh">Preset (máy + môi trường + hậu kỳ)</div><div class="hang"><button data-ps="luu">Lưu</button><button data-ps="mo">Mở lại</button><button data-ps="tai">Tải JSON</button><button data-ps="goc">Về mặc định</button></div>');
HD.P.addEventListener('input',function(e){var id=e.target.id;if(id.indexOf('mt-')!==0)return;var k=id.slice(3);M[k]=(k==='nen'||k==='tm')?e.target.value:+e.target.value;if(k==='phoi'&&M.tm==='0')M.tm='1';apM()});
HD.P.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;var d=b.dataset;
 if(d.mt){M=JSON.parse(JSON.stringify(M0));Object.assign(M,KIEU[d.mt]);apM();HD.nhan('Kiểu sáng · '+b.textContent)}
 else if(d.hl==='khung'){khung=!khung;S.traverse(function(x){if(x.isMesh)x.material.wireframe=khung});b.classList.toggle('on',khung)}
 else if(d.hl==='san'){if(!grid){var n=Math.ceil(Math.max(B[1]-B[0],B[5]-B[4]))+2;grid=new THREE.GridHelper(n,n,0x7cc4ff,0x445566);grid.position.set(Math.round(cx),B[2]+.002,Math.round(cz));grid.visible=false;S.add(grid)}grid.visible=!grid.visible;b.classList.toggle('on',grid.visible)}
 else if(d.ps==='luu'){localStorage.setItem(KH,JSON.stringify(trangThaiXem()));HD.nhan('Đã lưu preset')}
 else if(d.ps==='mo'){var t=localStorage.getItem(KH);HD.nhan(t&&moTrangThai(JSON.parse(t))?'Đã mở preset':'Chưa có preset')}
 else if(d.ps==='tai'){var a=document.createElement('a');a.download='preset_xem.json';a.href=URL.createObjectURL(new Blob([JSON.stringify(trangThaiXem(),null,1)],{type:'application/json'}));a.click()}
 else if(d.ps==='goc'){M=JSON.parse(JSON.stringify(M0));apM();toanCanh()}});
veUI()})();
lamMem(P);HD.thongKe(S.children.filter(function(o){return o.isMesh}).length+' mesh');
U.nhom.forEach(function(n){if(n.bat===false)AN_NHOM[n.ten]=n.tt});ap();
addEventListener('resize',co);co();if(U.dau!=null&&U.may[U.dau])diGoc(U.dau);
if(HD.thoiTiet)HD.thoiTiet({scene:S,cam:function(){return CUR},THREE:THREE});(function ve(){CT.update();veKhung();requestAnimationFrame(ve)})();document.title=document.title+' ';window.SAN_SANG=1})();"""

CSS = 'html,body{margin:0;height:100%;overflow:hidden;background:#111;color:#ddd;font:13px system-ui,sans-serif;color-scheme:dark}'   # bảng điều khiển: tools/hud_chung/hud.js


def ui_canh(c):
    """phần giao diện đọc từ canh.json (tuỳ chọn, cảnh cũ không có thì trang như cũ):
    nhom: [{ten, tt:[tiền tố], bat?}] nút bật/tắt; may: [{nhom, ten, p, t, fov, an?}] góc đặt sẵn; mat_bang: [{ten, hop:[x0,x1,z0,z1], an}];
    bong: true = đổ bóng (chỉ trang xem); dau: chỉ số góc mở trang."""
    return dict(nhom=c.get('nhom') or [], may=c.get('may') or [], mat_bang=c.get('mat_bang') or [], bong=bool(c.get('bong')), dau=c.get('dau'))


def _hud_js():
    """HUD chung (dùng chung với skill B): cùng thư mục với file này (bản cài trong skill), không thấy thì <repo>/tools/hud_chung/hud.js."""
    aqui = pathlib.Path(__file__).resolve().parent
    for f in (aqui / 'hud.js', aqui.parent / 'hud_chung/hud.js'):
        if f.exists(): return f.read_text(encoding='utf8')
    raise FileNotFoundError('thiếu hud.js (tools/hud_chung/hud.js)')


def trang_html(c, sang='ngay', tieu_de='', artifact=False):
    """trang HTML tự chứa (nhúng three.js r187 qua tools/hud_chung/three187.py) để xoay xem bối cảnh: OrbitControls: kéo trái = xoay, kéo phải/Shift = dời, cuộn = gần/xa.
    Có mục nhom / may / mat_bang trong bối cảnh thì thêm bảng nút tiếng Việt (bật tắt nhóm, góc máy, mặt bằng trực giao, lưu PNG, tờ khung).
    artifact=True: three lấy từ jsDelivr (importmap) cho trang claude.ai."""
    T = _t187(); js = js_canh(c, sang)
    sc = lambda t: '<script>' + t.replace('</script', r'<\/script') + '</script>'
    t = tieu_de or c.get('ten', '')
    xem = XEM.replace('__BB__', json.dumps(hop_bao(c))).replace('__UI__', json.dumps(ui_canh(c), ensure_ascii=False)).replace('__TEN__', json.dumps(f'{t} · {len(c["khoi"])} khối', ensure_ascii=False))
    return ('<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>' + t + '</title>'
            '<style>' + CSS + '</style><body>'
            + sc(_hud_js()) + sc('window.XEM=1;') + T.code_cu(js) + T.code_cu(xem) + T.goi(artifact=artifact) + '</body></html>')


def kiem_trang(duong, w=1280, h=800):
    """mở trang HTML bằng playwright, bấm thử mọi góc máy, mặt bằng, nút nhóm, tờ khung -> dict {loi:[...], goc, mat_bang, nhom, khung_px}."""
    from playwright.sync_api import sync_playwright
    loi = []; ra = {}
    with sync_playwright() as pw:
        try: br = pw.chromium.launch(channel='msedge', args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        except Exception: br = pw.chromium.launch(channel='chrome', args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        pg = br.new_page(viewport=dict(width=w, height=h)); pg.on('pageerror', lambda e: loi.append(str(e)[:300]))
        pg.on('console', lambda m: m.type == 'error' and loi.append('console: ' + m.text[:300]))
        pg.goto(pathlib.Path(duong).resolve().as_uri(), timeout=180000); pg.wait_for_function('window.SAN_SANG===1', timeout=120000)
        pg.evaluate('window.HUD&&HUD.hienHet&&HUD.hienHet()')   # HUD chung: hiện mọi thẻ để bấm thử
        U = pg.evaluate('(' + '()=>{var n=document.querySelectorAll("[data-goc]").length,m=document.querySelectorAll("[data-mb]").length,k=document.querySelectorAll("[data-nhom]").length;return [n,m,k]' + '})()')
        ra['goc'], ra['mat_bang'], ra['nhom'] = U
        for i in range(U[0]): pg.evaluate(f'diGoc({i})')
        for i in range(U[1]): pg.evaluate(f'matBang({i})')
        for b in pg.query_selector_all('[data-nhom]'): b.click(); b.click()
        if pg.query_selector('[data-mt]'):   # Môi trường / Hậu kỳ / lưới / preset (đủ 6 thẻ)
            for b in pg.query_selector_all('[data-mt],[data-hl]'): b.click()
            for b in pg.query_selector_all('[data-hl]'): b.click()
            pg.evaluate("datMoi({tm:'3',phoi:1.3,bloom:.6,suong:.4,az:40,el:30});veKhung()")
            pg.click('[data-ps="luu"]'); pg.evaluate("datMoi({tm:'0',phoi:1,bloom:0,suong:0})"); pg.click('[data-ps="mo"]')
            ra['preset_mo_lai_dung'] = pg.evaluate("(function(){var m=moiTruong();return m.tm==='3'&&Math.abs(m.bloom-.6)<1e-6&&m.az===40})()")
            ra['png_bloom'] = len(pg.evaluate('anhPNG()')); pg.click('[data-ps="goc"]')
            ra['the'] = pg.evaluate("Array.from(document.querySelectorAll('#bang .hud-the button')).map(function(b){return b.dataset.the||b.textContent.trim()})")
        if pg.query_selector('.lm'):   # mục Độ mềm: bấm thử mọi nút, kéo hệ số, đổi nhóm, chọn khối, so trước/sau, copy
            n0 = pg.evaluate('window.TAM_GIAC')
            for b in pg.query_selector_all('[data-lm-tat]'): b.click(); b.click()
            luoi = pg.evaluate("(function(){var n=document.querySelector('[data-lm=luoi]');n.click();return n.classList.contains('bat')})()")
            if not luoi: loi.append('nut Hien luoi khong bat')
            pg.evaluate("document.querySelector('[data-lm=luoi]').click()")
            pg.evaluate("(function(){var e=document.getElementById('lm-he');e.value=0;e.dispatchEvent(new Event('change'));e.value=1;e.dispatchEvent(new Event('change'))})()")
            for o in pg.evaluate("Array.from(document.getElementById('lm-nhom').options).map(function(x){return x.value})"):
                pg.select_option('#lm-nhom', o)
                for b in pg.query_selector_all('[data-lm-nhom]'): b.click()
            pg.evaluate('window.DUNG_LAI({})')
            ten = pg.evaluate('(function(){var m=S.children.filter(function(o){return o.isMesh&&o.userData.bac})[0];return m&&m.userData.ten})()')
            if ten:
                pg.evaluate(f'CHON({json.dumps(ten)})')
                for b in pg.query_selector_all('[data-lm-chon]'): b.click()
            pg.click('[data-lm="tho"]'); pg.click('[data-lm="tho"]'); pg.click('[data-lm="vl"]'); pg.click('[data-lm="vl"]'); pg.click('[data-lm="copy"]')
            ra['do_mem'] = dict(tam_giac=int(n0), cau_hinh=len(pg.evaluate('Object.keys(window.CAU_HINH_BAC().bac_ghi_de)')))
        pg.evaluate('toanCanh()')
        nh = pg.evaluate('(function(){var b=document.querySelector("[data-khung]");return b?b.dataset.khung:null})()')
        if nh: ra['khung_px'] = len(pg.evaluate(f'toKhung({json.dumps(nh)})'))
        br.close()
    ra['loi'] = loi
    return ra


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    a = argparse.ArgumentParser(); a.add_argument('canh'); a.add_argument('khoa'); a.add_argument('ra')
    a.add_argument('--html', help='ghi trang xem 3D tương tác ra file này (không chụp ảnh)'); a.add_argument('--goc', default='truoc,cheo,tren,can'); a.add_argument('--an', default='', help='tên khối ẩn khi chụp, cách nhau dấu phẩy (tường/trần che cảnh trong nhà)'); a.add_argument('--may', action='append', default=[])
    a.add_argument('--dat', default='', help='chụp góc đặt sẵn trong mục "may" của bối cảnh: tên nhóm hoặc tên góc, cách nhau dấu phẩy; "*" = tất cả')
    a.add_argument('--vl-cu', action='store_true', help='vẽ vật liệu kiểu cũ (màu trơn, không texture theo vl) để so A/B')
    a.add_argument('--mat-bang', action='store_true', help='chụp mọi mặt bằng trực giao trong mục "mat_bang"')
    a.add_argument('--kiem', action='store_true', help='cùng --html: mở trang, bấm thử mọi nút, in lỗi JS')
    a.add_argument('--artifact', action='store_true', help='cùng --html: three lấy từ jsDelivr (cho trang claude.ai)')
    a.add_argument('--w', type=int, default=540); a.add_argument('--h', type=int, default=960); a.add_argument('--sang', default='ngay', choices=('ngay', 'dem'))
    g = a.parse_args()
    c = json.loads(pathlib.Path(g.canh).read_text(encoding='utf8'))[g.khoa]
    if g.vl_cu: c['vl_moi'] = False
    if g.html:
        pathlib.Path(g.html).write_text(trang_html(c, g.sang, artifact=g.artifact), encoding='utf8'); print('trang', g.html)
        if g.kiem:
            r = kiem_trang(g.html); print('kiểm trang:', json.dumps(r, ensure_ascii=False))
            if r['loi']: sys.exit(1)
        return
    may = [goc_tu_dong(c, t) for t in g.goc.split(',') if t] if not (g.may or g.dat or g.mat_bang) else []
    for i, s in enumerate(g.may):
        v = [float(t) for t in s.split(',')]; may.append(dict(ten=f'may{i + 1}', x=v[0], y=v[1], z=v[2], tx=v[3], ty=v[4], tz=v[5], fov=v[6] if len(v) > 6 else 70))
    chon = [t.strip() for t in g.dat.split(',') if t.strip()]
    for d in c.get('may') or []:
        if chon and ('*' in chon or d['nhom'] in chon or d['ten'] in chon):
            may.append(dict(ten=f"{d['nhom']}_{d['ten']}".replace(' ', '_'), x=d['p'][0], y=d['p'][1], z=d['p'][2], tx=d['t'][0], ty=d['t'][1], tz=d['t'][2], fov=d.get('fov', 60), an=d.get('an', [])))
    if g.mat_bang:
        for m in c.get('mat_bang') or []:
            x, z = (m['hop'][0] + m['hop'][1]) / 2, (m['hop'][2] + m['hop'][3]) / 2
            o = max((m['hop'][3] - m['hop'][2]) / 2, (m['hop'][1] - m['hop'][0]) / 2 * g.h / g.w) * 1.08
            may.append(dict(ten='mat_bang_' + m['ten'].replace(' ', '_'), x=x, y=200, z=z, tx=x, ty=0, tz=z, fov=60, o=o, an=m.get('an', [])))
    for m in may: m['an'] = list(m.get('an') or []) + [t for t in g.an.split(',') if t]
    out = pathlib.Path(g.ra); out.mkdir(parents=True, exist_ok=True)
    for m, im in zip(may, chup(c, may, g.w, g.h, g.sang)):
        p = out / f"{g.khoa}_{m['ten']}.png"; im.save(p); print('ảnh', p)


if __name__ == '__main__':
    main()
