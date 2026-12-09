-- DungCanh (plugin Studio CỤC BỘ): dựng cảnh "giữ bo" từ du_lieu.json do tools/plugin_canh/xuat_mau.py sinh.
--   hộp sac -> Part; khối bo/lưới -> EditableMesh -> AssetService:CreateAssetAsync(Mesh) -> MeshPart (asset id lưu trong place);
--   texture -> EditableImage -> CreateAssetAsync(Image) -> SurfaceAppearance.ColorMap.
--   Bộ nhớ asset theo hash hình (plugin:SetSetting "DungCanh_Kho"): khối/texture không đổi thì không tải lên lại.
-- CreateAssetAsync chỉ chạy trong plugin nạp cục bộ (tài liệu AssetService) -> cài file này vào %LOCALAPPDATA%\Roblox\Plugins.
-- Dữ liệu: python -m http.server <cổng> --bind 127.0.0.1 trong thư mục có du_lieu.json.
-- Kích: nút "Dựng cảnh" trên thanh công cụ (cổng mặc định 8771), hoặc
--   workspace:SetAttribute("DungCanh_Lenh", "<cổng>|<tên file json>|<tên folder>")   ví dụ "8771|du_lieu.json|DungCanh_Mau"
-- Kết quả: workspace:GetAttribute("DungCanh_KetQua") = JSON {ok, loi, khoi=[{ten, loai, id, tg, giay, kho}], tex=[...]}.
local H = game:GetService("HttpService")
local AS = game:GetService("AssetService")

local CONG_MAC_DINH = 8771
local KHO_KEY = "DungCanh_Kho"
local SONG_SONG = 6   -- số lượt tải lên đồng thời tối đa

local B64 = {}
do
	local s = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
	for i = 1, 64 do B64[string.byte(s, i)] = i - 1 end
end
local function giai(s)
	local n = #s
	local pad = 0
	if string.byte(s, n) == 61 then pad += 1 end
	if string.byte(s, n - 1) == 61 then pad += 1 end
	local out = buffer.create(n // 4 * 3 - pad)
	local o, L = 0, buffer.len(out)
	for i = 1, n, 4 do
		local a, b, c, d = string.byte(s, i, i + 3)
		local v = B64[a] * 262144 + B64[b] * 4096 + (B64[c] or 0) * 64 + (B64[d] or 0)
		buffer.writeu8(out, o, v // 65536); o += 1
		if o < L then buffer.writeu8(out, o, (v // 256) % 256); o += 1 end
		if o < L then buffer.writeu8(out, o, v % 256); o += 1 end
	end
	return out
end

local function napKho()
	local k = plugin:GetSetting(KHO_KEY)
	return type(k) == "table" and k or {}
end
local function luuKho(k) plugin:SetSetting(KHO_KEY, k) end

local VL = { go = Enum.Material.Wood, van_go = Enum.Material.WoodPlanks, vai = Enum.Material.Fabric, da = Enum.Material.Slate,
	kim_loai = Enum.Material.Metal, kinh = Enum.Material.Glass, neon = Enum.Material.Neon, nhua = Enum.Material.Plastic }

local function taiLen(obj, loai, ten)
	local t0 = os.clock()
	local ok, kq, id = pcall(function()
		return AS:CreateAssetAsync(obj, loai, { Name = ten, Description = "DungCanh: dựng cảnh giữ bo" })
	end)
	local giay = os.clock() - t0
	if not ok then return nil, "pcall: " .. tostring(kq), giay end
	if kq ~= Enum.CreateAssetResult.Success then return nil, tostring(kq) .. " " .. tostring(id), giay end
	return id, nil, giay
end

local function dungMesh(k)
	local P, N, U, I = giai(k.p), giai(k.n), giai(k.u), giai(k.i)
	local nv, nt = k.nv, k.nt
	local em = AS:CreateEditableMesh({ FixedSize = false })
	local vid, nid, uid = table.create(nv), table.create(nv), table.create(nv)
	for j = 0, nv - 1 do
		vid[j + 1] = em:AddVertex(Vector3.new(buffer.readf32(P, j * 12), buffer.readf32(P, j * 12 + 4), buffer.readf32(P, j * 12 + 8)))
		nid[j + 1] = em:AddNormal(Vector3.new(buffer.readf32(N, j * 12), buffer.readf32(N, j * 12 + 4), buffer.readf32(N, j * 12 + 8)))
		uid[j + 1] = em:AddUV(Vector2.new(buffer.readf32(U, j * 8), buffer.readf32(U, j * 8 + 4)))
	end
	local bo = 0
	for j = 0, nt - 1 do
		local a, b, c = buffer.readu32(I, j * 12) + 1, buffer.readu32(I, j * 12 + 4) + 1, buffer.readu32(I, j * 12 + 8) + 1
		local fid = em:AddTriangle(vid[a], vid[b], vid[c])
		if fid then
			em:SetFaceNormals(fid, { nid[a], nid[b], nid[c] })
			em:SetFaceUVs(fid, { uid[a], uid[b], uid[c] })
		else
			bo += 1
		end
	end
	return em, bo
end

local function dungAnh(t)
	local raw = giai(t.rgba)
	local img = AS:CreateEditableImage({ Size = Vector2.new(t.w, t.h) })
	img:WritePixelsBuffer(Vector2.zero, Vector2.new(t.w, t.h), raw)
	return img
end

local function taoMeshPart(id, k)
	local mp, loi
	for lan = 1, 6 do   -- asset vừa tải lên có thể cần vài giây mới đọc được
		local ok, r = pcall(function()
			return AS:CreateMeshPartAsync(Content.fromAssetId(id), {
				CollisionFidelity = Enum.CollisionFidelity.Hull,
				RenderFidelity = Enum.RenderFidelity.Precise,
			})
		end)
		if ok then mp = r; break end
		loi = tostring(r); task.wait(lan)
	end
	return mp, loi
end

-- chạy fn(việc) cho từng việc, tối đa SONG_SONG luồng cùng lúc, chờ hết rồi mới trả về. Lỗi một việc không dừng cả lô.
local function songSong(ds, fn)
	local dang = 0
	for _, j in ds do
		while dang >= SONG_SONG do task.wait() end
		dang += 1
		task.spawn(function()
			local ok, e = pcall(fn, j)
			if not ok and type(j) == "table" then
				j.loi_luong = "lỗi luồng: " .. tostring(e)
				if j.r then j.r.loi = j.loi_luong end
			end
			dang -= 1
		end)
	end
	while dang > 0 do task.wait() end
end

local function chay(cong, tep, tenFolder)
	local bao = { ok = false, khoi = {}, tex = {}, bat_dau = os.date("%H:%M:%S") }
	local function xong(loi)
		bao.loi = loi; bao.ok = loi == nil
		workspace:SetAttribute("DungCanh_KetQua", H:JSONEncode(bao))
		print("[DungCanh]", loi or "OK", H:JSONEncode({ khoi = #bao.khoi, tex = #bao.tex }))
		return bao
	end
	workspace:SetAttribute("DungCanh_KetQua", "DANG CHAY")
	local ok, s = pcall(H.GetAsync, H, string.format("http://127.0.0.1:%d/%s?%d", cong, tep, os.time()), true)
	if not ok then return xong("không đọc được dữ liệu: " .. tostring(s)) end
	local d = H:JSONDecode(s)
	local kho = napKho()
	local cu = workspace:FindFirstChild(tenFolder)
	if cu then cu:Destroy() end
	local f = Instance.new("Folder"); f.Name = tenFolder

	-- giai đoạn tải: ảnh rồi lưới, mỗi giai đoạn tối đa SONG_SONG lượt CreateAssetAsync cùng lúc
	local tTai = os.clock()
	local texId = {}
	local dsAnh = {}
	for ten, t in d.tex or {} do
		local khoa = "t:" .. t.hash
		local r = { ten = ten, w = t.w, h = t.h }
		if kho[khoa] then
			texId[ten] = kho[khoa]; r.id = kho[khoa]; r.kho = true
		else
			table.insert(dsAnh, { ten = ten, t = t, khoa = khoa, r = r })
		end
		table.insert(bao.tex, r)
	end
	songSong(dsAnh, function(j)
		local img = dungAnh(j.t)
		local id, loi, giay = taiLen(img, Enum.AssetType.Image, "DungCanh_" .. j.ten)
		img:Destroy()
		j.r.giay = math.round(giay * 100) / 100
		if id then texId[j.ten] = id; kho[j.khoa] = id; j.r.id = id else j.r.loi = loi end
	end)
	luuKho(kho)

	-- lưới cần tải: mỗi hash một lượt (khối trùng hash dùng chung)
	local dsLuoi, daCo = {}, {}
	for _, k in d.khoi do
		if k.loai ~= "part" then
			local khoa = "m:" .. k.hash
			if not kho[khoa] and not daCo[khoa] then
				daCo[khoa] = true
				table.insert(dsLuoi, { k = k, khoa = khoa })
			end
		end
	end
	local ketQuaLuoi = {}   -- khoa -> { giay, loi, bo_mat }
	songSong(dsLuoi, function(j)
		local em, bo = dungMesh(j.k)
		local id, loi, giay = taiLen(em, Enum.AssetType.Mesh, "DungCanh_" .. j.k.ten)
		em:Destroy()
		ketQuaLuoi[j.khoa] = { giay = math.round(giay * 100) / 100, loi = loi, bo_mat = bo }
		if id then kho[j.khoa] = id end
	end)
	for _, j in dsLuoi do
		if j.loi_luong then ketQuaLuoi[j.khoa] = { loi = j.loi_luong } end
	end
	luuKho(kho)
	bao.giay_tai = math.round((os.clock() - tTai) * 100) / 100
	bao.song_song = SONG_SONG

	for _, k in d.khoi do
		local r = { ten = k.ten, loai = k.loai }
		if k.loai == "part" then
			local p = Instance.new("Part")
			p.Name = k.ten; p.Anchored = true
			p.Size = Vector3.new(k.size[1], k.size[2], k.size[3])
			if k.r9 then
				local r = k.r9
				p.CFrame = CFrame.new(k.cf[1], k.cf[2], k.cf[3], r[1], r[2], r[3], r[4], r[5], r[6], r[7], r[8], r[9])
			else
				p.CFrame = CFrame.new(k.cf[1], k.cf[2], k.cf[3])
			end
			p.Color = Color3.fromHex(k.mau)
			p.Material = VL[k.vl] or Enum.Material.SmoothPlastic
			p.TopSurface = Enum.SurfaceType.Smooth; p.BottomSurface = Enum.SurfaceType.Smooth
			p.Parent = f
		else
			r.tg = k.nt
			local khoa = "m:" .. k.hash
			local id = kho[khoa]
			local kq = ketQuaLuoi[khoa]
			if kq then
				r.giay = kq.giay; r.bo_mat = kq.bo_mat
				if not id then r.loi = kq.loi or "không tải được" end
			else
				r.kho = true
			end
			r.id = id
			if id then
				local mp, loi = taoMeshPart(id, k)
				if mp then
					mp.Name = k.ten; mp.Anchored = true
					mp.CFrame = CFrame.new(k.cf[1], k.cf[2], k.cf[3])
					mp.Color = Color3.fromHex(k.mau)
					mp.Material = VL[k.vl] or Enum.Material.SmoothPlastic
					if k.hai_mat then pcall(function() mp.DoubleSided = true end) end
					r.size = { mp.Size.X, mp.Size.Y, mp.Size.Z }
					local tid = k.tex and texId[k.tex]
					if tid then
						local okSA, sa = pcall(function()
							return AS:CreateSurfaceAppearanceAsync({ ColorMap = Content.fromAssetId(tid) })
						end)
						if okSA and sa then
							sa.AlphaMode = k.alpha and Enum.AlphaMode.Transparency or Enum.AlphaMode.Overlay
							if k.nhuom then
								sa.Color = Color3.fromHex(k.mau)   -- nhuộm ColorMap; MeshPart.Color giữ trắng
								mp.Color = Color3.new(1, 1, 1)
							end
							sa.Parent = mp
							r.sa = true
						else
							r.loi_sa = tostring(sa)
							pcall(function() mp.TextureContent = Content.fromAssetId(tid) end)
						end
					end
					if k.alpha then mp.CanCollide = false end
					mp.Parent = f
				else
					r.loi = "CreateMeshPartAsync: " .. tostring(loi)
				end
			end
		end
		table.insert(bao.khoi, r)
		if k.loai ~= "part" or #bao.khoi % 25 == 0 then task.wait() end
	end
	f.Parent = workspace
	bao.xong = os.date("%H:%M:%S")
	return xong(nil)
end

local dangChay = false
local function kich(cong, tep, tenFolder)
	if dangChay then return end
	dangChay = true
	local ok, e = pcall(chay, cong, tep, tenFolder)
	if not ok then workspace:SetAttribute("DungCanh_KetQua", H:JSONEncode({ ok = false, loi = "lỗi plugin: " .. tostring(e) })) end
	dangChay = false
end

local tb = plugin:CreateToolbar("Dựng cảnh giữ bo")
local nut = tb:CreateButton("DungCanh", "Dựng cảnh từ du_lieu.json (127.0.0.1:" .. CONG_MAC_DINH .. ")", "rbxasset://textures/StudioToolbox/AssetPreview/MoreDetails.png", "Dựng cảnh")
nut.ClickableWhenViewportHidden = true
nut.Click:Connect(function()
	task.spawn(kich, CONG_MAC_DINH, "du_lieu.json", "DungCanh_Mau")
end)

workspace:GetAttributeChangedSignal("DungCanh_Lenh"):Connect(function()
	local v = workspace:GetAttribute("DungCanh_Lenh")
	if type(v) ~= "string" or v == "" then return end
	workspace:SetAttribute("DungCanh_Lenh", "")
	local cong, tep, ten = string.match(v, "^(%d+)|([^|]+)|([^|]+)$")
	if not cong then workspace:SetAttribute("DungCanh_KetQua", '{"ok":false,"loi":"lệnh sai, cần cổng|tệp|folder"}'); return end
	task.spawn(kich, tonumber(cong), tep, ten)
end)

