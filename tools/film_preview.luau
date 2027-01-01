-- tools/film_preview.luau: what a set film needs of Roblox, as stand-ins (tools/film_preview.py puts the film into it and runs it in Vendor/luau).
-- It plays the film's own Build, Film, Step and Late 30 times a second and writes down what stands where in three moments of every shot.
local V, C = {}, {}
local Vector3, CFrame = {}, {}
local function v3(x, y, z) return setmetatable({ X = x or 0, Y = y or 0, Z = z or 0 }, V) end
V.__index = function(a, k)
	if k == "Magnitude" then return math.sqrt(a.X * a.X + a.Y * a.Y + a.Z * a.Z)
	elseif k == "Unit" then local m = a.Magnitude return v3(a.X / m, a.Y / m, a.Z / m)
	elseif k == "Dot" then return function(s, b) return s.X * b.X + s.Y * b.Y + s.Z * b.Z end
	elseif k == "Cross" then return function(s, b) return v3(s.Y * b.Z - s.Z * b.Y, s.Z * b.X - s.X * b.Z, s.X * b.Y - s.Y * b.X) end end
	return nil
end
V.__add = function(a, b) return v3(a.X + b.X, a.Y + b.Y, a.Z + b.Z) end
V.__sub = function(a, b) return v3(a.X - b.X, a.Y - b.Y, a.Z - b.Z) end
V.__unm = function(a) return v3(-a.X, -a.Y, -a.Z) end
V.__mul = function(a, b)
	if type(a) == "number" then return v3(a * b.X, a * b.Y, a * b.Z) elseif type(b) == "number" then return v3(a.X * b, a.Y * b, a.Z * b) end
	return v3(a.X * b.X, a.Y * b.Y, a.Z * b.Z)
end
Vector3.new, Vector3.zero, Vector3.xAxis, Vector3.yAxis = v3, v3(0, 0, 0), v3(1, 0, 0), v3(0, 1, 0)
local Vector2 = { new = function() return 0 end }
local function cf(p, r) return setmetatable({ p = p, r = r }, C) end
local I = { 1, 0, 0, 0, 1, 0, 0, 0, 1 }
local function mul(a, b)
	return { a[1] * b[1] + a[2] * b[4] + a[3] * b[7], a[1] * b[2] + a[2] * b[5] + a[3] * b[8], a[1] * b[3] + a[2] * b[6] + a[3] * b[9],
		a[4] * b[1] + a[5] * b[4] + a[6] * b[7], a[4] * b[2] + a[5] * b[5] + a[6] * b[8], a[4] * b[3] + a[5] * b[6] + a[6] * b[9],
		a[7] * b[1] + a[8] * b[4] + a[9] * b[7], a[7] * b[2] + a[8] * b[5] + a[9] * b[8], a[7] * b[3] + a[8] * b[6] + a[9] * b[9] }
end
local function app(r, v) return v3(r[1] * v.X + r[2] * v.Y + r[3] * v.Z, r[4] * v.X + r[5] * v.Y + r[6] * v.Z, r[7] * v.X + r[8] * v.Y + r[9] * v.Z) end
local function T3(r) return { r[1], r[4], r[7], r[2], r[5], r[8], r[3], r[6], r[9] } end
local function axisAngle(a, t)
	local c, s, k = math.cos(t), math.sin(t), 1 - math.cos(t)
	return { c + a.X * a.X * k, a.X * a.Y * k - a.Z * s, a.X * a.Z * k + a.Y * s, a.Y * a.X * k + a.Z * s, c + a.Y * a.Y * k, a.Y * a.Z * k - a.X * s,
		a.Z * a.X * k - a.Y * s, a.Z * a.Y * k + a.X * s, c + a.Z * a.Z * k }
end
C.__mul = function(a, b)
	if type(b) == "number" then return a.p end -- (a hand that is not there)
	if getmetatable(b) == V then return app(a.r, b) + a.p end
	return cf(app(a.r, b.p) + a.p, mul(a.r, b.r))
end
C.__add = function(a, v) return cf(a.p + v, a.r) end
C.__sub = function(a, v) return cf(a.p - v, a.r) end
local M4 = {}
C.__index = function(a, k)
	if k == "Rotation" then return cf(Vector3.zero, a.r) elseif k == "Position" then return a.p
	elseif k == "LookVector" then return v3(-a.r[3], -a.r[6], -a.r[9]) elseif k == "RightVector" then return v3(a.r[1], a.r[4], a.r[7])
	elseif k == "VectorToWorldSpace" then return function(_, v) local r = a.r return v3(r[1] * v.X + r[2] * v.Y + r[3] * v.Z, r[4] * v.X + r[5] * v.Y + r[6] * v.Z, r[7] * v.X + r[8] * v.Y + r[9] * v.Z) end end
	return M4[k]
end
function M4.Inverse(a) local r = T3(a.r) return cf(-app(r, a.p), r) end
function M4.ToObjectSpace(a, b) return a:Inverse() * b end
function M4.ToAxisAngle(a)
	local r = a.r
	local t = math.acos(math.clamp((r[1] + r[5] + r[9] - 1) / 2, -1, 1))
	if t < 1e-7 then return v3(1, 0, 0), 0 end
	if t > 3.1415 then -- half round: the axis stands in the diagonal
		return v3(math.sqrt(math.max(0, (r[1] + 1) / 2)), math.sqrt(math.max(0, (r[5] + 1) / 2)), math.sqrt(math.max(0, (r[9] + 1) / 2))), t
	end
	local x = v3(r[8] - r[6], r[3] - r[7], r[4] - r[2])
	return x * (1 / math.max(x.Magnitude, 1e-12)), t
end
function M4.ToEulerAnglesYXZ(a) return math.asin(math.clamp(-a.r[6], -1, 1)), 0, 0 end
function M4.Lerp(a, b, u)
	local x, t = (a:Inverse() * b).Rotation:ToAxisAngle()
	return cf(a.p + (b.p - a.p) * u, mul(a.r, axisAngle(x, t * u)))
end
function CFrame.new(x, y, z) return cf(if type(x) == "table" then x else v3(x, y, z), I) end
CFrame.identity = CFrame.new()
function CFrame.fromAxisAngle(a, t) return cf(Vector3.zero, axisAngle(a, t)) end
function CFrame.Angles(x, y, z)
	return cf(Vector3.zero, mul(mul(axisAngle(v3(1, 0, 0), x), axisAngle(v3(0, 1, 0), y)), axisAngle(v3(0, 0, 1), z)))
end
function CFrame.fromEulerAngles(x, y, z) -- (ZXY)
	return cf(Vector3.zero, mul(mul(axisAngle(v3(0, 0, 1), z), axisAngle(v3(1, 0, 0), x)), axisAngle(v3(0, 1, 0), y)))
end
local c3 = {}
c3.__index = c3
local Color3 = { new = function(r, g, b) return setmetatable({ R = r, G = g, B = b }, c3) end }
Color3.fromRGB = function(r, g, b) return Color3.new(r / 255, g / 255, b / 255) end
function c3.Lerp(a, b, u) return Color3.new(a.R + (b.R - a.R) * u, a.G + (b.G - a.G) * u, a.B + (b.B - a.B) * u) end

Vector3.zAxis, Vector3.one = v3(0,0,1), v3(1,1,1)
V.__div = function(a,b) return v3(a.X/b,a.Y/b,a.Z/b) end
local vi = V.__index
V.__index = function(a,k) if k=="Lerp" then return function(s,b,u) assert(type(u)=="number") return s+(b-s)*u end end if k=="X" or k=="Y" or k=="Z" then return rawget(a,k) end local r=vi(a,k) if r==nil then error("Vector3 has no "..tostring(k)) end return r end
local function basis(p,x,y,z) return cf(p,{x.X,y.X,z.X,x.Y,y.Y,z.Y,x.Z,y.Z,z.Z}) end
function CFrame.fromMatrix(p,x,y,z) return basis(p,x,y,z or x:Cross(y)) end
function CFrame.lookAlong(p,d,up) up=up or Vector3.yAxis local z=-(d.Unit) local x=up:Cross(z) if x.Magnitude<1e-6 then x=v3(1,0,0) end x=x.Unit return basis(p,x,z:Cross(x),z) end
function CFrame.lookAt(p,q,up) if (q-p).Magnitude<1e-6 then return cf(p,I) end return CFrame.lookAlong(p,q-p,up) end
function M4.VectorToObjectSpace(a, v) return cf(Vector3.zero, a.r):Inverse() * v end
function M4.PointToObjectSpace(a,v) return a:Inverse()*v end
function M4.ToOrientation(a) return math.asin(math.clamp(-a.r[6],-1,1)), math.atan2(a.r[3],a.r[9]), math.atan2(a.r[4],a.r[5]) end
local ci=C.__index C.__index=function(a,k) if k=="UpVector" then return v3(a.r[2],a.r[5],a.r[8]) end if k=="Y" then return a.p.Y elseif k=="X" then return a.p.X elseif k=="Z" then return a.p.Z end local r=ci(a,k) if r==nil then error("CFrame has no "..tostring(k)) end return r end
local CSmt={}
local ColorSequence={new=function() return setmetatable({},CSmt) end}
local ColorSequenceKeypoint={new=function() return {} end}
local NumberSequenceKeypoint={new=function(t,v) assert(v>=0 and v<=1) return {} end}
local NumberSequence={new=function() return {} end}
local NumberRange={new=function() return {} end}
local function none() return {} end
local UDim2, UDim, Vector2 = { fromScale = none, new = none, fromOffset = none }, { new = none }, { new = function(x, y) return { X = x or 0, Y = y or 0, Magnitude = math.sqrt((x or 0) ^ 2 + (y or 0) ^ 2) } end }
local TweenInfo, Ray, RaycastParams, PhysicalProperties = { new = none }, { new = none }, { new = none }, { new = none }
local task = { spawn = function(f, ...) if type(f) == "function" then f(...) end end, wait = function() return 0 end, delay = none, defer = none, cancel = none }
local Random = { new = function(seed)
	local n = (seed or 1) * 7919 % 2147483647 + 1
	local function u() n = n * 48271 % 2147483647 return n / 2147483647 end
	return { NextNumber = function(_, a, b) return if a then a + (b - a) * u() else u() end, NextInteger = function(_, a, b) return a + math.floor(u() * (b - a + 1)) end, NextUnitVector = function() local a, z = u() * 6.283, u() * 2 - 1 local r = math.sqrt(1 - z * z) return v3(r * math.cos(a), z, r * math.sin(a)) end, Shuffle = none }
end }
local Enum=setmetatable({},{__index=function() return setmetatable({},{__index=function(_,k) return k end}) end})
local PACKS = __PACKS__ -- model -> { { part, centre xyz, size xyz, neon colour or nil } }
function Color3.fromHex(s) s = s:gsub("#", "") return Color3.fromRGB(tonumber(s:sub(1, 2), 16), tonumber(s:sub(3, 4), 16), tonumber(s:sub(5, 6), 16)) end
function Color3.fromHSV(h, s, v)
	local i = math.floor(h * 6) local f = h * 6 - i
	local p, q, t = v * (1 - s), v * (1 - f * s), v * (1 - (1 - f) * s)
	local c = ({ { v, t, p }, { q, v, p }, { p, v, t }, { p, q, v }, { t, p, v }, { v, p, q } })[i % 6 + 1]
	return Color3.new(c[1], c[2], c[3])
end
function c3.ToHSV(c)
	local hi, lo = math.max(c.R, c.G, c.B), math.min(c.R, c.G, c.B)
	local d = hi - lo
	local h = if d == 0 then 0 elseif hi == c.R then (c.G - c.B) / d % 6 elseif hi == c.G then (c.B - c.R) / d + 2 else (c.R - c.G) / d + 4
	return h / 6, if hi == 0 then 0 else d / hi, hi
end
local Blank
local ALL = {} -- every part that was ever made
local Obj = {}
local function vec(v) return getmetatable(v) == V end
local TYPES = { Size = vec, Position = vec, CFrame = function(v) return getmetatable(v) == C end, Color = function(v) return getmetatable(v) == c3 or getmetatable(v) == CSmt end }
Obj.__index = function(o, k)
	if Obj[k] then return Obj[k] end
	local v = rawget(o, "_")[k]
	if v == nil and k ~= "on" and k ~= "Parent" then error(`{rawget(o, "_").ClassName} {rawget(o, "_").Name} has no {k}`, 2) end
	return v
end
Obj.__newindex = function(o, k, v)
	local p = rawget(o, "_")
	if v == Blank and TYPES[k] then return end
	if TYPES[k] and not TYPES[k](v) and not (k == "Size" and p.ClassName ~= "MeshPart") then error(`bad {k} = {v}`, 2) end -- (a Gui has a Size of another kind)
	if k == "CFrame" then
		if v.p.X ~= v.p.X or v.r[1] ~= v.r[1] then error("a CFrame that is no number: " .. p.Name, 2) end
		p.Position = v.p
	elseif k == "Position" and p.CFrame then p.CFrame = cf(v, p.CFrame.r) end
	p[k] = v
end
local function obj(c, n, p) local o = setmetatable({ _ = { ClassName = c, Name = n or c, Kids = {} } }, Obj) for k, v in p or {} do o[k] = v end return o end
local SET = obj("Folder", "Set", {}) -- what hangs under it is seen
local function part(n, how)
	local p = obj("MeshPart", n, { Size = v3(1, 1, 1), CFrame = CFrame.new(), Color = Color3.new(1, 1, 1), Transparency = 0, Material = "SmoothPlastic", Anchored = true, TextureID = "", MeshSize = v3(1, 1, 1) })
	for k, v in how or {} do p[k] = v end
	table.insert(ALL, p)
	return p
end
function Obj:GetPivot() return self._.Pivot or self._.CFrame or CFrame.new() end
function Obj:PivotTo(c)
	assert(getmetatable(c) == C and c.p.X == c.p.X, "PivotTo " .. self._.Name)
	if self._.ClassName ~= "Model" then self.CFrame = c return end
	local by = c * self:GetPivot():Inverse()
	for _, p in self._.Kids do p.CFrame = by * p.CFrame end
	self._.Pivot = c
end
function Obj:ScaleTo(k)
	assert(k > 0 and k == k, "ScaleTo " .. tostring(k))
	local r, at = k / self:GetScale(), self:GetPivot()
	for _, p in self._.Kids do
		local rel = at:Inverse() * p.CFrame
		p.Size, p.CFrame = p.Size * r, at * cf(rel.p * r, rel.r)
	end
	self._.Scale = k
end
function Obj:GetBoundingBox()
	local lo, hi = v3(1e9, 1e9, 1e9), v3(-1e9, -1e9, -1e9)
	for _, p in self._.Kids do
		local c, s = p.CFrame.p, p.Size
		lo, hi = v3(math.min(lo.X, c.X - s.X / 2), math.min(lo.Y, c.Y - s.Y / 2), math.min(lo.Z, c.Z - s.Z / 2)), v3(math.max(hi.X, c.X + s.X / 2), math.max(hi.Y, c.Y + s.Y / 2), math.max(hi.Z, c.Z + s.Z / 2))
	end
	return CFrame.new((lo + hi) * 0.5), hi - lo
end
function Obj:GetExtentsSize() return select(2, self:GetBoundingBox()) end
function Obj:GetScale() return self._.Scale or 1 end
function Obj:Clone() local n = part(self._.Name) for _, k in { "Size", "CFrame", "Color", "Transparency", "Material", "MeshSize" } do n[k] = self._[k] end return n end
function Obj:Destroy() self.Parent = nil self._.Dead = true end
function Obj:FindFirstChildWhichIsA() return self._.Kids[1] end
function Obj:FindFirstChild(n) for _, k in self._.Kids do if k.Name == n then return k end end return nil end
function Obj:GetDescendants() return self._.Kids end
Obj.GetChildren = Obj.GetDescendants
function Obj:IsA(c) return self._.ClassName == c or c == "BasePart" and self._.ClassName == "MeshPart" end
function Obj:WaitForChild(n) return obj("ModuleScript", n, { Parent = SET }) end
function Obj:GetAttribute() return nil end
function Obj:Emit() end
function Obj:Clear() end
function Obj:ClearAllChildren() end
function Obj:SetAttribute() end
Blank = {} -- a thing that swallows everything
local function zero() return 0 end
setmetatable(Blank, { __concat = function() return "" end, __add = zero, __sub = zero, __mul = zero, __div = zero, __unm = zero, __index = function() return Blank end, __call = function() return Blank end, __newindex = function() end })
local Instance = { new = function(c) return if c == "Part" or c == "MeshPart" then part("Part") else obj(c, c, setmetatable({}, {})) end }
local Lighting = obj("Lighting", "Lighting", { GeographicLatitude = 0, FilmSky = obj("Sky", "FilmSky", { SkyboxOrientation = v3(0, 0, 0), SkyboxUp = "" }), ClockTime = 14 })
rawset(Lighting, "FindFirstChildOfClass", function() return nil end)
rawset(Lighting, "FindFirstChild", function(_, n) return if n == "FilmSky" then Lighting.FilmSky else Blank end)
local RS = obj("RS", "RS")
do -- the Winter Egg: one block of its size, its foot at 0
	local pets = obj("Folder", "Pets", {})
	rawset(pets, "FindFirstChild", function(_, n)
		if not n or n:sub(1, 6) ~= "Winter" then return nil end
		local egg = obj("Model", n, {})
		egg._.Pivot = CFrame.new()
		egg._.Kids = { part("Egg", { Size = v3(5, 7, 5), CFrame = CFrame.new(0, 3.5, 0), Color = Color3.fromRGB(90, 130, 230) }) }
		return egg
	end)
	local assets = obj("Folder", "Assets", { Pets = pets })
	rawset(assets, "FindFirstChild", function(_, n) return if n == "Pets" then pets else nil end)
	rawset(RS, "FindFirstChild", function(_, n) return if n == "Assets" then assets else nil end)
end
local game = { GetService = function(_, n) return if n == "Lighting" then Lighting elseif n == "ReplicatedStorage" then RS else Blank end }
local cam = obj("Camera", "Camera", { CFrame = CFrame.new(9000, 3010, 60), ViewportSize = { X = 1920, Y = 1080 }, FieldOfView = 60 })
local workspace = { CurrentCamera = cam, BulkMoveTo = function(_, p, c) assert(#p == #c, "BulkMoveTo") for i, x in p do x.CFrame = c[i] end end }
local script = obj("Script", "s", { Parent = obj("Folder", "Cine", { Parent = obj("Folder", "Root", { Parent = obj("Folder", "Scripts", {}) }) }) })
local Sets = setmetatable({}, { __index = function() return function() return Blank end end })
function Sets.Smooth(u) u = math.clamp(u, 0, 1) return u * u * (3 - 2 * u) end
function Sets.Span(T, a, b) return math.clamp((T - a) / (b - a), 0, 1) end
function Sets.Parts(m, key) local out = {} for _, p in m._.Kids do if not key or p._.Name:find("_" .. key, 1, true) then table.insert(out, p) end end return out end
function Sets.Paint(l, c) for _, p in l do p.Color = c end end
function Sets.Curve(p) return function(u) local x = math.clamp(u, 0, 1) * (#p - 1) local i = math.min(math.floor(x), #p - 2) return p[i + 1]:Lerp(p[i + 2], x - i), (p[i + 2] - p[i + 1]).Unit end, 1 end
function Sets.Section(n, o) return setmetatable({ Section = n, Light = o or {}, Grade = {} }, { __index = function() return Color3.new(1, 1, 1) end }) end
local PAIRS, NOW = {}, CFrame.new() -- the wings that are shown: { tier, frame, size }; where the last pair stood
function Sets.Wings(t)
	local r = { Tier = t, Model = obj("Model", "Wings"), Attach = CFrame.new(0, 0.4, 0.6), all = {}, list = {}, cfs = {}, on = true }
	function r.Pose(s, c, _, _, _, _, k) s.cf, s.k, NOW = c, k or 1, c end
	function r.Show(s, on) s.on = on end
	r.Model.Destroy = nil
	for _, n in { "WingL", "WingR", "Mount" } do
		local p = part(n) p.Position = v3(if n == "Mount" then 0.1 else 3, 1, 0)
		table.insert(r.all, { p = p, color = Color3.new(1, 1, 1), trans = 0, rel = CFrame.new() })
		table.insert(r.list, p)
		table.insert(r.cfs, CFrame.new())
	end
	table.insert(PAIRS, r)
	return r
end
function Sets.OnBone(_, n) return NOW * v3((if n:find("WingL") then -1 else 1) * (2 + #n % 5), 1.5, 0) end
local function still() return setmetatable({}, { __index = function() return v3(0, 0, 0) end }) end
local BodyPose = { POSES = setmetatable({}, { __index = still }), REACTIONS = {}, Get = still }
local FXKit = setmetatable({ DeviceScale = 1, T = setmetatable({}, { __index = function(_, k) return k end }) }, { __index = function() return Blank end })
local List = {}
for i = 1, 16 do List[i] = { Tier = i, Name = "Wings" .. i, Colors = { Primary = Color3.new(1, 1, 1), Secondary = Color3.new(1, 1, 1), Trail = Color3.new(1, 1, 1) } } end
local Shine = setmetatable({}, { __index = function() return function() return setmetatable({}, { __index = function() return function() end end }) end end }) -- light only: nothing of it is to be seen here
local modules = { Sets = Sets, Shine = Shine, RevealBolt = Shine, FXKit = FXKit, BodyPose = BodyPose, WingsConfig = { List = List } }
modules.RevealPlace = { AHEAD = 0, New = function() return setmetatable({ Step = function() return false end }, { __index = function() return Blank end }) end } -- the Winter Egg stays in its ice here
modules.FilmSpeed = { Rate = function() return 1 end, Whole = function() return true end }
modules.QteUI = setmetatable({ Start = function() return setmetatable({ Value = 0.7, Done = true }, { __index = function() return Blank end }) end }, { __index = function() return Blank end })
local function require(m) return modules[m._.Name] or Blank end
local WHITE = Color3.new(1, 1, 1)
modules.PetsConfig = (function()
__PETS__
end)()
do -- Sets' own words about pets and lenses
	local PetsConfig, ReplicatedStorage = modules.PetsConfig, RS
__SETPETS__
end
__FILM__
modules.WingStage = (function()
__STAGE__
end)()
__GIFT__
local X = (function()
__SETS__
end)()

local space = CFrame.new(9000, 3000, 0)
local w = { Space = space, Short = __SHORT__, Calm = false, Data = __DATA__, Folder = SET, Color = Color3.new(1, 1, 1) }
setmetatable(w, { __index = function(_, k) if k == "Band" or k == "Drift" or k == "Sfx" or k == "Shake" or k == "Flash" then return function() return Blank end end return nil end })
function w.P(x, y, z) return space * v3(x, y, z) end
function w.Prop(n, c, k, up)
	local kit = PACKS[n] or error("no model called " .. tostring(n), 2)
	local m = obj("Model", n, {})
	for _, q in kit do
		local p = part(q[1], { Size = v3(q[5], q[6], q[7]), MeshSize = v3(q[5], q[6], q[7]), CFrame = CFrame.new(q[2], q[3], q[4]), Material = if q[8] then "Neon" else "SmoothPlastic", Color = if type(q[8]) == "table" then Color3.fromRGB(table.unpack(q[8])) else Color3.new(1, 1, 1) })
		p.Parent = m
		table.insert(m._.Kids, p)
	end
	if k then m:ScaleTo(k) end
	PROPS = (PROPS or 0) + 1 -- as in Cine/Sets, w.Prop
	local hair = 0.016 * math.clamp(2 * (if type(k) == "number" then k else 1), 0.2, 1)
	m._.Pivot = m:GetPivot() * CFrame.new(hair * (PROPS * 2 % 11 - 5), hair * (PROPS * 4 % 11 - 5), hair * (PROPS * 7 % 11 - 5))
	m:PivotTo(space * c)
	m.Parent = up or SET
	return m
end
function w.Cloud(n, c, k, color)
	k = if type(k) == "number" then v3(k, k, k) else k or v3(1, 1, 1)
	local q = PACKS[n] and PACKS[n][1] or { "Cloud", 0, 0, 0, 75, 42, 60 }
	local s = v3(q[5], q[6], q[7])
	local p = part(q[1], { MeshSize = s, Size = s * k, CFrame = space * c, Color = color or WHITE })
	p.Parent = SET
	return p
end
function w.Sea(top, k, color, n, mid, rows)
	local out = {}
	n, mid = n or 3, mid or Vector3.zero
	rows = rows or n
	for i = 0, n * rows - 1 do
		out[i + 1] = w.Cloud("SeaFar", CFrame.new(mid + v3((i % n - (n - 1) / 2) * 300 * k, top - 29.8 * k, (i // n - (rows - 1) / 2) * 300 * k)), v3(k, 0.4 * k, k), color)
	end
	return out
end
function w.Light(r) local l = obj("PointLight", "L", { Range = r, Brightness = 0, Color = Color3.new(1, 1, 1) }) l.Parent = obj("Part", "LP", { CFrame = CFrame.new() }) return l end
function w.Flow(o) return obj("Beam", "B", { Attachment0 = obj("A", "a", { CFrame = CFrame.new(o.From) }), Attachment1 = obj("A", "b", { CFrame = CFrame.new(o.To) }), Color = Color3.new(1, 1, 1), Transparency = 0, Enabled = true, Width0 = 1, Width1 = 1, TextureLength = 1 }) end
function w.Emitter() return obj("Em", "E", { Enabled = true, Parent = obj("Part", "EP", { CFrame = CFrame.new() }) }) end
function w.Show(l, on) for _, p in ipairs(l) do p.Parent = if on then SET else nil end end
w.FX = Blank
local me = setmetatable({ Feet = space, Torso = part("UpperTorso", { Size = v3(2, 1.6, 1) }), Head = part("Head"), Hand = part("RightHand"), StandY = 3 }, { __index = function(_, k) if k == "Look" or k == "held" or k == "Wings" then return nil elseif k == "Extra" then return {} end return Blank end })
w.Me = me
-- his pets are blocks as large as they are
local function pet(rp)
	local size = Sets.PetShape(rp)
	local m = obj("Model", "Pet", {})
	for i, q in { { 0.5, 0.62, 1 }, { 0.62, 0.38, 0.5 } } do
		local p = part("Pet", { Size = v3(size.X * q[1], size.Y * q[2], size.Z * q[3]), CFrame = CFrame.new(0, size.Y * (if i == 1 then 0.31 else 0.81), if i == 1 then 0 else -size.Z * 0.3), Color = Color3.fromRGB(230, 170, 90) })
		p.Parent = m
		table.insert(m._.Kids, p)
	end
	m.Parent = SET
	return m
end
w.St = { cine = Blank, ui = Blank, data = w.Data, shake = function() end, mark = function() end, pvc = setmetatable({
	SpawnAerialPet = function(rp, at) local m = pet(rp) m:PivotTo(at) return m end,
	BuildPetModel = function(id) return pet(Sets.Pet(id)) end,
	MoveRevealPet = function(m, at) m:PivotTo(at) end,
	RemoveRevealPet = function(m) m:Destroy() end,
}, { __index = function() return Blank end }) }
w.Set = X.Build(w) or {}
local o = X.Film(w)
Lighting.FilmSky.SkyboxOrientation = v3(0, o.Look and o.Look.Turn or 0, 0)
if o.Start then o.Start() end
local film = setmetatable({ T = 0, Real = 0, Speed = 1, Rate = 1, Length = o.Length, Shots = o.Shots, Seconds = function() return o.Length end, Jump = function() end }, { __index = function(_, k) return if k == "Hold" or k == "Top" or k == "Held" then nil else Blank end })
function film.Shot(s) local n = 1 for i, q in o.Shots do if s.T >= q.At then n = i end end return n, 0.5 end
w.Film = film
table.sort(o.Cues, function(a, b) return a.At < b.At end)
local want = {}
for i, s in o.Shots do
	local to = if o.Shots[i + 1] then o.Shots[i + 1].At else o.Length
	for _, u in { 0.2, 0.55, 0.9 } do table.insert(want, { s.At + (to - s.At) * u, i, s, u }) end
end
local function shown(p) while p do if p == SET then return true end p = rawget(p, "_").Parent end return false end
local function row(...) print("@" .. table.concat({ ... }, "|")) end
local function frame(c) local t = { c.p.X - 9000, c.p.Y - 3000, c.p.Z } for i = 1, 9 do t[i + 3] = c.r[i] end for i, v in t do t[i] = string.format("%.4f", v) end return table.concat(t, " ") end
local function grown(a, b) return if b == 0 then 1 else a / b end -- a flat mesh has no height
local k, at = 1, 1
while film.T < o.Length and want[at] do
	while o.Cues[k] and o.Cues[k].At <= film.T do if o.Cues[k].Do then pcall(o.Cues[k].Do, film) end k += 1 end
	me.T = film.T
	do -- the lens, for a film that asks where it stands
		local n = film:Shot()
		local s = o.Shots[n]
		local u = math.clamp((film.T - s.At) / ((if o.Shots[n + 1] then o.Shots[n + 1].At else o.Length) - s.At), 0, 1)
		workspace.CurrentCamera.CFrame = CFrame.lookAt(along(s.Cam, u, space), along(s.Look, u, space))
	end
	X.Step(w, film, 1 / 30)
	me.Torso.CFrame, me.Head.CFrame, me.Hand.CFrame = me.Feet * CFrame.new(0, 4, 0), me.Feet * CFrame.new(0, 5.4, 0), me.Feet * CFrame.new(1, 4, -2)
	if X.Late then X.Late(w, film) end
	local q = want[at]
	if film.T >= q[1] then
		at += 1
		local s, u = q[3], (EASE[q[3].Ease or "Move"] or EASE.Move)(q[4])
		local eye, look = along(s.Cam, u, space), along(s.Look, u, space)
		row("SHOT", q[2], string.format("%.2f", film.T), frame(CFrame.lookAt(eye, look)), pair(s.Mm, u, 35), o.Look and o.Look.Sky or "", (function(v) return string.format("%.3f %.3f %.3f", v.X, v.Y, v.Z) end)(Lighting.FilmSky.SkyboxOrientation), (Lighting.FilmSky.SkyboxUp:gsub("rbxassetid://", "")))
		row("HIM", frame(me.Feet))
		for _, r in PAIRS do if r.on and r.cf then row("WINGS", r.Tier, frame(r.cf), r.k) end end
		for _, p in ALL do
			if shown(p) and p.Transparency < 0.9 then
				row("PART", p.Name, string.format("%.4f %.4f %.4f", grown(p.Size.X, p.MeshSize.X), grown(p.Size.Y, p.MeshSize.Y), grown(p.Size.Z, p.MeshSize.Z)), frame(p.CFrame), string.format("%.3f %.3f %.3f", p.Color.R, p.Color.G, p.Color.B), if p.Material == "Neon" then 1 else 0)
			end
		end
	end
	film.T += 1 / 30
	film.Real = film.T
end
print("OK", at - 1, "pictures")
