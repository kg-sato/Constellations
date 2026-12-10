--!strict
-- CorridorMath (FROZEN CONTRACT, Wave 0): the 20-degree sky corridor shared by server validation and client flight.
-- docs/Constellation_V1_Tech_Spec.md section 2. s = distance along the corridor (0..4,050), (ox, oy) = tunnel offsets.
local ZonesConfig = require(script.Parent.Parent:WaitForChild("Config"):WaitForChild("ZonesConfig"))

local CorridorMath = {}

CorridorMath.ORIGIN = Vector3.new(0, 12, -90)
CorridorMath.SLOPE_RAD = math.rad(20)
CorridorMath.DIR = (CFrame.Angles(CorridorMath.SLOPE_RAD, 0, 0) * Vector3.new(0, 0, -1)).Unit -- (0, 0.342, -0.940)
CorridorMath.RIGHT = Vector3.new(1, 0, 0)
CorridorMath.UP = CorridorMath.RIGHT:Cross(CorridorMath.DIR).Unit -- (0, 0.940, 0.342)
CorridorMath.LENGTH = ZonesConfig.CORRIDOR_LENGTH

-- Day 5 (owner: "widen the playing part"): the flight window grew from 130 x 70 to 200 x 84 studs. Everything that
-- frames it (gates, beats, side props, storm clouds, the ring walk in SpawnPlan) is placed from these two numbers.
CorridorMath.HALF_WIDTH = 100 -- 200-stud playable tunnel width (65 until Day 5)
CorridorMath.HALF_HEIGHT = 42 -- 84-stud vertical window (35 until Day 5)


function CorridorMath.worldPos(s: number, ox: number?, oy: number?): Vector3
	return CorridorMath.ORIGIN + CorridorMath.DIR * s + CorridorMath.RIGHT * (ox or 0) + CorridorMath.UP * (oy or 0)
end

-- CFrame on the corridor looking forward (down the climb), up = corridor UP.
function CorridorMath.frameAt(s: number, ox: number?, oy: number?): CFrame
	local p = CorridorMath.worldPos(s, ox, oy)
	return CFrame.lookAt(p, p + CorridorMath.DIR, CorridorMath.UP)
end

-- Inverse: corridor coordinates (s, ox, oy) of a world point.
function CorridorMath.toCorridor(p: Vector3): (number, number, number)
	local d = p - CorridorMath.ORIGIN
	return d:Dot(CorridorMath.DIR), d:Dot(CorridorMath.RIGHT), d:Dot(CorridorMath.UP)
end

function CorridorMath.softClampOffsets(ox: number, oy: number, vx: number, vy: number, dt: number): (number, number, number, number)
	local clampedX = math.clamp(ox, -CorridorMath.HALF_WIDTH, CorridorMath.HALF_WIDTH)
	local clampedY = math.clamp(oy, -CorridorMath.HALF_HEIGHT, CorridorMath.HALF_HEIGHT)
	-- the push-back zones and strengths grew with the steering speed (FlightClient, Day 5: x 1.33)
	if math.abs(ox) > CorridorMath.HALF_WIDTH - 14 then
		vx -= math.sign(ox) * 190 * dt
	end
	if math.abs(oy) > CorridorMath.HALF_HEIGHT - 8 then
		vy -= math.sign(oy) * 135 * dt
	end
	return clampedX, clampedY, vx, vy
end

-- Swept-sphere test: eliminates .Touched tunnelling at 150-250 studs/sec.
function CorridorMath.didCrossSphere(prevPos: Vector3, currPos: Vector3, center: Vector3, radius: number): boolean
	local seg = currPos - prevPos
	local lenSq = seg:Dot(seg)
	if lenSq < 1e-6 then
		return (currPos - center).Magnitude <= radius
	end
	local t = math.clamp((center - prevPos):Dot(seg) / lenSq, 0, 1)
	return ((prevPos + seg * t) - center).Magnitude <= radius
end

function CorridorMath.getZoneAt(s: number): number
	return ZonesConfig.ZoneAt(s)
end

-- Day 3: no ground slabs. The flight ends where stamina runs out, in open sky: the stall point at (s, ox, oy) clamped
-- into the tunnel. The Icarus freefall and the pet rescue play from here (CutsceneClient).
function CorridorMath.landingPoint(s: number, ox: number?, oy: number?): Vector3
	return CorridorMath.worldPos(math.clamp(s, 0, CorridorMath.LENGTH), math.clamp(ox or 0, -CorridorMath.HALF_WIDTH, CorridorMath.HALF_WIDTH),
		math.clamp(oy or 0, -CorridorMath.HALF_HEIGHT, CorridorMath.HALF_HEIGHT))
end

return CorridorMath
