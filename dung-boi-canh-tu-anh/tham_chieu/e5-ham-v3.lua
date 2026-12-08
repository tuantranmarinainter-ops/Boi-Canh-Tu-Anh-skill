-- Hàm v3 dùng chung — ĐÃ nằm trong ServerStorage.E5 của TuantestMapKITBao.rbxl (chèn trước "return E").
-- File này là BẢN SAO để khôi phục nếu mất E5. Cần K=require(ServerStorage.MapKit), M=Enum.Material, C=Color3.fromHex đã khai báo ở đầu E5.
-- Thứ tự tham số E.B: name,x0,x1,y0,y1,z0,z1,hex,mat,par.   E.Cy: name,cx,cz,y0,y1,diam,hex,mat,par.   E.Bar: name,ax,ay,az,bx,by,bz,thick,hex,mat,par.

-- ván dọc quanh trụ: n thanh mảnh bán kính r, cao y0..y1 (tâm cx,cz)
function E.Van(cx,cz,y0,y1,r,n,hex,mat,par)
  for i=0,n-1 do local a=i*2*math.pi/n; local x,z=cx+r*math.cos(a),cz+r*math.sin(a)
    E.Bar("van"..i,x,y0,z,x,y1,z,0.1,hex or "#3d2c1c",mat or M.Wood,par) end
end
-- đai sắt quanh trụ đường kính d tại độ cao y + dinh đinh tán
function E.Dai(cx,cz,y,d,dinh,hex,par)
  E.Cy("dai",cx,cz,y,y+0.5,d,hex or "#2d3036",M.Metal,par)
  for k=0,(dinh or 8)-1 do local a=k*2*math.pi/(dinh or 8); local x,z=cx+(d/2)*math.cos(a),cz+(d/2)*math.sin(a)
    E.B("dinh",x-0.2,x+0.2,y+0.1,y+0.4,z-0.2,z+0.2,"#14161a",M.Metal,par) end
end
-- thùng gỗ trụ có 2 vành sắt
function E.Thung(x,z,y0,h,d,hex,par)
  E.Cy("thung",x,z,y0,y0+h,d,hex or "#8a6a44",M.Wood,par)
  E.Cy("vanh1",x,z,y0+h*0.17,y0+h*0.17+0.25,d+0.1,"#2d3036",M.Metal,par)
  E.Cy("vanh2",x,z,y0+h*0.73,y0+h*0.73+0.25,d+0.1,"#2d3036",M.Metal,par)
end
-- hàng rào nan theo X từ x0..x1 tại z, cao h
function E.Rao(x0,x1,z,h,hex,par)
  hex=hex or "#6b4a2b"; local x=x0
  while x<=x1 do E.B("nan",x-0.2,x+0.2,0,h,z-0.15,z+0.15,hex,M.Wood,par); x+=1.2 end
  E.B("thanh1",x0,x1,h*0.3,h*0.3+0.3,z-0.2,z+0.2,hex,M.Wood,par)
  E.B("thanh2",x0,x1,h*0.7,h*0.7+0.3,z-0.2,z+0.2,hex,M.Wood,par)
end
-- thông 3 tầng, k = hệ số to
function E.Thong3(x,z,k,par)
  k=k or 1
  E.Cy("thanC",x,z,0,3*k,1.2*k,"#3a2a1a",M.Wood,par)
  E.Cy("thongA",x,z,3*k,8*k,7*k,"#1f4a30",M.Grass,par)
  E.Cy("thongB",x,z,8*k,12*k,5*k,"#1f4a30",M.Grass,par)
  E.Cy("thongC",x,z,12*k,15.5*k,3*k,"#235336",M.Grass,par)
end
-- chuỗi xích dọc X từ x0..x1 tại (y,z)
function E.Xich(x0,x1,z,y,par)
  local i=0; local x=x0
  while x<=x1 do local sz=(i%2==0) and 0.4 or 0.25
    E.B("xich",x-0.25,x+0.25,y,y+0.18,z-sz/2,z+sz/2,(i%2==0) and "#2d3036" or "#4a4d52",M.Metal,par); x+=0.6; i+=1 end
end
-- khối sáng Neon + đèn (hộp x0..z1)
function E.Neon(name,x0,x1,y0,y1,z0,z1,hex,range,br,par)
  local p=E.B(name,x0,x1,y0,y1,z0,z1,hex,M.Neon,par)
  local l=Instance.new("PointLight",p); l.Color=C(hex); l.Range=range or 16; l.Brightness=br or 2; return p
end
-- nắp hầm mở: bản lề tại (hx,hy,hz) cục bộ, rộng w (x), dài l (z), mở deg độ (100 = dựng gần đứng)
function E.NapMo(hx,hy,hz,w,l,deg,hex,par)
  local hin=CFrame.new(E.ox+hx,hy,hz)*CFrame.Angles(math.rad(-deg),0,0); E.n+=4
  K.box(par or E.cur,"nap",Vector3.new(w,0.4,l),hin*CFrame.new(0,0.2,l/2),C(hex or "#4a3524"),M.WoodPlanks)
  for i,z in ipairs{l*0.2,l*0.8} do K.box(par or E.cur,"dai-nap"..i,Vector3.new(w+0.1,0.12,0.5),hin*CFrame.new(0,0.46,z),C("#2d3036"),M.Metal) end
  K.box(par or E.cur,"ban-le",Vector3.new(w,0.35,0.35),CFrame.new(E.ox+hx,hy,hz),C("#2d3036"),M.Metal)
end
