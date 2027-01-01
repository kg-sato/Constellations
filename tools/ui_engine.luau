-- The stand-in engine of tools/ui_paint.py: enough of Roblox's instances, layout, tweens and clock to run the game's own client
-- modules under luau.exe and to say where every piece of a screen lies. Not a script of the game.
-- ui_paint.py puts SETUP (what the run needs) before it and the modules' sources (MODULES) after it.
local rawtype, realtype = type, typeof
local NOW = 0
os = setmetatable({ clock = function() return NOW end, time = function() return 1798300000 + math.floor(NOW) end }, { __index = os })
typeof = function(v)
	local m = getmetatable(v)
	return if rawtype(m) == "table" and m.T then m.T else realtype(v)
end
type = function(v) -- the engine's values are no tables to a script
	local m = getmetatable(v)
	return if rawtype(m) == "table" and m.T then "userdata" else rawtype(v)
end
warn = function(...) print("WARN", ...) end
tick, time = os.clock, os.clock
shared = {}

---------------------------------------------------------------------------------------------------- values
Vector2 = {}
local v2mt = { T = "Vector2" }
local function V2(x, y) return setmetatable({ X = x or 0, Y = y or 0 }, v2mt) end
v2mt.__index = function(v, k)
	if k == "Magnitude" then return math.sqrt(v.X ^ 2 + v.Y ^ 2) end
	if k == "Unit" then local m = math.max(1e-9, v.Magnitude) return V2(v.X / m, v.Y / m) end
	if k == "Lerp" then return function(a, b, t) return V2(a.X + (b.X - a.X) * t, a.Y + (b.Y - a.Y) * t) end end
	return nil
end
v2mt.__add = function(a, b) return V2(a.X + b.X, a.Y + b.Y) end
v2mt.__sub = function(a, b) return V2(a.X - b.X, a.Y - b.Y) end
v2mt.__unm = function(a) return V2(-a.X, -a.Y) end
v2mt.__mul = function(a, b) if rawtype(a) == "number" then a, b = b, a end return if rawtype(b) == "number" then V2(a.X * b, a.Y * b) else V2(a.X * b.X, a.Y * b.Y) end
v2mt.__div = function(a, b) return if rawtype(b) == "number" then V2(a.X / b, a.Y / b) else V2(a.X / b.X, a.Y / b.Y) end
v2mt.__eq = function(a, b) return a.X == b.X and a.Y == b.Y end
Vector2.new, Vector2.zero, Vector2.one = V2, V2(0, 0), V2(1, 1)

Vector3 = {}
local v3mt = { T = "Vector3" }
local function V3(x, y, z) return setmetatable({ X = x or 0, Y = y or 0, Z = z or 0 }, v3mt) end
local v3 = {
	Lerp = function(a, b, t) return V3(a.X + (b.X - a.X) * t, a.Y + (b.Y - a.Y) * t, a.Z + (b.Z - a.Z) * t) end,
	Dot = function(a, b) return a.X * b.X + a.Y * b.Y + a.Z * b.Z end,
	Cross = function(a, b) return V3(a.Y * b.Z - a.Z * b.Y, a.Z * b.X - a.X * b.Z, a.X * b.Y - a.Y * b.X) end,
	Min = function(a, b) return V3(math.min(a.X, b.X), math.min(a.Y, b.Y), math.min(a.Z, b.Z)) end,
	Max = function(a, b) return V3(math.max(a.X, b.X), math.max(a.Y, b.Y), math.max(a.Z, b.Z)) end,
}
v3mt.__index = function(v, k)
	if k == "Magnitude" then return math.sqrt(v.X ^ 2 + v.Y ^ 2 + v.Z ^ 2) end
	if k == "Unit" then local m = math.max(1e-9, v.Magnitude) return V3(v.X / m, v.Y / m, v.Z / m) end
	return v3[k]
end
v3mt.__add = function(a, b) return V3(a.X + b.X, a.Y + b.Y, a.Z + b.Z) end
v3mt.__sub = function(a, b) return V3(a.X - b.X, a.Y - b.Y, a.Z - b.Z) end
v3mt.__unm = function(a) return V3(-a.X, -a.Y, -a.Z) end
v3mt.__mul = function(a, b) if rawtype(a) == "number" then a, b = b, a end return if rawtype(b) == "number" then V3(a.X * b, a.Y * b, a.Z * b) else V3(a.X * b.X, a.Y * b.Y, a.Z * b.Z) end
v3mt.__div = function(a, b) return if rawtype(b) == "number" then V3(a.X / b, a.Y / b, a.Z / b) else V3(a.X / b.X, a.Y / b.Y, a.Z / b.Z) end
v3mt.__eq = function(a, b) return a.X == b.X and a.Y == b.Y and a.Z == b.Z end
Vector3.new, Vector3.zero, Vector3.one = V3, V3(0, 0, 0), V3(1, 1, 1)
Vector3.xAxis, Vector3.yAxis, Vector3.zAxis = V3(1, 0, 0), V3(0, 1, 0), V3(0, 0, 1)

-- anything that only has to survive being asked (cameras, 3D places): every key and call answers with another one
local anymt = { T = "CFrame" }
local function any() return setmetatable({}, anymt) end
anymt.__index = function(t, k)
	if k == "Position" or k == "LookVector" or k == "RightVector" or k == "UpVector" then return V3(0, 0, -1) end
	if k == "X" or k == "Y" or k == "Z" then return 0 end
	return function() return any() end
end
anymt.__mul = function(a, b) return if typeof(b) == "Vector3" then b else any() end
for _, e in { "__add", "__sub", "__unm" } do anymt[e] = function() return any() end end
anymt.__call = function() return any() end
CFrame = setmetatable({ identity = any() }, { __index = function() return function() return any() end end })
Ray, Region3, PhysicalProperties, OverlapParams, RaycastParams = CFrame, CFrame, CFrame, CFrame, CFrame

UDim = {}
local udmt = { T = "UDim" }
local function UD(s, o) return setmetatable({ Scale = s or 0, Offset = o or 0 }, udmt) end
udmt.__eq = function(a, b) return a.Scale == b.Scale and a.Offset == b.Offset end
UDim.new = UD
UDim2 = {}
local u2mt = { T = "UDim2" }
local function U2(a, b, c, d) return setmetatable({ X = UD(a, b), Y = UD(c, d) }, u2mt) end
u2mt.__index = function(v, k)
	if k == "Lerp" then return function(a, b, t) return U2(a.X.Scale + (b.X.Scale - a.X.Scale) * t, a.X.Offset + (b.X.Offset - a.X.Offset) * t, a.Y.Scale + (b.Y.Scale - a.Y.Scale) * t, a.Y.Offset + (b.Y.Offset - a.Y.Offset) * t) end end
	if k == "Width" then return v.X elseif k == "Height" then return v.Y end
	return nil
end
u2mt.__add = function(a, b) return U2(a.X.Scale + b.X.Scale, a.X.Offset + b.X.Offset, a.Y.Scale + b.Y.Scale, a.Y.Offset + b.Y.Offset) end
u2mt.__sub = function(a, b) return U2(a.X.Scale - b.X.Scale, a.X.Offset - b.X.Offset, a.Y.Scale - b.Y.Scale, a.Y.Offset - b.Y.Offset) end
u2mt.__eq = function(a, b) return a.X == b.X and a.Y == b.Y end
UDim2.new = function(a, b, c, d) if rawtype(a) == "table" then return U2(a.Scale, a.Offset, b.Scale, b.Offset) end return U2(a, b, c, d) end
UDim2.fromScale = function(x, y) return U2(x, 0, y, 0) end
UDim2.fromOffset = function(x, y) return U2(0, x, 0, y) end

Color3 = {}
local cmt = { T = "Color3" }
local function C3(r, g, b) return setmetatable({ R = r or 0, G = g or 0, B = b or 0 }, cmt) end
local c3 = {
	Lerp = function(a, b, t) return C3(a.R + (b.R - a.R) * t, a.G + (b.G - a.G) * t, a.B + (b.B - a.B) * t) end,
	ToHSV = function(c)
		local hi, lo = math.max(c.R, c.G, c.B), math.min(c.R, c.G, c.B)
		local d, h = hi - lo, 0
		if d > 0 then
			if hi == c.R then h = ((c.G - c.B) / d) % 6 elseif hi == c.G then h = (c.B - c.R) / d + 2 else h = (c.R - c.G) / d + 4 end
		end
		return h / 6, if hi > 0 then d / hi else 0, hi
	end,
	ToHex = function(c) return string.format("%02x%02x%02x", math.round(c.R * 255), math.round(c.G * 255), math.round(c.B * 255)) end,
}
cmt.__index = c3
cmt.__eq = function(a, b) return a.R == b.R and a.G == b.G and a.B == b.B end
Color3.new = C3
Color3.fromRGB = function(r, g, b) return C3((r or 0) / 255, (g or 0) / 255, (b or 0) / 255) end
Color3.fromHex = function(s) s = string.gsub(s, "#", "") return Color3.fromRGB(tonumber(string.sub(s, 1, 2), 16), tonumber(string.sub(s, 3, 4), 16), tonumber(string.sub(s, 5, 6), 16)) end
Color3.fromHSV = function(h, s, v)
	local function f(n) local k = (n + h * 6) % 6 return v - v * s * math.max(0, math.min(k, 4 - k, 1)) end
	return C3(f(5), f(3), f(1))
end
Color3.toHSV = c3.ToHSV
local function keyed(T, K)
	local kmt, smt = { T = K }, { T = T }
	local key = { new = function(t, v, e) return setmetatable({ Time = t, Value = v, Envelope = e or 0 }, kmt) end }
	local seq = { new = function(a, b)
		assert(a ~= nil, "a sequence of nothing")
		local keys = if typeof(a) == "table" then a elseif b ~= nil then { key.new(0, a), key.new(1, b) } else { key.new(0, a), key.new(1, a) }
		return setmetatable({ Keypoints = keys }, smt)
	end }
	return seq, key
end
ColorSequence, ColorSequenceKeypoint = keyed("ColorSequence", "ColorSequenceKeypoint")
NumberSequence, NumberSequenceKeypoint = keyed("NumberSequence", "NumberSequenceKeypoint")
NumberRange = { new = function(a, b) return { Min = a, Max = b or a } end }
Rect = { new = function(a, b, c, d) if rawtype(a) == "table" then a, b, c, d = a.X, a.Y, b.X, b.Y end return setmetatable({ Min = V2(a, b), Max = V2(c, d) }, { T = "Rect" }) end }
Font = { new = function(f, w) return { Family = f, Weight = w } end, fromEnum = function(e) return { Family = e.Name } end, fromName = function(e) return { Family = e } end }
DateTime = { now = function() return { UnixTimestamp = os.time(), UnixTimestampMillis = os.time() * 1000 } end }
Random = { new = function(seed)
	local s = (seed or 7) % 2147483647
	local function n() s = (s * 48271 + 11) % 2147483647 return s / 2147483647 end
	return {
		NextNumber = function(_, a, b) a, b = a or 0, b or 1 return a + (b - a) * n() end,
		NextInteger = function(_, a, b) return math.floor(a + (b - a + 1) * n()) end,
		NextUnitVector = function() return V3(0, 1, 0) end,
		Shuffle = function(_, t) for i = #t, 2, -1 do local j = math.floor(1 + i * n()) t[i], t[j] = t[j], t[i] end end,
	}
end }
local enummt = { T = "EnumItem", __tostring = function(e) return "Enum." .. e.Of .. "." .. e.Name end }
Enum = setmetatable({}, { __index = function(t, of)
	local e = setmetatable({ GetEnumItems = function() return {} end }, { __index = function(s, name)
		local it = setmetatable({ Name = name, Of = of, Value = 0 }, enummt)
		rawset(s, name, it)
		return it
	end })
	rawset(t, of, e)
	return e
end })
TweenInfo = { new = function(t, style, dir, n, back, wait_) return { Time = t or 1, Style = (style or Enum.EasingStyle.Quad).Name, Dir = (dir or Enum.EasingDirection.Out).Name, N = n or 0, Back = back == true, Wait = wait_ or 0 } end }

---------------------------------------------------------------------------------------------------- the clock
local queue = {} -- { when, thread, args }
local function resume(co, ...)
	local ok, err = coroutine.resume(co, ...)
	if not ok then print("ERROR", debug.traceback(co, tostring(err))) end
end
local function thread(f) return if rawtype(f) == "thread" then f else coroutine.create(f) end
task = {
	spawn = function(f, ...) local co = thread(f) resume(co, ...) return co end,
	defer = function(f, ...) local co = thread(f) table.insert(queue, { NOW, co, { ... } }) return co end,
	delay = function(t, f, ...) local co = thread(f) table.insert(queue, { NOW + (t or 0), co, { ... } }) return co end,
	wait = function(t) local from = NOW table.insert(queue, { NOW + math.max(t or 0, 1e-4), coroutine.running(), {} }) coroutine.yield() return NOW - from end,
	cancel = function(co) for i = #queue, 1, -1 do if queue[i][2] == co then table.remove(queue, i) end end end,
}
wait, spawn, delay = task.wait, task.spawn, task.delay
local function signal()
	local s = { list = {} }
	function s:Connect(fn)
		local c = { Connected = true, fn = fn }
		function c:Disconnect() c.Connected = false local i = table.find(s.list, c) if i then table.remove(s.list, i) end end
		c.disconnect = c.Disconnect
		table.insert(s.list, c)
		return c
	end
	s.connect = s.Connect
	function s:Once(fn) local c c = s:Connect(function(...) c:Disconnect() fn(...) end) return c end
	function s:Wait() local co = coroutine.running() s:Once(function(...) resume(co, ...) end) return coroutine.yield() end
	function s:Fire(...) for _, c in table.clone(s.list) do if c.Connected then task.spawn(c.fn, ...) end end end
	return s
end
SIGNAL = signal

---------------------------------------------------------------------------------------------------- instances
local BASE = {
	Frame = "GuiObject", ScrollingFrame = "GuiObject", CanvasGroup = "GuiObject", ViewportFrame = "GuiObject", VideoFrame = "GuiObject", TextLabel = "GuiObject", ImageLabel = "GuiObject",
	TextButton = "GuiButton", ImageButton = "GuiButton", GuiButton = "GuiObject", TextBox = "GuiObject", GuiObject = "GuiBase2d", GuiBase2d = "Instance",
	ScreenGui = "LayerCollector", BillboardGui = "LayerCollector", SurfaceGui = "LayerCollector", LayerCollector = "GuiBase2d",
	UICorner = "UIComponent", UIStroke = "UIComponent", UIGradient = "UIComponent", UIScale = "UIComponent", UIPadding = "UIComponent", UIShadow = "UIComponent", UIAspectRatioConstraint = "UIConstraint", UISizeConstraint = "UIConstraint", UITextSizeConstraint = "UIConstraint",
	UIListLayout = "UILayout", UIGridLayout = "UILayout", UILayout = "UIComponent", UIConstraint = "UIComponent", UIComponent = "Instance",
	Part = "BasePart", MeshPart = "BasePart", BasePart = "PVInstance", Model = "PVInstance", WorldModel = "Model", PVInstance = "Instance", LocalScript = "LuaSourceContainer", ModuleScript = "LuaSourceContainer", LuaSourceContainer = "Instance",
}
local GUI = { AnchorPoint = V2(0, 0), Position = U2(0, 0, 0, 0), Size = U2(0, 0, 0, 0), BackgroundColor3 = C3(0.64, 0.64, 0.64), BackgroundTransparency = 0, BorderSizePixel = 1, Visible = true, ZIndex = 1, Rotation = 0, LayoutOrder = 0, ClipsDescendants = false, Active = false, Selectable = false, SizeConstraint = Enum.SizeConstraint.RelativeXY, AutomaticSize = Enum.AutomaticSize.None }
local IMG = { Image = "", ImageColor3 = C3(1, 1, 1), ImageTransparency = 0, ImageRectOffset = V2(0, 0), ImageRectSize = V2(0, 0), ScaleType = Enum.ScaleType.Stretch, TileSize = U2(1, 0, 1, 0), SliceCenter = Rect.new(0, 0, 0, 0), SliceScale = 1, IsLoaded = true }
local TXT = { Text = "", TextColor3 = C3(0, 0, 0), TextSize = 14, TextScaled = false, TextWrapped = false, TextTransparency = 0, TextStrokeTransparency = 1, MaxVisibleGraphemes = -1, Font = Enum.Font.Legacy, RichText = false, TextXAlignment = Enum.TextXAlignment.Center, TextYAlignment = Enum.TextYAlignment.Center, LineHeight = 1, ContentText = "", TextFits = true, LocalizedText = "" }
local DEF = {
	GuiObject = GUI, ImageLabel = IMG, ImageButton = IMG, TextLabel = TXT, TextButton = TXT, TextBox = TXT,
	CanvasGroup = { GroupTransparency = 0, GroupColor3 = C3(1, 1, 1) },
	ScrollingFrame = { CanvasPosition = V2(0, 0), CanvasSize = U2(0, 0, 0, 0), ScrollBarThickness = 8, ClipsDescendants = true, AutomaticCanvasSize = Enum.AutomaticSize.None, ScrollBarImageTransparency = 0, ScrollBarImageColor3 = C3(1, 1, 1) },
	ViewportFrame = { ImageColor3 = C3(1, 1, 1), ImageTransparency = 0 },
	UIGradient = { Color = ColorSequence.new(C3(1, 1, 1)), Transparency = NumberSequence.new(0), Rotation = 0, Offset = V2(0, 0), Enabled = true },
	UIStroke = { Color = C3(0, 0, 0), Thickness = 1, Transparency = 0, Enabled = true, ApplyStrokeMode = Enum.ApplyStrokeMode.Contextual, LineJoinMode = Enum.LineJoinMode.Round, BorderStrokePosition = Enum.BorderStrokePosition.Outer },
	UIShadow = { Color = C3(0, 0, 0), Transparency = 0.5, Enabled = true, BlurRadius = UD(0, 8), Offset = U2(0, 0, 0, 0), Spread = U2(0, 0, 0, 0) },
	UICorner = { CornerRadius = UD(0, 8) }, UIScale = { Scale = 1 }, UIAspectRatioConstraint = { AspectRatio = 1, AspectType = Enum.AspectType.FitWithinMaxSize, DominantAxis = Enum.DominantAxis.Width },
	UIListLayout = { Padding = UD(0, 0), FillDirection = Enum.FillDirection.Vertical, SortOrder = Enum.SortOrder.Name, HorizontalAlignment = Enum.HorizontalAlignment.Left, VerticalAlignment = Enum.VerticalAlignment.Top },
	UIPadding = { PaddingTop = UD(0, 0), PaddingBottom = UD(0, 0), PaddingLeft = UD(0, 0), PaddingRight = UD(0, 0) },
	ScreenGui = { Enabled = true, DisplayOrder = 0, IgnoreGuiInset = false, ScreenInsets = Enum.ScreenInsets.CoreUISafeInsets, ResetOnSpawn = true, ZIndexBehavior = Enum.ZIndexBehavior.Sibling },
	LayerCollector = { Enabled = true },
}
local inst, methods = { T = "Instance" }, {}
local P = setmetatable({}, { __mode = "k" }) -- instance -> { class, props, attrs, kids, parent, signals }
local GEN, ORDER = 0, 0
local rect
local function isa(class, name)
	while class do
		if class == name then return true end
		class = BASE[class] or (class ~= "Instance" and "Instance" or nil)
	end
	return false
end
local EVENTS = { Event = true, Changed = true, ChildAdded = true, ChildRemoved = true, DescendantAdded = true, DescendantRemoving = true, Destroying = true, AncestryChanged = true, AttributeChanged = true, Activated = true, MouseEnter = true, MouseLeave = true, MouseMoved = true, MouseButton1Down = true, MouseButton1Up = true, MouseButton1Click = true, InputBegan = true, InputEnded = true, InputChanged = true, TouchTap = true, SelectionGained = true, SelectionLost = true, FocusLost = true, Focused = true, RenderStepped = true, Heartbeat = true, Stepped = true, PreRender = true, PreSimulation = true, PostSimulation = true, CharacterAdded = true, PlayerAdded = true, PlayerRemoving = true, OnClientEvent = true, WindowFocused = true, WindowFocusReleased = true, LastInputTypeChanged = true, ScreenOrientationChanged = true, TagAdded = true, Triggered = true, Ended = true, Loaded = true, Completed = true, MenuOpened = true, MenuClosed = true, CharacterAppearanceLoaded = true, PromptShown = true, PromptHidden = true, PromptTriggered = true, PromptPurchaseFinished = true, PromptProductPurchaseFinished = true, PromptGamePassPurchaseFinished = true }
local function sig(o, name)
	local s = P[o].signals
	s[name] = s[name] or signal()
	return s[name]
end
inst.__index = function(o, k)
	local p = P[o]
	if methods[k] then return methods[k] end
	if k == "Parent" then return p.parent elseif k == "ClassName" then return p.class end
	local v = p.props[k]
	if v ~= nil then return v end
	if k == "AbsoluteSize" or k == "AbsoluteWindowSize" then local r = rect(o) return V2(r[3], r[4]) end
	if k == "AbsolutePosition" then local r = rect(o) return V2(r[1], r[2] - TOP) end
	if k == "AbsoluteCanvasSize" then local r = rect(o) return V2(r[3], math.max(r[4], r.content or 0, o.CanvasSize.Y.Offset)) end
	if k == "AbsoluteContentSize" then return V2(0, 0) end
	if k == "AbsoluteRotation" then return 0 end
	if k == "TextBounds" then local r = rect(o) local s = if o.TextScaled then math.min(r[4], r[3] / math.max(0.1, WIDTH(o.Text))) else o.TextSize return V2(WIDTH(o.Text) * s, s) end
	if EVENTS[k] then return sig(o, k) end
	local c = p.class
	while c do
		local d = DEF[c]
		if d and d[k] ~= nil then return d[k] end
		c = BASE[c]
	end
	for _, kid in p.kids do
		if P[kid].props.Name == k then return kid end
	end
	return nil
end
local STILL = { Text = true, ZIndex = true, ImageTransparency = true, ImageColor3 = true, BackgroundTransparency = true, BackgroundColor3 = true, TextTransparency = true, Image = true, Name = true, Color = true, Transparency = true, Offset = true }
inst.__newindex = function(o, k, v)
	local p = P[o]
	if k == "Parent" then
		if p.parent == v then return end
		if p.parent then
			local kids = P[p.parent].kids
			table.remove(kids, table.find(kids, o))
			sig(p.parent, "ChildRemoved"):Fire(o)
		end
		p.parent = v
		GEN += 1
		if v then
			table.insert(P[v].kids, o)
			sig(v, "ChildAdded"):Fire(o)
			local up = v
			while up do
				if P[up].signals.DescendantAdded then P[up].signals.DescendantAdded:Fire(o) end
				up = P[up].parent
			end
		end
		return
	end
	local was = o[k]
	p.props[k] = v
	if not STILL[k] then GEN += 1 end
	if was ~= v then
		local s = p.signals["@" .. k]
		if s then s:Fire() end
		if p.signals.Changed then p.signals.Changed:Fire(k) end
	end
end
inst.__tostring = function(o) return P[o].props.Name end
local function make(class, props, parent)
	ORDER += 1
	local o = setmetatable({}, inst)
	P[o] = { class = class, props = { Name = class }, attrs = {}, kids = {}, signals = {}, order = ORDER }
	for k, v in props or {} do P[o].props[k] = v end
	if parent then o.Parent = parent end
	return o
end
MAKE, DATA = make, P
Instance = { new = function(class, parent) return make(class, nil, parent) end, fromExisting = function(o) return o:Clone() end }
function methods.IsA(o, name) return isa(P[o].class, name) end
function methods.FindFirstChild(o, name, deep)
	for _, k in P[o].kids do if P[k].props.Name == name then return k end end
	if deep then for _, k in P[o].kids do local f = methods.FindFirstChild(k, name, true) if f then return f end end end
	return nil
end
function methods.WaitForChild(o, name, limit)
	local f = methods.FindFirstChild(o, name)
	local stop = NOW + (limit or 1e9)
	while not f do
		if coroutine.isyieldable() and NOW < stop then task.wait(0.03) elseif limit then return nil else error("no child " .. tostring(name) .. " in " .. tostring(o), 2) end
		f = methods.FindFirstChild(o, name)
	end
	return f
end
function methods.FindFirstChildOfClass(o, c) for _, k in P[o].kids do if P[k].class == c then return k end end return nil end
function methods.FindFirstChildWhichIsA(o, c, deep)
	for _, k in P[o].kids do if isa(P[k].class, c) then return k end end
	if deep then for _, k in P[o].kids do local f = methods.FindFirstChildWhichIsA(k, c, true) if f then return f end end end
	return nil
end
function methods.FindFirstAncestorOfClass(o, c) local u = P[o].parent while u and P[u].class ~= c do u = P[u].parent end return u end
function methods.FindFirstAncestorWhichIsA(o, c) local u = P[o].parent while u and not isa(P[u].class, c) do u = P[u].parent end return u end
function methods.FindFirstAncestor(o, n) local u = P[o].parent while u and P[u].props.Name ~= n do u = P[u].parent end return u end
function methods.GetChildren(o) return table.clone(P[o].kids) end
function methods.GetDescendants(o) local out = {} local function go(x) for _, k in P[x].kids do table.insert(out, k) go(k) end end go(o) return out end
function methods.IsDescendantOf(o, up) local u = P[o].parent while u do if u == up then return true end u = P[u].parent end return false end
function methods.IsAncestorOf(o, x) return methods.IsDescendantOf(x, o) end
function methods.ClearAllChildren(o) for _, k in table.clone(P[o].kids) do methods.Destroy(k) end end
function methods.Destroy(o) sig(o, "Destroying"):Fire() P[o].dead = true for _, k in table.clone(P[o].kids) do methods.Destroy(k) end o.Parent = nil end
function methods.Clone(o)
	local c = make(P[o].class, P[o].props)
	for k, v in P[o].attrs do P[c].attrs[k] = v end
	for _, k in P[o].kids do methods.Clone(k).Parent = c end
	return c
end
function methods.GetAttribute(o, k) return P[o].attrs[k] end
function methods.SetAttribute(o, k, v)
	if P[o].attrs[k] == v then return end
	P[o].attrs[k] = v
	if P[o].signals["#" .. k] then P[o].signals["#" .. k]:Fire() end
	if P[o].signals.AttributeChanged then P[o].signals.AttributeChanged:Fire(k) end
end
function methods.GetAttributes(o) return table.clone(P[o].attrs) end
function methods.GetAttributeChangedSignal(o, k) return sig(o, "#" .. k) end
local watched = {} -- { instance, last size }: AbsoluteSize has no setter, so it is compared after every step
function methods.GetPropertyChangedSignal(o, k)
	if k == "AbsoluteSize" or k == "TextBounds" or k == "AbsolutePosition" then
		k = "AbsoluteSize"
		if not P[o].watched then P[o].watched = true table.insert(watched, { o }) end
	end
	return sig(o, "@" .. k)
end
function methods.Fire(o, ...) sig(o, "Event"):Fire(...) end -- a BindableEvent
function methods.GetFullName(o) return P[o].props.Name end
function methods.GetPivot() return any() end
function methods.PivotTo() end
function methods.GetBoundingBox() return any(), V3(4, 4, 4) end
function methods.GetExtentsSize() return V3(4, 4, 4) end
function methods.IsLoaded() return true end
function methods.GetTags() return {} end
function methods.HasTag() return false end
function methods.AddTag() end
function methods.TweenPosition() end
function methods.BulkMoveTo() end
function methods.CaptureFocus() end
function methods.GetPlayers(o) return P[o].kids end
function methods.GetServerTimeNow() return os.time() end

---------------------------------------------------------------------------------------------------- layout
local function kidOf(o, class) for _, k in P[o].kids do if P[k].class == class then return k end end return nil end
local function sized(o, pw, ph)
	local s, c = o.Size, o.SizeConstraint.Name
	local rx, ry = if c == "RelativeYY" then ph else pw, if c == "RelativeXX" then pw else ph
	local w, h = s.X.Scale * rx + s.X.Offset, s.Y.Scale * ry + s.Y.Offset
	local a = kidOf(o, "UIAspectRatioConstraint")
	if a then
		local r = a.AspectRatio
		if w / math.max(h, 1e-6) > r then w = h * r else h = w / r end
	end
	local u = kidOf(o, "UIScale")
	if u then w, h = w * u.Scale, h * u.Scale end
	return w, h
end
function rect(o)
	local p = P[o]
	if p.gen == GEN then return p.rect end
	local up = p.parent
	local r
	if p.class == "ScreenGui" then
		local inset = o.ScreenInsets.Name ~= "None" and not o.IgnoreGuiInset and p.props.ScreenInsets ~= Enum.ScreenInsets.DeviceSafeInsets
		r = if o.ScreenInsets.Name == "TopbarSafeInsets" then { 112, 0, SCREEN.X - 160, TOP } elseif inset then { SAFE, TOP, SCREEN.X - 2 * SAFE, SCREEN.Y - TOP } else { 0, 0, SCREEN.X, SCREEN.Y }
	elseif not up or not isa(p.class, "GuiObject") then
		r = { 0, 0, SCREEN.X, SCREEN.Y }
	else
		local q = rect(up)
		local px, py, pw, ph = q[1], q[2], q[3], q[4]
		local pad = kidOf(up, "UIPadding")
		if pad then
			local l, t = pad.PaddingLeft.Scale * pw + pad.PaddingLeft.Offset, pad.PaddingTop.Scale * ph + pad.PaddingTop.Offset
			px, py = px + l, py + t
			pw, ph = pw - l - pad.PaddingRight.Scale * pw - pad.PaddingRight.Offset, ph - t - pad.PaddingBottom.Scale * ph - pad.PaddingBottom.Offset
		end
		if P[up].class == "ScrollingFrame" then px, py = px - up.CanvasPosition.X, py - up.CanvasPosition.Y end
		local list = kidOf(up, "UIListLayout")
		if P[up].class == "ScrollingFrame" and not list then pw, ph = math.max(pw, up.CanvasSize.X.Offset), math.max(ph, up.CanvasSize.Y.Offset) end -- a share is one of the canvas
		local w, h = sized(o, pw, ph)
		if list then
			local flat = list.FillDirection.Name == "Horizontal"
			local kids = {}
			for i, k in P[up].kids do if isa(P[k].class, "GuiObject") and k.Visible then table.insert(kids, { k, k.LayoutOrder, i }) end end
			table.sort(kids, function(a, b) return if a[2] ~= b[2] then a[2] < b[2] else a[3] < b[3] end)
			local gap = list.Padding.Scale * (if flat then pw else ph) + list.Padding.Offset
			local sum, at = -gap, 0
			for _, k in kids do
				local kw, kh = sized(k[1], pw, ph)
				if k[1] == o then at = sum + gap end
				sum += gap + (if flat then kw else kh)
			end
			local ha, va = list.HorizontalAlignment.Name, list.VerticalAlignment.Name
			local function start(name, whole, part) return if name == "Center" then (whole - part) / 2 elseif name == "Right" or name == "Bottom" then whole - part else 0 end
			r = if flat then { px + start(ha, pw, sum) + at, py + start(va, ph, h), w, h } else { px + start(ha, pw, w), py + start(va, ph, sum) + at, w, h }
			q.content = sum
		else
			local pos, an = o.Position, o.AnchorPoint
			r = { px + pos.X.Scale * pw + pos.X.Offset - an.X * w, py + pos.Y.Scale * ph + pos.Y.Offset - an.Y * h, w, h }
		end
	end
	p.rect, p.gen = r, GEN
	if p.class == "ScrollingFrame" then for _, k in P[o].kids do if isa(P[k].class, "GuiObject") then rect(k) break end end end
	return r
end

---------------------------------------------------------------------------------------------------- tweens
local EASE = {
	Linear = function(k) return k end, Quad = function(k) return k * k end, Cubic = function(k) return k ^ 3 end, Quart = function(k) return k ^ 4 end, Quint = function(k) return k ^ 5 end,
	Sine = function(k) return 1 - math.cos(k * math.pi / 2) end, Exponential = function(k) return if k <= 0 then 0 else 2 ^ (10 * (k - 1)) end, Circular = function(k) return 1 - math.sqrt(1 - k * k) end,
	Back = function(k) return k * k * (2.70158 * k - 1.70158) end, Elastic = function(k) return k end, Bounce = function(k) return k * k end,
}
local function ease(style, dir, k)
	local f = EASE[style] or EASE.Quad
	if dir == "In" then return f(k) elseif dir == "Out" then return 1 - f(1 - k) end
	return if k < 0.5 then f(2 * k) / 2 else 1 - f(2 - 2 * k) / 2
end
local function mix(a, b, t)
	if rawtype(a) == "number" then return a + (b - a) * t end
	local T = typeof(a)
	return if T == "UDim2" or T == "Color3" or T == "Vector2" or T == "Vector3" then a:Lerp(b, t) else b
end
local running = {}
local function tween(o, info, goal)
	local t = { Completed = signal(), PlaybackState = Enum.PlaybackState.Begin, Instance = o }
	function t:Play()
		t.from, t.start = {}, NOW + info.Wait
		for k in goal do t.from[k] = o[k] end
		for i = #running, 1, -1 do -- a new tween of the same property takes over
			local r = running[i]
			if r.Instance == o then for k in goal do r.goal[k] = nil end end
		end
		t.goal = table.clone(goal)
		table.insert(running, t)
	end
	function t:Cancel() local i = table.find(running, t) if i then table.remove(running, i) end end
	t.Pause, t.Destroy = t.Cancel, t.Cancel
	function t.step()
		local at = NOW - t.start
		if at < 0 then return end
		local one = math.max(info.Time, 1e-3) * (if info.Back then 2 else 1)
		local n = at / one
		local over = info.N >= 0 and n >= info.N + 1
		local k = if over then 1 else n % 1
		if info.Back then k = if over then 0 elseif k < 0.5 then 2 * k else 2 - 2 * k end
		k = ease(info.Style, info.Dir, k)
		for key, to in t.goal do o[key] = mix(t.from[key], to, k) end
		if over then
			t:Cancel()
			t.Completed:Fire(Enum.PlaybackState.Completed)
		end
	end
	return t
end

---------------------------------------------------------------------------------------------------- services
game = make("DataModel", { Name = "Game" })
workspace = make("Workspace", { Name = "Workspace" }, game)
Workspace = workspace
local camera = make("Camera", { ViewportSize = V2(SCREEN.X, SCREEN.Y), CFrame = any(), FieldOfView = 70 }, workspace)
workspace.CurrentCamera = camera
local lp = make("Player", { Name = "Player", UserId = 1, DisplayName = "Player" })
local remote = { FireServer = function() end, InvokeServer = function() end, OnClientEvent = signal() }
local mouse = { X = 0, Y = 0, Move = signal(), Button1Down = signal(), Button1Up = signal() }
local extra = {
	Players = { LocalPlayer = lp, GetPlayerByUserId = function() return lp end, GetUserThumbnailAsync = function() return "", true end },
	RunService = { IsStudio = function() return false end, IsClient = function() return true end, IsServer = function() return false end, IsRunning = function() return true end, BindToRenderStep = function(_, _, _, f) sig(game:GetService("RunService"), "RenderStepped"):Connect(f) end, UnbindFromRenderStep = function() end },
	TweenService = { Create = function(_, o, info, goal) return tween(o, info, goal) end, GetValue = function(_, k, s, d) return ease(s.Name, d.Name, k) end },
	TextService = { GetTextSize = function(_, text, size) return V2(WIDTH(text) * size, size) end, GetTextBoundsAsync = function() return V2(100, 20) end },
	ContentProvider = { PreloadAsync = function(_, list, f) if PRELOAD then PRELOAD() end for _, i in list do if f then f(tostring(i), Enum.AssetFetchStatus.Success) end end end, RequestQueueSize = 0 },
	UserInputService = { TouchEnabled = TOUCH, MouseEnabled = not TOUCH, KeyboardEnabled = not TOUCH, GamepadEnabled = false, GetFocusedTextBox = function() end, GetLastInputType = function() return if TOUCH then Enum.UserInputType.Touch else Enum.UserInputType.MouseMovement end, GetMouseLocation = function() return V2(0, 0) end, IsKeyDown = function() return false end, PreferredInput = if TOUCH then Enum.PreferredInput.Touch else Enum.PreferredInput.KeyboardAndMouse },
	GuiService = { ReducedMotionEnabled = CALM == true, GetGuiInset = function() return V2(0, TOP), V2(0, 0) end, IsTenFootInterface = function() return false end, TouchControlsEnabled = true, TopbarInset = Rect.new(0, 0, 100, TOP), PreferredTransparency = 1 },
	MarketplaceService = { GetProductInfoAsync = function() error("offline") end, GetProductInfo = function() error("offline") end, UserOwnsGamePassAsync = function() return false end },
	StarterGui = { SetCoreGuiEnabled = function() end, SetCore = function() end, GetCore = function() end },
	ReplicatedFirst = { RemoveDefaultLoadingScreen = function() end },
	HttpService = { JSONEncode = function() return "{}" end, JSONDecode = function() return {} end, GenerateGUID = function() return "id" end },
	ContextActionService = { BindAction = function() end, UnbindAction = function() end, BindActionAtPriority = function() end },
	CollectionService = { GetTagged = function() return {} end, GetInstanceAddedSignal = function() return signal() end, GetInstanceRemovedSignal = function() return signal() end },
	SoundService = { PlayLocalSound = function() end }, Lighting = {}, ReplicatedStorage = {}, Debris = { AddItem = function() end }, LocalizationService = { RobloxLocaleId = "en-us" }, PolicyService = {}, SocialService = {}, HapticService = {}, VRService = { VREnabled = false }, StarterPlayer = {}, Teams = {}, Chat = {}, TextChatService = {}, AnalyticsService = {},
}
local services = { Workspace = workspace }
function methods.GetService(_, name)
	if not services[name] then services[name] = make(name, extra[name] or {}, game) services[name].Name = name end
	return services[name]
end
lp.Parent = game:GetService("Players")
PLAYERGUI = make("PlayerGui", { Name = "PlayerGui" }, lp)
local scripts = make("PlayerScripts", { Name = "PlayerScripts" }, lp)
local RS = game:GetService("ReplicatedStorage")
if REMOTES then make("RemoteEvent", { Name = "HubAction" }, make("Folder", { Name = "Remotes" }, RS)) end
LP, RSTORE = lp, RS

local loaded = {}
function require(m)
	local src = P[m] and P[m].source
	assert(src, "require of " .. tostring(m))
	if loaded[src] == nil then
		loaded[src] = true
		loaded[src] = MODULES[src](m)()
	end
	return loaded[src]
end
-- the modules' tree: src/shared -> ReplicatedStorage.Shared (its Config beside it), src/client -> PlayerScripts
function PLANT(paths)
	for _, path in paths do
		local at = nil
		local rest = path
		if string.sub(path, 1, 18) == "src/shared/Config/" then at, rest = RS, "Config/" .. string.sub(path, 19)
		elseif string.sub(path, 1, 11) == "src/shared/" then at, rest = RS, "Shared/" .. string.sub(path, 12)
		else at, rest = scripts, string.sub(path, 12) end
		local bits = string.split(string.gsub(rest, "%.luau$", ""), "/")
		for i, name in bits do
			local kid = methods.FindFirstChild(at, name)
			at = kid or make(if i == #bits then "ModuleScript" else "Folder", { Name = name }, at)
		end
		P[at].source = path
	end
end

function STEP(dt)
	NOW += dt
	for _, t in table.clone(running) do
		if table.find(running, t) then
			if P[t.Instance].dead then t:Cancel() else t.step() end
		end
	end
	local due = {}
	for i = #queue, 1, -1 do if queue[i][1] <= NOW then table.insert(due, table.remove(queue, i)) end end
	table.sort(due, function(a, b) return a[1] < b[1] end)
	for _, q in due do resume(q[2], table.unpack(q[3])) end
	local run = game:GetService("RunService")
	for _, n in { "RenderStepped", "PreRender", "Heartbeat", "PreSimulation", "PostSimulation" } do sig(run, n):Fire(dt) end
	for _, w in watched do
		if not P[w[1]].dead then
			local r = rect(w[1])
			if w[2] ~= r[3] or w[3] ~= r[4] or w[4] ~= r[1] or w[5] ~= r[2] then
				w[2], w[3], w[4], w[5] = r[3], r[4], r[1], r[2]
				sig(w[1], "@AbsoluteSize"):Fire()
			end
		end
	end
end
function RUN(seconds, dt) for _ = 1, math.round(seconds / (dt or 1 / 30)) do STEP(dt or 1 / 30) end end
function CLOCK() return NOW end

---------------------------------------------------------------------------------------------------- the picture
local function txt(s) return '"' .. string.gsub(string.gsub(s, "[\\\"]", "\\%0"), "%c", " ") .. '"' end
local function f(...) local out = { ... } for i, v in out do out[i] = if v ~= v or math.abs(v) == math.huge then "0" else string.format("%.4g", v) end return "[" .. table.concat(out, ",") .. "]" end
local function n(v) return string.format("%.6g", v) end
local function col(c) return f(c.R, c.G, c.B) end
local function grad(g)
	local c, a = {}, {}
	for _, k in g.Color.Keypoints do table.insert(c, f(k.Time, k.Value.R, k.Value.G, k.Value.B)) end
	for _, k in g.Transparency.Keypoints do table.insert(a, f(k.Time, k.Value)) end
	return string.format('{"c":[%s],"a":[%s],"r":%s,"o":%s}', table.concat(c, ","), table.concat(a, ","), n(g.Rotation), f(g.Offset.X, g.Offset.Y))
end
local function draw(o, out)
	local p = P[o]
	if p.class == "ScreenGui" then if not o.Enabled then return end elseif not o.Visible then return end
	local r = rect(o)
	table.insert(out, string.format('{"k":%s,"n":%s,"x":%s,"y":%s,"w":%s,"h":%s', txt(p.class), txt(p.props.Name), n(r[1]), n(r[2]), n(r[3]), n(r[4])))
	if p.class ~= "ScreenGui" then
		if o.Rotation ~= 0 then table.insert(out, ',"rot":' .. n(o.Rotation)) end
		if o.BackgroundTransparency < 1 then table.insert(out, ',"bg":' .. col(o.BackgroundColor3) .. ',"ba":' .. n(1 - o.BackgroundTransparency)) end
		if o.ClipsDescendants then table.insert(out, ',"clip":1') end
		if rawtype(o.Image) == "string" and o.Image ~= "" and o.ImageTransparency < 1 then
			local a, b, t, s = o.ImageRectOffset, o.ImageRectSize, o.TileSize, o.SliceCenter
			table.insert(out, string.format(',"img":%s,"ic":%s,"ia":%s,"ir":%s,"st":%s,"tile":%s,"sl":%s,"ss":%s', txt(o.Image), col(o.ImageColor3), n(1 - o.ImageTransparency), f(a.X, a.Y, b.X, b.Y), txt(o.ScaleType.Name), f(t.X.Scale * r[3] + t.X.Offset, t.Y.Scale * r[4] + t.Y.Offset), f(s.Min.X, s.Min.Y, s.Max.X, s.Max.Y), n(o.SliceScale)))
		end
		if p.class == "ViewportFrame" then table.insert(out, ',"view":1,"ia":' .. n(1 - o.ImageTransparency)) end
		if p.class == "CanvasGroup" then table.insert(out, ',"ga":' .. n(1 - o.GroupTransparency) .. ',"gc":' .. col(o.GroupColor3)) end
		if rawtype(o.Text) == "string" and o.Text ~= "" and o.MaxVisibleGraphemes ~= 0 and o.TextTransparency < 1 then
			table.insert(out, string.format(',"text":%s,"tc":%s,"ta":%s,"ts":%s,"font":%s,"xa":%s,"wrap":%d', txt(o.Text), col(o.TextColor3), n(1 - o.TextTransparency), if o.TextScaled then "0" else n(o.TextSize), txt(o.Font.Name), txt(o.TextXAlignment.Name), if o.TextWrapped then 1 else 0))
		end
	end
	local strokes, kids = {}, {}
	for i, k in p.kids do
		local c = P[k].class
		if c == "UICorner" then table.insert(out, ',"cr":' .. f(k.CornerRadius.Scale, k.CornerRadius.Offset))
		elseif c == "UIGradient" and k.Enabled then table.insert(out, ',"grad":' .. grad(k))
		elseif c == "UIStroke" and k.Enabled and k.Transparency < 1 then
			local g = kidOf(k, "UIGradient")
			local thick = if P[k].props.StrokeSizingMode == Enum.StrokeSizingMode.ScaledSize then k.Thickness * math.min(r[3], r[4]) else k.Thickness
			table.insert(strokes, string.format('{"c":%s,"a":%s,"t":%s,"m":%s,"p":%s%s}', col(k.Color), n(1 - k.Transparency), n(thick), txt(k.ApplyStrokeMode.Name), txt(k.BorderStrokePosition.Name), if g then ',"grad":' .. grad(g) else ""))
		elseif c == "UIShadow" and k.Enabled then table.insert(out, ',"shadow":' .. f(k.Color.R, k.Color.G, k.Color.B, 1 - k.Transparency))
		elseif isa(c, "GuiObject") then table.insert(kids, { k, k.ZIndex, i }) end
	end
	if #strokes > 0 then table.insert(out, ',"strokes":[' .. table.concat(strokes, ",") .. "]") end
	table.sort(kids, function(a, b) return if a[2] ~= b[2] then a[2] < b[2] else a[3] < b[3] end)
	table.insert(out, ',"kids":[')
	local first = true
	for _, k in kids do
		local was = #out
		if not first then table.insert(out, ",") was += 1 end
		draw(k[1], out)
		if #out > was then first = false elseif not first then table.remove(out) end
	end
	table.insert(out, "]}")
end
function DUMP(name) -- one line: every gui on the screen, back to front
	local guis = {}
	for i, g in P[PLAYERGUI].kids do if P[g].class == "ScreenGui" and g.Enabled then table.insert(guis, { g, g.DisplayOrder, i }) end end
	table.sort(guis, function(a, b) return if a[2] ~= b[2] then a[2] < b[2] else a[3] < b[3] end)
	local out = {}
	for i, g in guis do
		if i > 1 then table.insert(out, ",") end
		draw(g[1], out)
	end
	print("DUMP " .. name .. " [" .. table.concat(out) .. "]")
end
