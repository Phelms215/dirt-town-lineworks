-- Shows each tool either on its hook or in the operator's hand, and works the one in use.
local function pair(name) return { hung = machine.part("hung_" .. name), held = machine.part("held_" .. name) } end
local RIGHT, LEFT = { pair("remote"), pair("drill"), pair("cutters") }, { pair("bag") }
local bit, jaw = machine.part("held_drill_bit"), machine.part("held_cutters_jaw")
local spin = 0
local TUR = vector.create(0, 1.8, -0.7)
local PIV = vector.create(0, 3.15, -0.7)
local ELB = vector.create(0, 3.15, -5.4)
local LEV = vector.create(0.84, 3.15, -0.6)
local CAB = vector.create(0.62, 1.93, 2.12)
local ALOFT = vector.create(1.24, 2.77, -0.6)
local SPOTS = { vector.create(0.295, 0, 0.42), vector.create(-0.295, 0, 0.42), vector.create(-0.295, 0, 0.18), vector.create(0.274, 0, 0.18) }
local LOWER_RATE, UPPER_RATE, LEVEL_RATE, SLEW_RATE = 15, 22, 70, 22
local REACH_RATE, POD_RATE, POD_TURN = 0.65, 10, 120
local GLOW, MARK = {}, {}
for i, name in { "remote", "drill", "cutters", "bag" } do GLOW[i], MARK[i] = machine.part("glow_" .. name), machine.part("mark_" .. name) end

local function yaw(v, deg)
	local c, s = math.cos(math.rad(deg)), math.sin(math.rad(deg))
	return vector.create(v.x * c + v.z * s, v.y, v.z * c - v.x * s)
end
local function tip(v, deg)
	local c, s = math.cos(math.rad(deg)), math.sin(math.rad(deg))
	return vector.create(v.x, v.y * c - v.z * s, v.y * s + v.z * c)
end

-- How far fore (+) or aft of the bucket's middle he stands, m, read back off the joints.
local function slid()
	local p = CAB + vector.create(machine.joint("pod_x"), machine.joint("pod_y"), machine.joint("pod_z") + machine.joint("pod_w"))
	p = yaw(p - TUR, -machine.joint("slew")) + TUR
	p = tip(p - PIV, -machine.joint("lower")) + PIV
	p = tip(p - ELB, machine.joint("upper")) + ELB
	return (tip(p - vector.create(0, 0, machine.joint("reach")) - LEV, -machine.joint("level")) + LEV - ALOFT).z
end

-- Which hook he faces, 1 to 4 (remote, drill, cutters, bag), or nil. The step and the render script both work it out, alike.
local function facing_hook()
	if vector.magnitude(vector.create(machine.joint("pod_x"), machine.joint("pod_y"), machine.joint("pod_z") + machine.joint("pod_w"))) < 1 then return nil end
	local z, turn = slid(), machine.joint("pod_turn") - machine.joint("slew")
	local best, near = nil, 20
	for i, at in SPOTS do
		local d = math.abs((turn - math.deg(math.atan2(at.x, at.z - z)) + 180) % 360 - 180)
		if d < near then best, near = i, d end
	end
	return best
end

-- A dial stands at 40 degrees a tool, and up to 15 more while the tool is worked. One on the move shows an empty hand.
local function read(dial)
	local at = machine.joint(dial)
	local n = math.floor((at + 5) / 40)
	if math.abs(machine.joint_speed(dial)) > 90 then n = 0 end
	return n, math.clamp((at - n * 40) / 15, 0, 1)
end

local function show(tools, n)
	for i, t in tools do
		t.held:turn(if i == n then 0 else 180)
		t.hung:turn(if i == n then 180 else 0)
	end
end

function render(dt)
	local right, work = read("hand_r")
	show(RIGHT, right)
	local left = read("hand_l")
	show(LEFT, left)
	-- What he faces glows: the tool on its hook, or the bare hook if that tool is in his hand.
	local aim = facing_hook()
	for i = 1, 4 do
		local held = if i == 4 then left == 1 else right == i
		GLOW[i]:turn(if i == aim and not held then 0 else 180)
		MARK[i]:turn(if i == aim and held then 0 else 180)
	end
	if right == 2 and work > 0.2 then spin = (spin + work * 1400 * dt) % 360 end
	bit:turn(spin)
	jaw:turn(if right == 3 then 23 * work else 0)
end
