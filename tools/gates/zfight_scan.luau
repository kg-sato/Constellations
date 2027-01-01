--!nocheck
-- zfight_scan (coordinator gate, Edit): finds coplanar, same-facing, overlapping faces of Block parts (z-fighting).
-- Usage: python tools/studio.py luau tools/gates/zfight_scan.luau   -> "ZFIGHT n=<count>" + up to 40 pairs.
-- Checks Part (Block shape) and SpawnLocation faces in workspace; skips invisible parts. Rotated parts are handled
-- (plane key = rounded world normal + plane distance; overlap = 2D separating-axis test in the plane).
-- The sets of the films do not stand in the workspace: they are measured while their film plays, with the faces of their real meshes:
-- python tools/film_lab.py <you> <case> scan=1, then python tools/film_scan.py report <case> z (tools/gates/film_scan.luau writes down where all of it stood).
local EPS_D = 0.01 -- plane distance tolerance (studs)
local MIN_AREA = 0.05 -- ignore slivers

local faces = {}
local buckets = {}

local function key(n: Vector3, d: number)
	return string.format("%d,%d,%d|%d", math.round(n.X * 1000), math.round(n.Y * 1000), math.round(n.Z * 1000), math.round(d / EPS_D))
end

local function addFace(part, n, u, v, center, hu, hv)
	local d = n:Dot(center)
	local f = { part = part, n = n, u = u, v = v, c = center, hu = hu, hv = hv, d = d }
	faces[#faces + 1] = f
	-- put the face in its bucket and the neighbour buckets (distance rounding edge)
	for _, dd in { 0, -EPS_D, EPS_D } do
		local k = key(n, d + dd)
		local b = buckets[k]
		if not b then
			b = {}
			buckets[k] = b
		end
		b[#b + 1] = f
	end
end

for _, p in workspace:GetDescendants() do
	if p:IsA("Part") and p.Shape == Enum.PartType.Block and p.Transparency < 0.95 then
		local cf, s = p.CFrame, p.Size / 2
		local R, U, L = cf.RightVector, cf.UpVector, -cf.LookVector -- L = +Z axis of the part
		local c = cf.Position
		addFace(p, R, U, L, c + R * s.X, s.Y, s.Z)
		addFace(p, -R, U, L, c - R * s.X, s.Y, s.Z)
		addFace(p, U, R, L, c + U * s.Y, s.X, s.Z)
		addFace(p, -U, R, L, c - U * s.Y, s.X, s.Z)
		addFace(p, L, R, U, c + L * s.Z, s.X, s.Y)
		addFace(p, -L, R, U, c - L * s.Z, s.X, s.Y)
	end
end

local function corners(f)
	return {
		f.c + f.u * f.hu + f.v * f.hv,
		f.c + f.u * f.hu - f.v * f.hv,
		f.c - f.u * f.hu - f.v * f.hv,
		f.c - f.u * f.hu + f.v * f.hv,
	}
end

local function overlapArea(a, b)
	-- SAT on the 4 in-plane axes; returns approx overlap (product of 1D overlaps on a's axes) or 0
	local ca, cb = corners(a), corners(b)
	local minOverlap = math.huge
	for _, ax in { a.u, a.v, b.u, b.v } do
		local amin, amax, bmin, bmax = math.huge, -math.huge, math.huge, -math.huge
		for _, q in ca do
			local t = ax:Dot(q)
			amin, amax = math.min(amin, t), math.max(amax, t)
		end
		for _, q in cb do
			local t = ax:Dot(q)
			bmin, bmax = math.min(bmin, t), math.max(bmax, t)
		end
		local o = math.min(amax, bmax) - math.max(amin, bmin)
		if o <= 0.001 then
			return 0
		end
		minOverlap = math.min(minOverlap, o)
	end
	-- area estimate on a's own axes
	local function span(ax, cs)
		local lo, hi = math.huge, -math.huge
		for _, q in cs do
			local t = ax:Dot(q)
			lo, hi = math.min(lo, t), math.max(hi, t)
		end
		return lo, hi
	end
	local a1, a2 = span(a.u, ca)
	local b1, b2 = span(a.u, cb)
	local a3, a4 = span(a.v, ca)
	local b3, b4 = span(a.v, cb)
	return math.max(0, math.min(a2, b2) - math.max(a1, b1)) * math.max(0, math.min(a4, b4) - math.max(a3, b3))
end

local seen = {}
local hits = {}
for _, b in buckets do
	for i = 1, #b do
		local fa = b[i]
		for j = i + 1, #b do
			local fb = b[j]
			if fa.part ~= fb.part and fa.n:Dot(fb.n) > 0.999 and math.abs(fa.d - fb.d) < EPS_D then
				local id = fa.part:GetDebugId() .. "|" .. fb.part:GetDebugId() .. "|" .. tostring(fa.n)
				if not seen[id] then
					seen[id] = true
					local area = overlapArea(fa, fb)
					if area > MIN_AREA then
						hits[#hits + 1] = string.format("%s <> %s (area %.1f, normal %s)", fa.part:GetFullName(), fb.part:GetFullName(), area, tostring(fa.n))
					end
				end
			end
		end
	end
end

table.sort(hits)
local out = { string.format("ZFIGHT n=%d (faces %d)", #hits, #faces) }
for i = 1, math.min(#hits, 40) do
	out[#out + 1] = hits[i]
end
return table.concat(out, "\n")
