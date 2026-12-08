"""Game đi dạo trong bối cảnh (dùng chung mọi map dựng bằng skill dung-boi-canh-tu-anh): trang HTML tự chứa (three.js r128 nhúng),
điều khiển người Gà R6 thật (tools/kit/ga_r6.py + tools/phim/nguoi_3d.js) đi trong canh.json.
  python -I -X utf8 tools/boi_canh/choi_canh.py <canh.json> <KHOÁ> <ra.html> [--anh-goc <thư mục ảnh tham chiếu>] [--sang ngay|dem] [--kiem]
Trong trang:
  - WASD / mũi tên: đi · Shift: chạy · Space: nhảy · bấm vào cảnh: khoá chuột (Esc nhả), hoặc kéo chuột: xoay · cuộn: gần/xa · V: đổi góc nhìn · E: mở/đóng cửa
  - 3 góc nhìn: ngôi 3 (sau lưng), ngôi 1 (POV mắt Gà), ngôi 2 (máy trước mặt nhìn lại Gà; A/D xoay người)
  - 3 chế độ cửa: Tự mở (lại gần là mở) · Phím E (tới cửa hiện chữ E) · Xuyên phòng (quả cầu tâm nhân vật, bán kính chỉnh bằng thanh trượt:
    khối nào chạm quả cầu thì tắt vẽ và đi xuyên được; khối dưới chân giữ nguyên để không rơi)
  - thẻ "Ảnh gốc": xem ảnh tham chiếu đã dùng để dựng (toàn màn, cạnh nhau với cảnh, chồng mờ)
Mục "an_choi": [tiền tố] khối ẩn hẳn trong game (vd Gà mẫu đo tỉ lệ). Cửa lấy từ mục "cua" của canh.json (tuỳ chọn): [{ten, lo:[x0,x1,y0,y1,z0,z1] ô cửa (hết bề dày tường), la:[tiền tố khối cánh có sẵn], doi: 2 cánh}].
Không có "la" thì công cụ tự tạo cánh gỗ. Va chạm: khối loai nen/cung/vat (trừ hop_xoay, tên có 'tham'), cửa đóng là khối đặc.
--kiem: mở trang bằng playwright, giả lập phím đi theo các chặng, in lỗi JS + vị trí; ra dict."""
import base64, io, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import xem_canh as XC

def _goc():   # gốc dự án có tools/kit/ga_r6.py (chạy từ tools/boi_canh hay từ bản cài trong .claude/skills đều tìm được)
    for d in [pathlib.Path.cwd(), *pathlib.Path.cwd().parents, *pathlib.Path(__file__).resolve().parents]:
        if (d / 'tools/kit/ga_r6.py').exists(): return d
    raise SystemExit('không thấy tools/kit/ga_r6.py: chạy lệnh trong thư mục dự án')


GOC = _goc()
CHIEU_CAO = 5.46


def _ga():
    sys.path.insert(0, str(GOC / 'tools/kit'))
    import ga_r6 as GA
    from PIL import Image
    b = io.BytesIO(); GA.nen().resize((1024, 512), Image.LANCZOS).save(b, 'WEBP', quality=90)
    mat = {'ga:nen': 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()}
    f = pathlib.Path(__file__).resolve().parent / 'mat_ga.png'   # mặt Tuan Emotion Face tre-em-01, nền trong suốt
    if f.exists(): mat['mat'] = 'data:image/png;base64,' + base64.b64encode(f.read_bytes()).decode()
    return GA.js_du_lieu() + (GOC / 'tools/phim/nguoi_3d.js').read_text(encoding='utf8'), mat


def anh_goc(thu_muc, canh_dai=1600):
    """[{ten, url}] ảnh tham chiếu thu nhỏ (JPEG) để nhúng."""
    from PIL import Image
    ra = []
    for p in sorted(pathlib.Path(thu_muc).glob('*')):
        if p.suffix.lower() not in ('.png', '.jpg', '.jpeg', '.webp'): continue
        im = Image.open(p).convert('RGB'); im.thumbnail((canh_dai, canh_dai), Image.LANCZOS)
        b = io.BytesIO(); im.save(b, 'JPEG', quality=82)
        ra.append(dict(ten=p.stem, url='data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()))
    return ra


def _khop(ten, tt):
    return any(ten == t or ten.startswith(t + '-') for t in tt)


def du_lieu_choi(c):
    """SOLID (0/1 theo thứ tự khối) + CUA (cửa có chỉ số khối cánh) cho JS."""
    cua = c.get('cua') or []
    la_all = [t for d in cua for t in d.get('la', [])]; bo = c.get('an_choi') or []
    solid = []
    for b in c['khoi']:
        t = b[9] if len(b) > 9 else {}
        solid.append(int(b[1] in ('nen', 'cung', 'vat') and t.get('hinh') != 'hop_xoay' and 'tham' not in b[0] and not _khop(b[0], la_all)) if not _khop(b[0], bo) else -1)   # -1 = ẩn hẳn trong game (vd Gà mẫu đo tỉ lệ)
    ra = []
    for d in cua:
        x0, x1, y0, y1, z0, z1 = d['lo']; doc_x = (x1 - x0) >= (z1 - z0)   # tường chạy theo X (mặt phẳng cửa vuông góc Z)
        a0, a1 = (x0, x1) if doc_x else (z0, z1); giua = (a0 + a1) / 2
        idx = [i for i, b in enumerate(c['khoi']) if _khop(b[0], d.get('la', []))]
        tam = lambda i: ((c['khoi'][i][2] + c['khoi'][i][3]) / 2) if doc_x else ((c['khoi'][i][6] + c['khoi'][i][7]) / 2)
        if d.get('doi'): canh = [dict(ban=a0, e=1, idx=[i for i in idx if tam(i) < giua], dai=giua - a0), dict(ban=a1, e=-1, idx=[i for i in idx if tam(i) >= giua], dai=a1 - giua)]
        else: canh = [dict(ban=a0, e=1, idx=idx, dai=a1 - a0)]
        ra.append(dict(ten=d['ten'], lo=d['lo'], doc_x=doc_x, tao=not idx, mau=d.get('mau', '7a5236'), canh=canh))
    return solid, ra


GAME = r"""(function(){
var S=window.S,D=__D__,UI=__UI__,REF=__REF__,MATG=__MAT__,H=__H__,RW=.9;
var R=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});R.setPixelRatio(Math.min(devicePixelRatio,2));document.getElementById('khung').appendChild(R.domElement);
var cam=new THREE.PerspectiveCamera(65,1,.05,3000);
// ---- khối: hộp bao + lưới ô để tra nhanh ----
var ME=S.children.filter(function(o){return o.isMesh}),N=ME.length,BX=[],SOL=D.solid,AN=new Uint8Array(N),AN_NHOM=new Uint8Array(N),DAU=new Int32Array(N),TEM=1;
ME.forEach(function(m,i){if(SOL[i]<0){m.visible=false;AN_NHOM[i]=1;SOL[i]=0}});
ME.forEach(function(m,i){var b=new THREE.Box3().setFromObject(m);BX.push([b.min.x,b.max.x,b.min.y,b.max.y,b.min.z,b.max.z])});
var CO=4,G={};function kc(i,j){return i+','+j}
function themO(k,b){for(var i=Math.floor(b[0]/CO);i<=Math.floor(b[1]/CO);i++)for(var j=Math.floor(b[4]/CO);j<=Math.floor(b[5]/CO);j++){var q=kc(i,j);(G[q]||(G[q]=[])).push(k)}}
BX.forEach(function(b,i){if(b[1]-b[0]<400&&b[5]-b[4]<400)themO(i,b)});
var LON=[];BX.forEach(function(b,i){if(!(b[1]-b[0]<400&&b[5]-b[4]<400))LON.push(i)});
function tra(x0,x1,z0,z1,f){TEM++;for(var k=0;k<LON.length;k++)f(LON[k]);for(var i=Math.floor(x0/CO);i<=Math.floor(x1/CO);i++)for(var j=Math.floor(z0/CO);j<=Math.floor(z1/CO);j++){var L=G[kc(i,j)];if(!L)continue;for(var n=0;n<L.length;n++){var q=L[n];if(DAU[q]===TEM)continue;DAU[q]=TEM;f(q)}}}
// ---- cửa ----
var CUA=D.cua.map(function(d){var lo=d.lo,y0=lo[2],c={d:d,goc:0,dich:0,mo:false,nhom:[],xc:(lo[0]+lo[1])/2,zc:(lo[4]+lo[5])/2};
 d.canh.forEach(function(k){var P=new THREE.Group();if(d.doc_x)P.position.set(k.ban,y0,c.zc);else P.position.set(c.xc,y0,k.ban);S.add(P);
  k.idx.forEach(function(i){var m=ME[i];S.remove(m);m.position.sub(P.position);P.add(m)});
  if(d.tao){var h=lo[3]-lo[2]-.05,M=new THREE.MeshStandardMaterial({color:parseInt(d.mau,16),roughness:.8}),day=.16,
    g=new THREE.Mesh(new THREE.BoxGeometry(d.doc_x?k.dai-.04:day,h,d.doc_x?day:k.dai-.04),M),nm=new THREE.Mesh(new THREE.SphereGeometry(.14,12,8),new THREE.MeshStandardMaterial({color:0xd9b44a,metalness:.6,roughness:.3}));
   if(d.doc_x){g.position.set(k.e*k.dai/2,h/2,0);nm.position.set(k.e*(k.dai-.4),h*.47,.16);var n2=nm.clone();n2.position.z=-.16;P.add(n2)}else{g.position.set(0,h/2,k.e*k.dai/2);nm.position.set(.16,h*.47,k.e*(k.dai-.4));var n2=nm.clone();n2.position.x=-.16;P.add(n2)}
   P.add(g,nm)}
  c.nhom.push({P:P,e:k.e})});return c});
function cuaDac(c){return Math.abs(c.goc)<.55}
// ---- người Gà R6 ----
var CH=GA_R6.chuan,V={sz:CH,mau:['ffe000','3b7dd8','2b3a55','222222'],ga:1},PP=NGUOI_3D(THREE,S,V,MATG);if(MATG.mat)doi_mat(PP,'mat');
var NV=new THREE.Group();S.add(NV);var hb=function(g){var b=new THREE.Box3().setFromObject(g);return b};
var Lc=CH[2][1],Tc=CH[1][1],KHOP=[];
PP.forEach(function(g,i){S.remove(g);var b=hb(g),cy=(b.min.y+b.max.y)/2,h=b.max.y-b.min.y;g.position.y-=cy;   // tâm phần về gốc nhóm
 var piv=new THREE.Group();piv.add(g);
 if(i===0){piv.position.set(0,Lc+Tc+h/2,0)}else if(i===1){piv.position.set(0,Lc+Tc/2,0)}
 else if(i<4){piv.position.set((i===2?-1:1)*CH[1][0]/4,Lc,0);g.position.y-=h/2}
 else{piv.position.set((i===4?-1:1)*(CH[1][0]/2+CH[i][0]/2),Lc+Tc-.02,0);g.position.y-=h/2-.0}
 NV.add(piv);KHOP.push(piv)});
var DAU_NV=KHOP[0];
// ---- trạng thái ----
var P={x:0,y:0,z:30,vy:0,dat:false,yaw:0},cy=0,cp=.35,kc3=13,kc2=9,lech2=0,CHE=0,CUA_KIEU=0,BK=6,K={},tg=0,buoc=0,QC=null,HIEN_QC=true;
var TEN_CHE=['Ngôi 3','Ngôi 1 (POV)','Ngôi 2'],TEN_CUA=['Tự mở','Phím E','Xuyên phòng'];
function hop(x,y,z){return [x-RW,x+RW,y,y+H,z-RW,z+RW]}
function cham(b,bo){var ra=[];tra(b[0],b[1],b[4],b[5],function(i){if(!SOL[i]||AN[i]||(bo&&bo[i]))return;var q=BX[i];if(q[0]<b[1]-1e-4&&q[1]>b[0]+1e-4&&q[2]<b[3]-1e-4&&q[3]>b[2]+1e-4&&q[4]<b[5]-1e-4&&q[5]>b[4]+1e-4)ra.push(q)});
 CUA.forEach(function(c){if(!cuaDac(c))return;var q=c.d.lo;if(q[0]<b[1]&&q[1]>b[0]&&q[2]<b[3]&&q[3]>b[2]&&q[4]<b[5]&&q[5]>b[4])ra.push(q)});return ra}
function ketKhoi(){var bo={},b=hop(P.x,P.y,P.z),co=0;tra(b[0],b[1],b[4],b[5],function(i){if(!SOL[i]||AN[i])return;var q=BX[i];if(q[0]<b[1]-1e-3&&q[1]>b[0]+1e-3&&q[2]<b[3]-1e-3&&q[3]>b[2]+.05&&q[4]<b[5]-1e-3&&q[5]>b[4]+1e-3){bo[i]=1;co=1}});return co?bo:null}
function diNgang(dx,dz,bo){var nx=P.x+dx,nz=P.z+dz,c=cham(hop(nx,P.y,nz),bo);if(!c.length){P.x=nx;P.z=nz;return true}
 var top=Math.max.apply(null,c.map(function(q){return q[3]}));if(top-P.y<=1.05&&top-P.y>0&&!cham(hop(nx,top+.002,nz),bo).length){P.y=top+.002;P.x=nx;P.z=nz;return true}return false}
function vatLy(dt,mx,mz,chay,nhay){var bo=ketKhoi(),tocdo,dx,dz;if(bo){var tp=-1e9;for(var i in bo)if(BX[i][3]-P.y<=1.05)tp=Math.max(tp,BX[i][3]);if(tp>P.y){P.y=tp+.002;P.vy=0;bo=ketKhoi()}}   // kẹt trong bậc thấp: đẩy lên mặt bậc
 tocdo=chay?26:14;dx=mx*tocdo*dt;dz=mz*tocdo*dt;
 if(dx)diNgang(dx,0,bo);if(dz)diNgang(0,dz,bo);
 if(nhay&&P.dat){P.vy=24;P.dat=false}
 P.vy-=70*dt;if(P.vy<-80)P.vy=-80;var ny=P.y+P.vy*dt,c=cham(hop(P.x,ny,P.z),bo);
 if(c.length){if(P.vy<0){P.y=Math.max.apply(null,c.map(function(q){return q[3]}))+.001;P.dat=true}else{P.y=Math.min.apply(null,c.map(function(q){return q[2]}))-H-.001}P.vy=0}else{P.y=ny;P.dat=false}
 if(P.y<-60){P.x=0;P.y=2;P.z=30;P.vy=0}}
// ---- quả cầu xuyên phòng ----
var MAY_MUON=null;function capNhatCau(){var cx=P.x,cyy=P.y+H/2,cz=P.z,r=BK,moi=new Uint8Array(N),tia=new Uint8Array(N);
 if(CUA_KIEU===2&&CHE!==1&&MAY_MUON){var hx=P.x,hy=P.y+4.6,hz=P.z,m=MAY_MUON,n=Math.ceil(Math.hypot(m[0]-hx,m[1]-hy,m[2]-hz)/.5);for(var k=1;k<n;k++){var u=k/n,px=hx+(m[0]-hx)*u,py=hy+(m[1]-hy)*u,pz=hz+(m[2]-hz)*u;tra(px-.3,px+.3,pz-.3,pz+.3,function(i){var q=BX[i];if(q[3]<=P.y+.35)return;if(px>q[0]-.3&&px<q[1]+.3&&py>q[2]-.3&&py<q[3]+.3&&pz>q[4]-.3&&pz<q[5]+.3)tia[i]=1})}}
 if(CUA_KIEU===2)tra(cx-r,cx+r,cz-r,cz+r,function(i){var q=BX[i];if(q[3]<=P.y+.35)return;var dx=Math.max(q[0]-cx,0,cx-q[1]),dy=Math.max(q[2]-cyy,0,cyy-q[3]),dz=Math.max(q[4]-cz,0,cz-q[5]);if(dx*dx+dy*dy+dz*dz<r*r)moi[i]=1});
 var so=0;for(var i=0;i<N;i++){if(moi[i])so++;if(moi[i]!==AN[i]){AN[i]=moi[i]}ME[i].visible=!AN[i]&&!AN_NHOM[i]&&!tia[i]}
 if(!QC){QC=new THREE.Group();QC.add(new THREE.Mesh(new THREE.SphereGeometry(1,32,20),new THREE.MeshBasicMaterial({color:0x66ccff,transparent:true,opacity:.07,depthWrite:false,side:THREE.DoubleSide})));var vg=new THREE.Mesh(new THREE.RingGeometry(.97,1,64),new THREE.MeshBasicMaterial({color:0x66ccff,transparent:true,opacity:.8,side:THREE.DoubleSide,depthWrite:false}));vg.rotation.x=-Math.PI/2;QC.add(vg);QC.vong=vg;S.add(QC)}   // mặt cầu mờ + vòng sáng trên sàn đúng bán kính
 QC.visible=CUA_KIEU===2&&HIEN_QC;QC.children[0].visible=cam.position.distanceTo(new THREE.Vector3(cx,cyy,cz))>r*1.02;QC.position.set(cx,cyy,cz);QC.scale.setScalar(r);var dv=Math.min(1,(H/2-.05)/r);QC.vong.position.y=-dv;QC.vong.scale.setScalar(Math.sqrt(Math.max(0,1-dv*dv)));return so}
// ---- cửa: mở / đóng ----
var GAN=null;
function capNhatCua(dt){GAN=null;var gn=1e9;
 CUA.forEach(function(c){var lo=c.d.lo,dx=P.x-c.xc,dz=P.z-c.zc,d=Math.sqrt(dx*dx+dz*dz),cung=P.y>lo[2]-1.5&&P.y<lo[3]-1;
  if(cung&&d<gn&&d<5){gn=d;GAN=c}
  if(CUA_KIEU!==1){if(cung&&d<4.6&&!c.mo)moCua(c,true);else if((!cung||d>7)&&c.mo&&!trongO(c))moCua(c,false)}
  var dich=c.mo?c.dich:0;c.goc+=Math.sign(dich-c.goc)*Math.min(Math.abs(dich-c.goc),dt*3.2);
  c.nhom.forEach(function(k){var th=c.goc*k.e;k.P.rotation.y=c.d.doc_x?-th:th})});
 var e=document.getElementById('phimE');if(CUA_KIEU===1&&GAN){e.style.display='block';e.innerHTML='<b>E</b> '+(GAN.mo?'đóng':'mở')+' '+GAN.d.ten}else e.style.display='none'}
function trongO(c){var lo=c.d.lo,b=hop(P.x,P.y,P.z);return lo[0]<b[1]&&lo[1]>b[0]&&lo[4]<b[5]&&lo[5]>b[4]&&lo[2]<b[3]&&lo[3]>b[2]}
function moCua(c,mo){if(!mo&&trongO(c))return;if(mo){var w=c.d.doc_x?(P.z>c.zc?-1:1):(P.x>c.xc?-1:1);c.dich=w*Math.PI/2*.94}c.mo=mo}
// ---- máy quay ----
var tmp=new THREE.Vector3();
function dacTai(x,y,z){var bi=false;tra(x-.25,x+.25,z-.25,z+.25,function(i){if(bi||!SOL[i]||AN[i]||AN_NHOM[i])return;var q=BX[i];if(x>q[0]-.2&&x<q[1]+.2&&y>q[2]-.2&&y<q[3]+.2&&z>q[4]-.2&&z<q[5]+.2)bi=true});return bi}
function keoMay(tx,ty,tz,x,y,z){MAY_MUON=[x,y,z];if(CUA_KIEU===2)return [x,y,z];var n=Math.ceil(Math.hypot(x-tx,y-ty,z-tz)/.3),lx=tx,ly=ty,lz=tz;for(var k=1;k<=n;k++){var u=k/n,px=tx+(x-tx)*u,py=ty+(y-ty)*u,pz=tz+(z-tz)*u;if(dacTai(px,py,pz))break;lx=px;ly=py;lz=pz}return [lx,ly,lz]}
function datMay(){var hx=P.x,hy=P.y+4.6,hz=P.z;DAU_NV.visible=CHE!==1;
 if(CHE===1){var fx=-Math.sin(cy)*Math.cos(cp),fy=-Math.sin(cp),fz=-Math.cos(cy)*Math.cos(cp);cam.position.set(hx-Math.sin(cy)*.35,P.y+4.85,hz-Math.cos(cy)*.35);cam.lookAt(cam.position.x+fx,cam.position.y+fy,cam.position.z+fz);cam.fov=75}
 else if(CHE===0){var r=kc3,x=hx+Math.sin(cy)*Math.cos(cp)*r,y=hy+Math.sin(cp)*r,z=hz+Math.cos(cy)*Math.cos(cp)*r,q=keoMay(hx,hy,hz,x,y,z);cam.position.set(q[0],q[1],q[2]);cam.lookAt(hx,hy,hz);cam.fov=60}
 else{var a=P.yaw+lech2,r=kc2,x=hx-Math.sin(a)*r,y=hy+1.2+Math.sin(cp*.6)*r*.4,z=hz-Math.cos(a)*r,q=keoMay(hx,hy,hz,x,y,z);cam.position.set(q[0],q[1],q[2]);cam.lookAt(hx,hy-.3,hz);cam.fov=60}
 cam.updateProjectionMatrix()}
// ---- vòng chạy ----
function buocGa(dt,phim){var f=0,s=0,quay=0;if(phim.w)f+=1;if(phim.s)f-=1;if(phim.d)s+=1;if(phim.a)s-=1;var mx=0,mz=0,dang=false;
 if(CHE===2){P.yaw-=s*2.6*dt;if(f){mx=-Math.sin(P.yaw)*f;mz=-Math.cos(P.yaw)*f;dang=true}}
 else{var fx=-Math.sin(cy),fz=-Math.cos(cy),rx=Math.cos(cy),rz=-Math.sin(cy);mx=fx*f+rx*s;mz=fz*f+rz*s;var l=Math.hypot(mx,mz);if(l>0){mx/=l;mz/=l;dang=true;
  if(CHE===1)P.yaw=cy;else{var dich=Math.atan2(-mx,-mz),d=dich-P.yaw;d=Math.atan2(Math.sin(d),Math.cos(d));P.yaw+=d*Math.min(1,dt*12)}}else if(CHE===1)P.yaw=cy}
 vatLy(dt,mx,mz,phim.shift,phim.space);
 tg+=dt;buoc=dang&&P.dat?buoc+dt*(phim.shift?13:9):buoc*.8;var g=Math.sin(buoc)*(dang?.8:0);
 KHOP[2].rotation.x=g;KHOP[3].rotation.x=-g;KHOP[4].rotation.x=-g*.9;KHOP[5].rotation.x=g*.9;
 NV.position.set(P.x,P.y,P.z);NV.rotation.y=P.yaw}
function phimNay(){return {w:K.KeyW||K.ArrowUp,s:K.KeyS||K.ArrowDown,a:K.KeyA||K.ArrowLeft,d:K.KeyD||K.ArrowRight,shift:K.ShiftLeft||K.ShiftRight,space:K.Space}}
var SO_AN=0,t0=performance.now(),fps=60;
function lap(){var t=performance.now(),dt=Math.min(.05,(t-t0)/1000);t0=t;fps=fps*.95+(1/Math.max(dt,1e-3))*.05;
 var ph=phimNay();for(var k=0;k<2;k++)buocGa(dt/2,ph);capNhatCua(dt);SO_AN=capNhatCau();datMay();R.render(S,cam);ghiTT();requestAnimationFrame(lap)}
function ghiTT(){document.getElementById('tt').textContent=(P.y>11?'Tầng 2':'Tầng 1')+' · x '+P.x.toFixed(1)+' z '+P.z.toFixed(1)+' · cao '+P.y.toFixed(1)+(CUA_KIEU===2?' · ẩn '+SO_AN+' khối':'')+' · '+Math.round(fps)+' khung/s'}
function coGian(){var k=document.getElementById('khung'),W=k.clientWidth,Hh=k.clientHeight;R.setSize(W,Hh);cam.aspect=W/Hh;cam.updateProjectionMatrix()}
addEventListener('resize',coGian);
// ---- phím, chuột ----
addEventListener('keydown',function(e){if(e.target.tagName==='INPUT')return;K[e.code]=true;
 if(e.code==='KeyV')doiChe((CHE+1)%3);if(e.code==='KeyE'&&GAN)moCua(GAN,!GAN.mo);if(e.code==='Space'||e.code.indexOf('Arrow')===0)e.preventDefault()});
addEventListener('keyup',function(e){K[e.code]=false});addEventListener('blur',function(){K={}});
var cv=R.domElement,keo=null;cv.addEventListener('click',function(){if(cv.requestPointerLock&&!document.pointerLockElement)try{cv.requestPointerLock()}catch(e){}});
function xoay(dx,dy){if(CHE===2){lech2-=dx*.004;lech2=Math.max(-1.4,Math.min(1.4,lech2));cp+=dy*.003}else{cy-=dx*.0035;cp+=dy*.003*(CHE===1?1:1)}cp=Math.max(CHE===1?-1.3:-.35,Math.min(CHE===1?1.3:1.25,cp))}
document.addEventListener('mousemove',function(e){if(document.pointerLockElement===cv)xoay(e.movementX,e.movementY);else if(keo){xoay(e.clientX-keo[0],e.clientY-keo[1]);keo=[e.clientX,e.clientY]}});
cv.addEventListener('mousedown',function(e){keo=[e.clientX,e.clientY]});addEventListener('mouseup',function(){keo=null});
cv.addEventListener('wheel',function(e){e.preventDefault();var f=e.deltaY>0?1.12:1/1.12;kc3=Math.max(3,Math.min(45,kc3*f));kc2=Math.max(3,Math.min(30,kc2*f))},{passive:false});
// ---- bảng ----
function doiChe(i){CHE=i;document.querySelectorAll('[data-che]').forEach(function(b){b.classList.toggle('chon',+b.dataset.che===i)});if(i===1)cp=0;else if(cp<-.35)cp=.3}
function doiCua(i){CUA_KIEU=i;document.querySelectorAll('[data-cua]').forEach(function(b){b.classList.toggle('chon',+b.dataset.cua===i)});document.getElementById('khBK').style.display=i===2?'block':'none'}
var B=document.getElementById('bang'),h='<button id="mo" onclick="this.parentNode.classList.toggle(\'thu\')">☰ Bảng điều khiển</button>';
h+='<div class="nh">Góc nhìn (phím V)</div><div class="hang">'+TEN_CHE.map(function(t,i){return '<button data-che="'+i+'">'+t+'</button>'}).join('')+'</div>';
h+='<div class="nh">Cửa</div><div class="hang">'+TEN_CUA.map(function(t,i){return '<button data-cua="'+i+'">'+t+'</button>'}).join('')+'</div>';
h+='<div id="khBK"><div class="nh">Bán kính quả cầu: <b id="soBK">6</b> stud</div><input id="bk" type="range" min="1.5" max="40" step=".5" value="6" style="width:100%"><label style="font-size:12px"><input id="hqc" type="checkbox" checked> hiện quả cầu</label></div>';
if(UI.nhom.length)h+='<div class="nh">Ẩn / hiện nhóm</div><div class="hang">'+UI.nhom.map(function(g,i){return '<button data-nhom="'+i+'">'+g.ten+'</button>'}).join('')+'</div>';
if(REF.length)h+='<div class="nh">So với ảnh gốc</div><div class="hang"><button id="moRef" class="phu">🖼 Ảnh gốc ('+REF.length+')</button></div>';
h+='<div class="nh">Phím</div><div class="huong">WASD / mũi tên: đi · Shift: chạy · Space: nhảy<br>Bấm vào cảnh: khoá chuột (Esc nhả) hoặc kéo chuột: xoay<br>Cuộn: gần / xa · V: đổi góc · E: mở cửa (chế độ Phím E)<br>Ngôi 2: A/D xoay người, chuột lệch máy</div><div class="hang"><button id="veDau">↺ Về cổng</button></div>';
B.innerHTML=h;
B.querySelectorAll('[data-che]').forEach(function(b){b.onclick=function(){doiChe(+b.dataset.che);b.blur()}});
B.querySelectorAll('[data-cua]').forEach(function(b){b.onclick=function(){doiCua(+b.dataset.cua);b.blur()}});
B.querySelectorAll('[data-nhom]').forEach(function(b){b.onclick=function(){var g=UI.nhom[+b.dataset.nhom],tat=!b.classList.contains('tat');b.classList.toggle('tat',tat);
 ME.forEach(function(m,i){if(g.tt.some(function(t){return m.name===t||m.name.indexOf(t+'-')===0}))AN_NHOM[i]=tat?1:0});b.blur()}});
var bk=document.getElementById('bk');bk.oninput=function(){BK=+bk.value;document.getElementById('soBK').textContent=BK};
document.getElementById('hqc').onchange=function(e){HIEN_QC=e.target.checked};
document.getElementById('veDau').onclick=function(){P.x=0;P.y=1;P.z=30;P.vy=0;P.yaw=0;cy=0;this.blur()};
// ---- ảnh gốc ----
var O=document.getElementById('goc'),OI=document.getElementById('gocAnh'),KIEU='toan',CHON=0;
function veRef(){OI.src=REF[CHON].url;document.querySelectorAll('[data-ref]').forEach(function(b){b.classList.toggle('chon',+b.dataset.ref===CHON)});
 O.className='kieu-'+KIEU;document.body.classList.toggle('canh-nhau',KIEU==='canh'&&O.style.display==='flex');document.getElementById('mo_do').style.display=KIEU==='chong'?'inline':'none';
 OI.style.opacity=KIEU==='chong'?document.getElementById('do_mo').value:1;coGian()}
if(REF.length){document.getElementById('gocTab').innerHTML=REF.map(function(r,i){return '<button data-ref="'+i+'">'+(i+1)+'. '+r.ten+'</button>'}).join('')+
 '<span class="gach"></span><button data-k="toan">Toàn màn</button><button data-k="canh">Cạnh nhau</button><button data-k="chong">Chồng mờ</button><span id="mo_do"> độ mờ <input id="do_mo" type="range" min=".1" max="1" step=".05" value=".5"></span><button id="dongRef">✕ Đóng</button>';
 document.getElementById('moRef').onclick=function(){O.style.display='flex';veRef();this.blur()};
 document.getElementById('dongRef').onclick=function(){O.style.display='none';document.body.classList.remove('canh-nhau');coGian()};
 O.querySelectorAll('[data-ref]').forEach(function(b){b.onclick=function(){CHON=+b.dataset.ref;veRef()}});
 O.querySelectorAll('[data-k]').forEach(function(b){b.onclick=function(){KIEU=b.dataset.k;veRef()}});
 document.getElementById('do_mo').oninput=veRef}
// ---- cho kiểm bằng máy ----
window.GAME={P:P,CUA:CUA,dat:function(x,y,z,yaw){P.x=x;P.y=y;P.z=z;P.vy=0;if(yaw!=null){P.yaw=yaw;cy=yaw}},che:doiChe,cua:doiCua,banKinh:function(r){BK=r;bk.value=r},
 moPhong:function(phim,giay,yaw){if(yaw!=null)cy=yaw;var n=Math.round(giay*60);for(var k=0;k<n;k++){buocGa(1/60,phim);capNhatCua(1/60);SO_AN=capNhatCau()}datMay();R.render(S,cam);return {x:P.x,y:P.y,z:P.z,dat:P.dat,an:SO_AN}},
 chamTen:function(x,y,z){var b=hop(x,y,z),ra=[];tra(b[0],b[1],b[4],b[5],function(i){if(!SOL[i]||AN[i])return;var q=BX[i];if(q[0]<b[1]&&q[1]>b[0]&&q[2]<b[3]&&q[3]>b[2]+.05&&q[4]<b[5]&&q[5]>b[4])ra.push(ME[i].name)});return ra},
 ve:function(){datMay();R.render(S,cam);return R.domElement.toDataURL('image/png')},ket:function(){return ketKhoi()!==null},
 moRef:function(i,k){O.style.display='flex';CHON=i;KIEU=k;veRef()},dongRef:function(){document.getElementById('dongRef').click()}};
doiChe(0);doiCua(0);coGian();P.y=1;vatLy(1/60,0,0,false,false);requestAnimationFrame(lap);window.SAN_SANG=1})();"""

CSS = XC.CSS + ('#khung{position:fixed;inset:0}body.canh-nhau #khung{left:50%}'
                'button.chon{background:#2f6d4a;border-color:#5a9}.huong{font-size:11.5px;color:#aab;line-height:1.5}'
                '#phimE{display:none;position:fixed;left:50%;top:62%;transform:translateX(-50%);background:#000c;padding:8px 14px;border-radius:8px;font-size:15px;pointer-events:none}'
                '#phimE b{display:inline-block;background:#eee;color:#111;border-radius:5px;padding:2px 9px;margin-right:6px}'
                '#tt{position:fixed;left:10px;bottom:8px;background:#000a;padding:4px 9px;border-radius:6px;font-size:12px;pointer-events:none}'
                '#goc{display:none;position:fixed;inset:0;background:#0b0d10f2;flex-direction:column;z-index:5}'
                '#goc.kieu-canh{right:50%;border-right:2px solid #456}#goc.kieu-chong{background:transparent;pointer-events:none}'
                '#goc.kieu-chong #gocTab{pointer-events:auto;background:#000c}#gocTab{display:flex;flex-wrap:wrap;gap:4px;padding:6px}'
                '#gocTab .gach{width:12px}#gocKhung{flex:1;min-height:0;display:flex;align-items:center;justify-content:center;padding:4px}'
                '#gocAnh{max-width:100%;max-height:100%;object-fit:contain}#goc.kieu-chong #gocAnh{width:100%;height:100%;object-fit:fill}')


def trang_choi(c, sang='ngay', ref=(), tieu_de=''):
    th = XC._three()
    if not th.exists():
        import urllib.request; th.parent.mkdir(parents=True, exist_ok=True); th.write_bytes(urllib.request.urlopen(XC.CDN, timeout=60).read())
    solid, cua = du_lieu_choi(c)
    js_ga, mat = _ga()
    sc = lambda t: '<script>' + t.replace('</script', r'<\/script') + '</script>'
    t = tieu_de or c.get('ten', '')
    g = (GAME.replace('__D__', json.dumps(dict(solid=solid, cua=cua), ensure_ascii=False)).replace('__UI__', json.dumps(XC.ui_canh(c), ensure_ascii=False))
         .replace('__REF__', json.dumps(list(ref), ensure_ascii=False)).replace('__MAT__', json.dumps(mat)).replace('__H__', str(CHIEU_CAO - .06)))
    return ('<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Chơi · ' + t + '</title>'
            '<style>' + CSS + '</style><body><div id="khung"></div>'
            f'<div id="n"><b>{t}</b> · điều khiển Gà R6 · {len(c["khoi"])} khối · {len(cua)} cửa</div><div id="tt"></div><div id="phimE"></div>'
            '<div id="bang"></div><div id="goc"><div id="gocTab"></div><div id="gocKhung"><img id="gocAnh" alt="ảnh gốc"></div></div>'
            + sc(th.read_text(encoding='utf8')) + sc('window.XEM=1;') + sc(XC.js_canh(c, sang)) + sc(js_ga) + sc(g) + '</body></html>')


def kiem_choi(duong, chang, w=1280, h=800, anh=None):
    """mở trang, chạy các chặng [{ten, dat?:[x,y,z,yaw], phim:{w..}, giay, yaw?, che?, cua?, bk?}] bằng GAME.moPhong (giả lập phím, 60 bước/giây).
    anh = thư mục: lưu ảnh cuối mỗi chặng. Ra {loi, chang:[{ten, x, y, z, dat, an, ket}], cua}."""
    from playwright.sync_api import sync_playwright
    loi = []; ra = []
    with sync_playwright() as pw:
        try: br = pw.chromium.launch(channel='msedge', args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        except Exception: br = pw.chromium.launch(channel='chrome', args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        pg = br.new_page(viewport=dict(width=w, height=h)); pg.on('pageerror', lambda e: loi.append(str(e)[:300]))
        pg.on('console', lambda m: m.type == 'error' and loi.append('console: ' + m.text[:300]))
        pg.goto(pathlib.Path(duong).resolve().as_uri(), timeout=180000); pg.wait_for_function('window.SAN_SANG===1', timeout=120000)
        pg.wait_for_timeout(1500)
        for i, s in enumerate(chang):
            if 'che' in s: pg.evaluate(f'GAME.che({s["che"]})')
            if 'cua' in s: pg.evaluate(f'GAME.cua({s["cua"]})')
            if 'bk' in s: pg.evaluate(f'GAME.banKinh({s["bk"]})')
            if 'dat' in s: pg.evaluate(f'GAME.dat({",".join(map(str, s["dat"]))})')
            if 'ref' in s: pg.evaluate(f'GAME.moRef({s["ref"][0]},{json.dumps(s["ref"][1])})')
            r = pg.evaluate(f'GAME.moPhong({json.dumps(s.get("phim", {}))},{s.get("giay", 0)},{json.dumps(s.get("yaw"))})')
            r['ket'] = pg.evaluate('GAME.ket()'); r['ten'] = s['ten']; ra.append(r)
            if anh:
                pathlib.Path(anh).mkdir(parents=True, exist_ok=True)
                pg.wait_for_timeout(150); pg.screenshot(path=str(pathlib.Path(anh) / f'{i:02d}_{s["ten"]}.png'))
            if 'ref' in s: pg.evaluate('GAME.dongRef()')
        cua = pg.evaluate('GAME.CUA.map(function(c){return [c.d.ten,c.mo,+c.goc.toFixed(2)]})')
        br.close()
    return dict(loi=loi, chang=ra, cua=cua)


def main():
    a = sys.argv[1:]
    if len(a) < 3: print(__doc__); sys.exit(2)
    lay = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    c = json.loads(pathlib.Path(a[0]).read_text(encoding='utf8'))[a[1]]
    ref = anh_goc(lay('--anh-goc')) if lay('--anh-goc') else []
    out = pathlib.Path(a[2]); out.write_text(trang_choi(c, lay('--sang', 'ngay'), ref), encoding='utf8')
    print(out, round(out.stat().st_size / 1e6, 2), 'MB', len(ref), 'ảnh gốc', len(c.get('cua') or []), 'cửa')
    if '--kiem' in a:
        r = kiem_choi(out, [dict(ten='dung_yen', giay=1)])
        print(json.dumps(r, ensure_ascii=False)); sys.exit(1 if r['loi'] else 0)


if __name__ == '__main__':
    main()
