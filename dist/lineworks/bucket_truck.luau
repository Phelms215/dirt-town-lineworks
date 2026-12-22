-- Lineworks bucket truck: keeps the bucket level, holds the booms until the outriggers are down, and stows on one key.
local LEGS = { "leg_fl", "leg_fr", "leg_rl", "leg_rr" }
local SIDE = { 1, -1, 1, -1 }          -- + on the truck's left
local AHEAD = { 2.7, 2.7, -2.7, -2.7 }
local PLANTED = 0.35                   -- m of leg stroke that counts as set
local OVER_CAB = 100                   -- deg of slew past which the elbow swings over the cab
local CLEAR = 25                       -- deg the lower boom needs there

local chassis, basket = machine.body("chassis"), machine.body("basket")
local slew, lower, upper = machine.ram("slew_ram"), machine.ram("lower_ram"), machine.ram("upper_ram")
local reach, level = machine.ram("reach_ram"), machine.ram("level_ram")
local legs = {}
for i, n in LEGS do legs[i] = machine.ram(n .. "_ram") end

local TUR = vector.create(0, 1.8, -0.7)
local PIV = vector.create(0, 3.15, -0.7)
local ELB = vector.create(0, 3.15, -5.4)
local LEV = vector.create(0.84, 3.15, -0.6)
local CAB = vector.create(0.62, 1.93, 2.12)
local ALOFT = vector.create(1.24, 2.69, -0.84)
local LOWER_RATE, UPPER_RATE, LEVEL_RATE, SLEW_RATE = 15, 22, 70, 22
local REACH_RATE, POD_RATE, POD_TURN = 0.65, 10, 120
local pod = { machine.ram("pod_x_ram"), machine.ram("pod_y_ram"), machine.ram("pod_z_ram"), machine.ram("pod_w_ram") }
local pod_turn = machine.ram("pod_turn_ram")

local POD_GAIN, POD_DAMP = 13, 0.35

local fine, stowing, quiet = false, false, 0
local aloft = false                    -- whether the operator is up in the bucket
local was_aloft, last_at, last_yaw = false, nil, 0
local eased = { slew = 0, lower = 0, upper = 0, reach = 0 }

local function say(text)
	if quiet <= 0 then
		machine.toast(text)
		quiet = 2
	end
end

local function toward(at, target, rate)
	return math.clamp((target - at) / rate * 2, -1, 1)
end

local function ease(name, want, dt)
	local at = eased[name]
	at += math.clamp(want - at, -dt / 0.5, dt / 0.5)
	eased[name] = at
	return at
end

-- Turns a point about the x axis (deg, + tips +z down) and about the y axis (+ to the left).
local function tip(v, deg)
	local c, s = math.cos(math.rad(deg)), math.sin(math.rad(deg))
	return vector.create(v.x, v.y * c - v.z * s, v.y * s + v.z * c)
end
local function yaw(v, deg)
	local c, s = math.cos(math.rad(deg)), math.sin(math.rad(deg))
	return vector.create(v.x * c + v.z * s, v.y, v.z * c - v.x * s)
end

-- Where the operator's place in the bucket is now, in the truck's own frame.
local function bucket_seat()
	local p = tip(ALOFT - LEV, machine.joint("level")) + LEV + vector.create(0, 0, machine.joint("reach"))
	p = tip(p - ELB, -machine.joint("upper")) + ELB
	p = tip(p - PIV, machine.joint("lower")) + PIV
	return yaw(p - TUR, machine.joint("slew")) + TUR
end

local function carry_operator(dt)
	local at = if aloft then bucket_seat() - CAB else vector.create(0, 0, 0)
	local turn = if aloft then machine.joint("slew") else 0
	if aloft ~= was_aloft then last_at, was_aloft = nil, aloft end   -- a change of place is a jump, not a speed to keep up
	local was, was_turn = last_at or at, if last_at then last_yaw else turn
	last_at, last_yaw = at, turn
	-- Fore and aft is shared by two sliders, one riding on the other, for twice the speed.
	-- A slider answers a little late, so its own speed is held back against, or it runs past and bounces.
	local go = (at - was) / dt * (1 + POD_DAMP)
	local off = at - vector.create(machine.joint("pod_x"), machine.joint("pod_y"), machine.joint("pod_z") + machine.joint("pod_w"))
	local moving = vector.create(machine.joint_speed("pod_x"), machine.joint_speed("pod_y"), machine.joint_speed("pod_z") + machine.joint_speed("pod_w"))
	local ask = (go + off * POD_GAIN - moving * POD_DAMP) / POD_RATE
	pod[1]:ask(math.clamp(ask.x, -1, 1))
	pod[2]:ask(math.clamp(ask.y, -1, 1))
	pod[3]:ask(math.clamp(ask.z / 2, -1, 1))
	pod[4]:ask(math.clamp(ask.z / 2, -1, 1))
	pod_turn:ask(math.clamp(((turn - was_turn) / dt + (turn - machine.joint("pod_turn")) * 8) / POD_TURN, -1, 1))
end

function step(dt)
	quiet -= dt
	local a, b = machine.joint("lower"), machine.joint("upper")
	local turn, out = machine.joint("slew"), machine.joint("reach")
	local stowed = a < 1.5 and b < 1.5 and out < 0.05 and math.abs(turn) < 1.5
	local planted = true
	for _, n in LEGS do
		if machine.joint(n) < PLANTED then planted = false end
	end

	-- Outriggers. A high corner presses slower, so the truck comes up level.
	local press = machine.lever("legs")
	if press < 0 and not stowed then
		press = 0
		say("Stow the booms before lifting the outriggers (P)")
	end
	local ahead, right = chassis:forward(), chassis:right()
	for i in LEGS do
		local high = AHEAD[i] * ahead.y - SIDE[i] * right.y
		legs[i]:ask(press * math.clamp(1 - math.sign(press) * 12 * high, 0.15, 1))
	end

	local s, l = machine.lever("slew"), machine.lever("lower")
	local u, r = machine.lever("upper"), machine.lever("reach")
	local touched = s ~= 0 or l ~= 0 or u ~= 0 or r ~= 0

	if machine.pressed("fine") then
		fine = not fine
		machine.toast(if fine then "Fine movements" else "Normal speed")
	end
	if machine.pressed("stow") then
		stowing = not stowing and not stowed
		machine.toast(if stowing then "Stowing booms" elseif stowed then "Booms are stowed" else "Stow stopped")
	end
	if touched then stowing = false end

	if stowing then
		-- In, up clear of the cab, fold, turn home, then down on the rest.
		s, l, u, r = 0, 0, 0, 0
		if out > 0.02 then r = toward(out, 0, REACH_RATE)
		elseif b > 0.5 or math.abs(turn) > 0.5 then
			if a < 40 and (b > 0.5 or math.abs(turn) > OVER_CAB) then l = 1
			elseif b > 0.5 then u = toward(b, 0, UPPER_RATE)
			else s = toward(turn, 0, SLEW_RATE) end
		elseif a > 0.3 then l = toward(a, 0, LOWER_RATE)
		else
			stowing = false
			machine.toast("Booms stowed")
		end
	elseif fine then
		s, l, u, r = s * 0.3, l * 0.3, u * 0.3, r * 0.3
	end

	if touched or stowing then
		if math.abs(machine.forward_speed()) > 0.3 then
			say("Stop the truck first")
			s, l, u, r = 0, 0, 0, 0
		elseif touched and not planted then
			say("Set the outriggers first (End)")
			s, l, u, r = 0, 0, 0, 0
		elseif chassis:up().y < 0.985 and touched then
			say("Truck is not level: bring the booms in")
			r = math.min(r, 0)
			u = math.min(u, 0)
		end
	end

	-- The elbow must stay above the cab.
	if a < CLEAR + 1 and math.abs(turn) > OVER_CAB - 3 then
		if l < 0 then
			l = 0
			say("The boom is over the cab")
		end
		if a < CLEAR and s * turn > 0 then
			s = 0
			say("Raise the lower boom to clear the cab")
		end
	end

	s, l, u, r = ease("slew", s, dt), ease("lower", l, dt), ease("upper", u, dt), ease("reach", r, dt)
	slew:ask(s)
	lower:ask(l)
	upper:ask(u)
	reach:ask(r)

	-- Level the bucket off its own tilt, helped along by what the booms are doing.
	local tilt = math.deg(math.atan2(basket:forward().y, basket:up().y))
	level:ask(math.clamp((u * UPPER_RATE - l * LOWER_RATE + tilt * 6) / LEVEL_RATE, -1, 1))

	if machine.pressed("aloft") then
		if not aloft and math.abs(machine.forward_speed()) > 0.3 then
			say("Stop the truck first")
		elseif not stowed then
			say("Stow the booms first (P)")       -- from up there it would be a flight, not a step
		else
			aloft = not aloft
			machine.toast(if aloft then "To the bucket" else "To the cab")
		end
	end
	if math.abs(machine.forward_speed()) > 1.5 then
		if stowed then aloft = false else say("Booms are not stowed!") end
	end
	carry_operator(dt)
end
