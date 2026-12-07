--!strict
-- CorridorMath (FROZEN CONTRACT, Wave 0): the 20-degree sky corridor shared by server validation and client flight.
-- docs/Constellation_V1_Tech_Spec.md section 2. s = distance along the corridor (0..2,700), (ox, oy) = tunnel offsets.
local ZonesConfig = require(script.Parent.Parent:WaitForChild("Config"):WaitForChild("ZonesConfig"))

local CorridorMath = {}

CorridorMath.ORIGIN = Vector3.new(0, 12, -90)
CorridorMath.SLOPE_RAD = math.rad(20)
CorridorMath.DIR = (CFrame.Angles(CorridorMath.SLOPE_RAD, 0, 0) * Vector3.new(0, 0, -1)).Unit -- (0, 0.342, -0.940)
CorridorMath.RIGHT = Vector3.new(1, 0, 0)
CorridorMath.UP = CorridorMath.RIGHT:Cross(CorridorMath.DIR).Unit -- (0, 0.940, 0.342)
CorridorMath.LENGTH = ZonesConfig.CORRIDOR_LENGTH

CorridorMath.HALF_WIDTH = 65 -- 130-stud playable tunnel width
CorridorMath.HALF_HEIGHT = 35 -- 70-stud vertical window

CorridorMath.GROUND_Y = ZonesConfig.GROUND_Y
CorridorMath.GROUND_WIDTH = ZonesConfig.GROUND_WIDTH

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
	if math.abs(ox) > CorridorMath.HALF_WIDTH - 10 then
		vx -= math.sign(ox) * 140 * dt
	end
	if math.abs(oy) > CorridorMath.HALF_HEIGHT - 6 then
		vy -= math.sign(oy) * 110 * dt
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

-- Ground landing point straight below corridor distance s (on the Ground Biome slab top, Y = GROUND_Y + 1).
function CorridorMath.groundZ(s: number): number
	return CorridorMath.ORIGIN.Z - s * math.cos(CorridorMath.SLOPE_RAD)
end

function CorridorMath.landingPoint(s: number, ox: number?): Vector3
	local x = math.clamp(ox or 0, -CorridorMath.GROUND_WIDTH / 2 + 8, CorridorMath.GROUND_WIDTH / 2 - 8)
	return Vector3.new(x, CorridorMath.GROUND_Y + 1, CorridorMath.groundZ(math.clamp(s, 0, CorridorMath.LENGTH)))
end

return CorridorMath
