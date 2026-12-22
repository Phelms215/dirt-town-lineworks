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
local ALOFT = vector.create(1.24, 2.77, -0.6)
local SPOTS = { vector.create(0.295, 0, 0.42), vector.create(-0.295, 0, 0.42), vector.create(-0.295, 0, 0.18), vector.create(0.274, 0, 0.18) }
local LOWER_RATE, UPPER_RATE, LEVEL_RATE, SLEW_RATE = 15, 22, 70, 22
local REACH_RATE, POD_RATE, POD_TURN = 0.65, 10, 120
local pod = { machine.ram("pod_x_ram"), machine.ram("pod_y_ram"), machine.ram("pod_z_ram"), machine.ram("pod_w_ram") }
local pod_turn = machine.ram("pod_turn_ram")

local POD_GAIN, POD_DAMP = 13, 0.35

local trim = 0                         -- deg the bucket is leaned to stay level on a slope
local one_was, two_was, let_go = false, false, false
local fine, stowing, quiet = false, false, 0
-- What the operator can take off the hooks: the right hand's tools in the order T goes through them.
local TOOLS = { "Boom remote", "Drill", "Wire cutters" }
local REMOTE = 1
local hand_r, hand_l = machine.ram("hand_r_ram"), machine.ram("hand_l_ram")
local tool, bag = 0, false
local SLIDE = 0.33                     -- m he can slide from the middle to either end of the bucket
local slide, slide_speed = 0, 0        -- how far toward the front he stands, m, and how fast that changes, m/s
local facing = 0                       -- which way the operator faces in the bucket, deg to the left
local aloft = false                    -- whether the operator is up in the bucket
local booms_still = true
local TRIP = 0.6                       -- s the way between cab and bucket takes
local trip, set_off = nil, vector.create(0, 0, 0)      -- how long he has been on that way, and where he set off
local held, was_aloft, last_turn = false, false, nil      -- held: he stands still in his place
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

local function ease(name, want, dt, over)
	local at = eased[name]
	at += math.clamp(want - at, -dt / over, dt / over)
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

-- Where the operator's place, the middle of the bucket, is now in the truck's own frame, or will be `ahead` seconds on.
local function bucket_seat(ahead)
	local function at(n) return machine.joint(n) + (if ahead then machine.joint_speed(n) * ahead else 0) end
	local p = tip(ALOFT + vector.create(0, 0, slide + (ahead or 0) * slide_speed) - LEV, at("level")) + LEV + vector.create(0, 0, at("reach"))
	p = tip(p - ELB, -at("upper")) + ELB
	p = tip(p - PIV, at("lower")) + PIV
	return yaw(p - TUR, at("slew")) + TUR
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

-- A loaded save keeps the joints but not this script's memory, so where he was is read back off where his seat stands.
local fresh = true
local function recall()
	local at = vector.create(machine.joint("pod_x"), machine.joint("pod_y"), machine.joint("pod_z") + machine.joint("pod_w"))
	if vector.magnitude(at) < 1 then return end
	aloft, was_aloft = true, true
	slide = math.clamp(slid(), -SLIDE, SLIDE)
	facing = math.clamp(machine.joint("pod_turn") - machine.joint("slew"), -170, 170)
	tool = math.clamp(math.floor((machine.joint("hand_r") + 5) / 40), 0, #TOOLS)
	bag = machine.joint("hand_l") > 20
	trim = math.clamp(machine.joint("level") - machine.joint("upper") + machine.joint("lower"), -12, 12)
end

local function carry_operator(dt)
	local at = if aloft then bucket_seat() - CAB else vector.create(0, 0, 0)
	local turn = if aloft then math.clamp(machine.joint("slew") + facing, -172, 172) else 0
	if aloft ~= was_aloft then last_turn, was_aloft, held, trip = nil, aloft, false, 0 end   -- a change of place is a jump, not a speed to keep up
	-- The rams hold him dead still by themselves. Correcting every last millimetre only makes his view buzz, so once he is in his
	-- place nothing is asked of them until he, the booms or the truck has really moved.
	local at_now = vector.create(machine.joint("pod_x"), machine.joint("pod_y"), machine.joint("pod_z") + machine.joint("pod_w"))
	local off, off_turn = at - at_now, turn - machine.joint("pod_turn")
	local far = vector.magnitude(off)
	-- How fast his place moves, off the joints' own speeds, and he turns, off what was asked: he goes with the bucket, not after it.
	local go = if aloft and (slide_speed ~= 0 or not booms_still) then (bucket_seat(0.01) - CAB - at) / 0.01 else vector.create(0, 0, 0)
	local asked = if last_turn then (facing - last_turn) / dt else 0
	last_turn = facing
	local go_turn = asked + (if aloft and not booms_still then machine.joint_speed("slew") else 0)
	local resting = not trip and booms_still and asked == 0 and slide_speed == 0
	if resting and far < (if held then 0.012 else 0.003) and math.abs(off_turn) < (if held then 0.6 else 0.15) then
		held = true
		for _, r in pod do r:ask(0) end
		pod_turn:ask(0)
		return
	end
	held = false
	-- The way between cab and bucket is one planned move that starts and ends at rest, so however late the sliders answer they have
	-- next to no speed left when he gets there, and nothing to bounce with. Nothing is corrected on the way: a late slider makes up
	-- its own lag, and pushing it to catch up is what sent him past.
	if trip then
		if trip == 0 then set_off = at_now end
		local s = math.min(1, (trip + dt / 2) / TRIP)
		trip += dt
		local way = at - set_off
		off = vector.create(0, 0, 0)
		go += way * (30 * s * s * (1 - s) * (1 - s) / TRIP)
		if trip > TRIP + 0.2 then trip = nil end
	end
	local jump = far > 0.12
	local gain, damp = if jump then POD_GAIN else 6, if jump and not trip then POD_DAMP else 0
	local moving = vector.create(machine.joint_speed("pod_x"), machine.joint_speed("pod_y"), machine.joint_speed("pod_z") + machine.joint_speed("pod_w"))
	local ask = (go * (1 + damp) + off * gain - moving * damp) / POD_RATE
	pod[1]:ask(math.clamp(ask.x, -1, 1))
	pod[2]:ask(math.clamp(ask.y, -1, 1))
	-- Fore and aft is shared by two sliders, one riding on the other, for twice the speed.
	pod[3]:ask(math.clamp(ask.z / 2, -1, 1))
	pod[4]:ask(math.clamp(ask.z / 2, -1, 1))
	pod_turn:ask(math.clamp((go_turn + off_turn * 8) / POD_TURN, -1, 1))
end

local last_hook, looked, told = nil, 0, false
local note, since = nil, 9             -- what a click did, kept until the game takes another line, and how long since the last prompt
local NAMES = { "boom remote", "drill", "wire cutters", "fastener bag" }

local function set_dial(ram, name, n, work)
	local want = n * 40 + (if n > 0 then work * 15 else 0)
	local off = want - machine.joint(name)
	-- Working a tool moves its dial slowly; changing tools moves it fast, which the render script reads as an empty hand.
	local most = if math.abs(off) > 20 then 1 else 0.4
	ram:ask(math.clamp(off * 10 / 180, -most, most))
end

function step(dt)
	quiet -= dt
	if fresh then
		recall()
		fresh = false
	end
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
	if aloft and tool ~= REMOTE and not stowing then
		if s ~= 0 or l ~= 0 or u ~= 0 or r ~= 0 then say("Take the boom remote first (T)") end
		s, l, u, r = 0, 0, 0, 0
	end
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
	local guarded = a < CLEAR + 1 and math.abs(turn) > OVER_CAB - 3
	if guarded then
		if l < 0 then
			l = 0
			say("The boom is over the cab")
		end
		if a < CLEAR and s * turn > 0 then
			s = 0
			say("Raise the lower boom to clear the cab")
		end
	end

	-- By hand the booms start and stop slowly, so the bucket does not swing; stowing and the stop over the cab are brisker.
	local over = if stowing or guarded then 0.5 else 0.9
	s, l, u, r = ease("slew", s, dt, over), ease("lower", l, dt, over), ease("upper", u, dt, over), ease("reach", r, dt, over)
	slew:ask(s)
	lower:ask(l)
	upper:ask(u)
	reach:ask(r)
	booms_still = s == 0 and l == 0 and u == 0 and r == 0

	-- The bucket follows the booms' own angles, which the truck's rocking does not touch; its real tilt only trims that, slowly.
	local tilt = math.deg(math.atan2(basket:forward().y, basket:up().y))
	local off_level = b - a + trim - machine.joint("level")
	if math.abs(off_level) < 1.5 then trim = math.clamp(trim + tilt * 0.4 * dt, -12, 12) end
	level:ask(math.clamp((u * UPPER_RATE - l * LOWER_RATE + off_level * 5) / LEVEL_RATE, -1, 1))

	-- U flips two switches, and the drive lets go of W A S D while either is on. A script can only switch one off, so both are off while
	-- he is in the cab, and one of them on while he is up: a press then swaps them, and the truck stays still whatever comes of it.
	local one, two = machine.lever("aloft") ~= 0, machine.lever("aloft_too") ~= 0
	local switch = one or two
	local hands_were_off = one_was or two_was
	local flipped = (one ~= one_was or two ~= two_was) and not let_go and machine.occupied()      -- getting out drops both, which is no press
	one_was, two_was, let_go = one, two, false
	if flipped then
		if aloft and switch and not hands_were_off and not stowed then
			machine.toast("You can turn again")   -- they were off up here, after a load or getting back in: now one is on
		elseif not aloft and math.abs(machine.forward_speed()) > 0.3 then
			say("Stop the truck first")
		elseif not stowed then
			say("Stow the booms first (P)")       -- from up there it would be a flight, not a step
		else
			aloft = not aloft
			facing, slide, slide_speed = 0, 0, 0
			tool, bag = if aloft then REMOTE else 0, false
			machine.toast(if aloft then "To the bucket" else "To the cab")
		end
	end
	if math.abs(machine.forward_speed()) > 1.5 then
		if stowed then aloft = false else say("Booms are not stowed!") end
	end
	if one and not aloft then
		machine.release("aloft")
		let_go = true
	end
	if two and (one or not aloft) then
		machine.release("aloft_too")
		let_go = true
	end
	if aloft then
		-- A and D still steer the wheels while the switch is off, after a load; the mouse always turns him.
		local left = machine.lever("face") * 1.6
		if switch then left += machine.lever("steer") elseif machine.lever("throttle") ~= 0 or machine.lever("steer") ~= 0 then say("Press U to take your hands off the wheel") end
		facing = math.clamp(facing + left * 110 * dt, -170, 170)
		-- W slides him toward the end he faces, S the other way, easing in and out.
		local want = if switch then machine.lever("throttle") * (if math.abs(facing) <= 90 then 0.6 else -0.6) else 0
		slide_speed += (want - slide_speed) * math.min(1, dt / 0.1)
		slide_speed = math.clamp(slide_speed, -(SLIDE + slide) * 6 - 0.005, (SLIDE - slide) * 6 + 0.005)      -- a soft stop at either end
		if want == 0 and math.abs(slide_speed) < 0.01 then slide_speed = 0 end
		local from = slide
		slide = math.clamp(slide + slide_speed * dt, -SLIDE, SLIDE)
		if slide == from then slide_speed = 0 end
	end
	if not aloft then tool, bag = 0, false end
	if machine.pressed("tool") then
		if aloft then
			tool = (tool + 1) % (#TOOLS + 1)
			machine.toast(TOOLS[tool] or "Empty hand")
		else
			say("The tools hang in the bucket (U)")
		end
	end
	if machine.pressed("bag") and aloft then
		bag = not bag
		machine.toast(if bag then "Fastener bag" else "Bag back on its hook")
	end
	local at_hook = if aloft then facing_hook() else nil
	looked = if at_hook == last_hook then looked + dt else 0
	if at_hook ~= last_hook then told = false end
	last_hook = at_hook
	local mine = at_hook and (if at_hook == 4 then bag else tool == at_hook)
	if at_hook and looked >= 0.3 and not told and not note and quiet <= 0 then
		since = 0
		told = true
		say((if mine then "Click: hang up the " else "Click: take the ") .. NAMES[at_hook])
		quiet = 1.1                       -- the next hook he turns to need not wait long for its own line
	end
	if machine.pressed("grab") and at_hook then
		if at_hook == 4 then bag = not bag else tool = if mine then 0 else at_hook end   -- one already in that hand goes back to its own hook
		note = (if mine then "Hung up the " else "Took the ") .. NAMES[at_hook]
	end
	since += dt
	if note and since > 1.05 then      -- the game drops a line that comes within a second of another
		machine.toast(note)
		note, since, quiet = nil, 0, math.max(quiet, 1.1)
	end
	local work = if machine.lever("use") ~= 0 then 1 else 0
	set_dial(hand_r, "hand_r", tool, work)
	set_dial(hand_l, "hand_l", if bag then 1 else 0, 0)
	carry_operator(dt)
end
