--!strict
-- Kiểm bền bằng Lune (không cần Studio): đọc place .rbxl đã lưu, đếm theo từng folder dựng bởi plugin DungCanh.
--   lune run tools/plugin_canh/kiem_rbxl.luau "<tệp.rbxl>" [Folder1,Folder2,...]
-- Ra: mỗi folder: số Part, số MeshPart, số MeshPart có MeshId rbxassetid, số có SurfaceAppearance ColorMap, tổng — và LOI nếu thiếu.
local fs = require("@lune/fs")
local roblox = require("@lune/roblox")
local process = require("@lune/process")

local tep = process.args[1]
assert(tep, "cần đường dẫn .rbxl")
local game = roblox.deserializePlace(fs.readFile(tep))
local ws = game:GetService("Workspace")

local ten: { string } = {}
if process.args[2] then
	for t in string.gmatch(process.args[2], "[^,]+") do table.insert(ten, t) end
else
	for _, c in ws:GetChildren() do
		if c.ClassName == "Folder" then table.insert(ten, c.Name) end
	end
end

local function idCua(v: any): string?
	if v == nil then return nil end
	local s = tostring(v)
	return string.match(s, "rbxassetid://%d+")
end

local loi = 0
for _, t in ten do
	local f = ws:FindFirstChild(t)
	if not f then
		print(("%s: KHÔNG CÓ"):format(t)); loi += 1
		continue
	end
	local part, mp, coId, coSA, khongId = 0, 0, 0, 0, {}
	for _, d in f:GetDescendants() do
		if d.ClassName == "Part" then
			part += 1
		elseif d.ClassName == "MeshPart" then
			mp += 1
			local ok, mid = pcall(function() return (d :: any).MeshId end)
			if not (ok and idCua(mid)) then
				ok, mid = pcall(function() return (d :: any).MeshContent end)
			end
			if ok and idCua(mid) then coId += 1 else table.insert(khongId, d.Name) end
			local sa = d:FindFirstChildOfClass("SurfaceAppearance")
			if sa then
				local ok2, cm = pcall(function() return (sa :: any).ColorMap end)
				if not (ok2 and idCua(cm)) then ok2, cm = pcall(function() return (sa :: any).ColorMapContent end) end
				if ok2 and idCua(cm) then coSA += 1 end
			end
		end
	end
	if #khongId > 0 then loi += 1 end
	print(("%s: Part=%d MeshPart=%d có MeshId=%d có SurfaceAppearance=%d%s"):format(
		t, part, mp, coId, coSA, #khongId > 0 and (" | THIẾU MeshId: " .. table.concat(khongId, ",", 1, math.min(5, #khongId))) or ""))
end
print(loi == 0 and "ĐẠT" or ("LOI " .. loi))
process.exit(loi == 0 and 0 or 1)
