-- MẪU v3: tháp nước (Workspace.Ep5T/04d_v3). Chạy bằng mcp__Roblox_Studio__execute_luau (datamodel_type "Edit").
-- Dùng module ServerStorage.E5 (đã có hàm v3: Van, Dai, Thung, Rao, Thong3, Xich, Neon, NapMo).
-- Số đo lấy từ ẢNH Codex, mốc tỉ lệ: cả tháp cao 31 stud (đất → đỉnh chuông). Thứ tự E.B là x0,x1,y0,y1,z0,z1.
local E=require(game.ServerStorage.E5:Clone())          -- BẮT BUỘC Clone (require bị cache)
local root=workspace.Ep5T
local old=root:FindFirstChild("04d_v3") if old then old:Destroy() end
local f=Instance.new("Folder") f.Name="04d_v3" f.Parent=root
local X0=2500
E.cur=f E.ox=X0
local M=Enum.Material
local W,D="#8a6a44","#2d3036"
local function mk(name,size,cf,col,mat,tr,shape) -- phần tử riêng (xoay, Ball, Neon...)
  local p=Instance.new("Part") p.Name=name p.Anchored=true p.Size=size p.CFrame=cf p.Color=Color3.fromHex(col)
  p.Material=mat or M.SmoothPlastic p.Transparency=tr or 0 if shape then p.Shape=shape end p.Parent=f return p end

-- nền + phiến đá
E.B("san",-45,60,-0.2,0,-45,30,"#4f3d2e",M.Ground)
for i,s in ipairs{{-12,14,3,2},{-3,16,3.5,2.2},{12,15,3,2}} do E.B("phien"..i,s[1]-s[3]/2,s[1]+s[3]/2,0,0.15,s[2]-s[4]/2,s[2]+s[4]/2,"#6f6c68",M.Slate) end
-- bệ đá 3 lớp + mũ
E.B("be1",-7,7,0,1.2,-7,7,"#8d8f94",M.Slate)
E.B("be2",-6.9,6.9,1.2,2.4,-6.9,6.9,"#797b80",M.Slate)
E.B("be3",-7,7,2.4,3.6,-7,7,"#8d8f94",M.Slate)
E.B("be-mu",-7.3,7.3,3.6,3.9,-7.3,7.3,"#65676c",M.Slate)
-- khe song sắt + ánh đỏ (khối sáng phải nằm TRƯỚC hố tối, SAU song sắt)
E.B("khe-lom",-2.1,2.1,0.5,3.2,6.95,7.1,"#101010",M.Metal)
E.Neon("khe-sang",-1.8,1.8,0.7,2.0,7.12,7.16,"#ff3b1f",16,2.5)
for i=0,4 do E.Bar("song"..i,-1.6+i*0.8,0.5,7.2,-1.6+i*0.8,3.2,7.2,0.15,D,M.Metal) end
E.B("khe-khung",-2.3,2.3,3.2,3.45,7.0,7.25,D,M.Metal)
-- chân xiên + đế + cổ, dầm vòng, giằng chéo 4 mặt 2 tầng
for _,sx in ipairs{-1,1} do for _,sz in ipairs{-1,1} do
  E.Bar("chan",sx*5.4,3.9,sz*5.4,sx*4.7,16.5,sz*4.7,1.3,D,M.Metal)
  E.B("de-chan",sx*5.4-1.2,sx*5.4+1.2,3.9,4.3,sz*5.4-1.2,sz*5.4+1.2,"#1f2124",M.Metal)
  E.B("co-chan",sx*4.7-0.9,sx*4.7+0.9,15.6,16.0,sz*4.7-0.9,sz*4.7+0.9,"#1f2124",M.Metal) end end
for _,z in ipairs{-4.9,4.9} do E.B("dam-vong",-5.4,5.4,16.3,16.8,z-0.3,z+0.3,D,M.Metal) end
for _,x in ipairs{-4.9,4.9} do E.B("dam-vong",x-0.3,x+0.3,16.3,16.8,-5.4,5.4,D,M.Metal) end
for _,z in ipairs{-5,5} do
  E.Bar("x1a",-5,4.1,z,5,10.5,z,0.5,D,M.Metal) E.Bar("x1b",5,4.1,z,-5,10.5,z,0.5,D,M.Metal)
  E.Bar("x2a",-5,10.5,z,5,16.3,z,0.5,D,M.Metal) E.Bar("x2b",5,10.5,z,-5,16.3,z,0.5,D,M.Metal)
  E.Bar("ngang",-5,10.5,z,5,10.5,z,0.7,D,M.Metal) end
for _,x in ipairs{-5,5} do
  E.Bar("x1a",x,4.1,-5,x,10.5,5,0.5,D,M.Metal) E.Bar("x1b",x,4.1,5,x,10.5,-5,0.5,D,M.Metal)
  E.Bar("x2a",x,10.5,-5,x,16.3,5,0.5,D,M.Metal) E.Bar("x2b",x,10.5,5,x,16.3,-5,0.5,D,M.Metal)
  E.Bar("ngang",x,10.5,-5,x,10.5,5,0.7,D,M.Metal) end
-- bồn gỗ: đáy, thân, 16 ván dọc, 3 đai + đinh, mái nón 7 bậc
E.Cy("day-bon",0,0,16.3,16.5,11.8,D,M.Metal)
E.Cy("bon",0,0,16.5,26.4,11.7,W,M.WoodPlanks)
E.Van(0,0,16.6,26.3,5.87,16)
for _,y in ipairs{17.5,21.5,25.3} do E.Dai(0,0,y,12.0,8) end
for i,d in ipairs{11.9,10.3,8.7,7.1,5.5,3.9,2.3} do E.Cy("mai"..i,0,0,26.4+(i-1)*0.4,26.4+i*0.4,d,(i%2==0) and "#5a4338" or "#4a3a3a",M.WoodPlanks) end
-- khung + 2 chuông
E.Bar("tru-chuong1",-1.6,29.2,0,-1.6,32.2,0,0.28,D,M.Metal)
E.Bar("tru-chuong2",1.9,29.2,0,1.9,32.2,0,0.28,D,M.Metal)
E.B("xa-chuong",-1.8,2.1,31.9,32.3,-0.15,0.15,D,M.Metal)
E.Cy("chuong1a",-0.5,0,29.8,30.9,1.6,"#b5893c",M.Metal) E.Cy("chuong1b",-0.5,0,30.9,31.9,1.0,"#c99a48",M.Metal)
E.Cy("chuong2a",1.1,0,30.2,31.0,1.1,"#b5893c",M.Metal) E.Cy("chuong2b",1.1,0,31.0,31.9,0.7,"#c99a48",M.Metal)
-- ống gỉ + khớp + cút
E.Cy("ong",6.6,5.8,4.5,16.4,0.6,"#6a4a35",M.CorrodedMetal)
for _,y in ipairs{8,13} do E.Cy("khop",6.6,5.8,y,y+0.3,0.95,D,M.Metal) end
E.Bar("ong-cut",6.6,4.5,5.8,7.6,3.5,6.6,0.6,"#6a4a35",M.CorrodedMetal)
-- hố + vành đá + nắp mở 100° + xích
E.B("ho-toi",-9.3,-4.5,-1.5,-0.05,9,13.5,"#070707",M.Slate)
E.B("vanh1",-9.8,-9.3,0,0.2,8.5,14,"#5d6066",M.Slate) E.B("vanh2",-4.5,-4,0,0.2,8.5,14,"#5d6066",M.Slate)
E.B("vanh3",-9.3,-4.5,0,0.2,8.5,9,"#5d6066",M.Slate) E.B("vanh4",-9.3,-4.5,0,0.2,13.5,14,"#5d6066",M.Slate)
E.NapMo(-6.9,0.25,9,4.8,6,100)
E.Xich(-3,10.5,8.2,0.12)
-- máng nước (khung + cột góc + mặt nước kính) + 2 thùng
E.B("mang-day",10.8,24.2,0,0.4,5,10,"#5a3f26",M.WoodPlanks)
E.B("mang-t1",10.8,24.2,0,3,5,5.4,W,M.WoodPlanks) E.B("mang-t2",10.8,24.2,0,3,9.6,10,W,M.WoodPlanks)
E.B("mang-t3",10.8,11.2,0,3,5,10,W,M.WoodPlanks) E.B("mang-t4",23.8,24.2,0,3,5,10,W,M.WoodPlanks)
for _,x in ipairs{10.8,23.5} do for _,z in ipairs{5,9.7} do E.B("mang-cot",x,x+0.7,0,3.3,z,z+0.3,"#5a3f26",M.Wood) end end
mk("nuoc",Vector3.new(12.4,0.2,4),CFrame.new(X0+17.5,2.3,7.5),"#2a9fd6",M.Glass,0.35)
E.Thung(18,12.5,0,3,3) E.Thung(22,12.5,0,3,3)
E.Thung(-21,10,0,3.7,4,"#8a6038") E.Thung(-18,12.5,0,3.7,4,"#8a6038")
-- cột đèn + đèn
E.Cy("cot-den",-24.4,8,0,12.5,0.55,D,M.Metal)
E.Cy("de-den",-24.4,8,0,0.7,1.3,"#1f2124",M.Metal)
E.Neon("den-hop",-25.4,-23.4,12.5,14.9,7,9,"#ffd27a",24,2.5)
E.B("den-khung",-25.6,-23.2,14.9,15.2,6.8,9.2,D,M.Metal) E.B("den-day",-25.6,-23.2,12.3,12.5,6.8,9.2,D,M.Metal)
-- thông nền + trăng
for _,p in ipairs{{-34,-28},{-24,-34},{-14,-30},{-4,-36},{8,-32},{18,-28},{28,-34},{38,-30}} do E.Thong3(p[1],p[2]) end
mk("trang",Vector3.new(7,7,7),CFrame.new(X0-26,42,-60),"#cfe1ff",M.Neon,0,Enum.PartType.Ball)
return #f:GetChildren()
