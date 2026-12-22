-- The stand-in rams run at the script's own rates; a slower truck gets longer to do the same.
J.lower[4], J.upper[4], J.slew[4], J.reach[4] = LOWER_RATE, UPPER_RATE, SLEW_RATE, REACH_RATE
for _, n in { "pod_x", "pod_y", "pod_z", "pod_w" } do J[n][4] = POD_RATE end
J.pod_turn[4] = POD_TURN
local settled, past, LATE = 0, 0, 0.04
local K = 15 / LOWER_RATE
local DT, worst, lag = 1/60, 0, 0
local PAIR = true                       -- whether the game flips both switches on the one key, or only the first
local function flip() switch = not switch if PAIR then switch2 = not switch2 end end
local function run(sec, lv, press)
	levers = lv or {}
	if press == "aloft" then settled = 0 flip() press = nil end
	for i = 1, math.ceil(sec / DT) do
		presses = if i == 1 and press then { [press] = true } else {}
		step(DT)
		settled += DT
		for n, j in J do
			-- The pod's sliders answer late, as the game's seem to: without this a bounce would not show here.
			local want, old = (j[5] or 0) * j[4], j[6] or 0
			j[6] = if LATE > 0 and string.sub(n, 1, 4) == "pod_" then old + (want - old) * (1 - math.exp(-DT / LATE)) else want
			local from = j[1]
			j[1] = math.clamp(from + j[6] * DT, j[2], j[3])
			j[6] = (j[1] - from) / DT      -- one against its stop has no speed, whatever is asked of it
		end
		past = math.max(past, J.pod_y[1] - math.max(0, ALOFT.y - CAB.y), -J.pod_y[1])
		if aloft and settled > 1 then lag = math.max(lag, vector.magnitude(bucket_seat() - CAB - vector.create(J.pod_x[1], J.pod_y[1], J.pod_z[1] + J.pod_w[1]))) end
		worst = math.max(worst, math.abs(math.deg(pitch())))
		assert(not (math.abs(J.slew[1]) > 103 and J.lower[1] < 22), "elbow in the cab")
	end
end
local function said(s) for _, t in toasts do if string.find(t, s, 1, true) then return true end end return false end
local function check(name, ok) print((if ok then "ok    " else "FAIL  ") .. name) if not ok then failed = true end end
run(1); check("nothing moves untouched", J.lower[1] == 0 and J.slew[1] == 0)
run(2, { lower = 1 }); check("booms refuse without outriggers", J.lower[1] == 0 and said("outriggers first"))
run(4, { legs = 1 }); check("outriggers go down", J.leg_fl[1] > .45)
speed = 2 run(1, { lower = 1 }); check("booms refuse while rolling", J.lower[1] < 1) speed = 0
run(.9, nil, "aloft"); check("operator is in the bucket within 0.9 s", aloft and math.abs(J.pod_x[1] - (ALOFT.x - CAB.x)) < .02 and math.abs(J.pod_z[1] + J.pod_w[1] - (ALOFT.z - CAB.z)) < .02)
check(string.format("no bounce going up: %.1f cm past", past * 100), past < .025)
check("the boom remote is in his hand", math.abs(J.hand_r[1] - 40) < 1)
do   -- the engine's tremble, as measured in the game: a few hundredths of a degree, 8 times a second
	local flips, was, dir = 0, vector.magnitude(vector.create(J.pod_x[1], J.pod_y[1], J.pod_z[1] + J.pod_w[1])), 0
	for i = 1, 240 do
		tremble = 0.02 * math.sin(i * DT * 2 * math.pi * 8) run(DT)
		local v = vector.magnitude(vector.create(J.pod_x[1], J.pod_y[1], J.pod_z[1] + J.pod_w[1]))
		local d = if math.abs(v - was) < 1e-6 then 0 else math.sign(v - was)
		if d ~= 0 and d ~= dir then flips += 1 dir = d end
		was = v
	end
	tremble = 0 check(string.format("his view does not buzz while he stands: %d turns in 4 s", flips), flips < 4)
end
run(1, nil, "tool") check("T takes the drill", math.abs(J.hand_r[1] - 80) < 1)
run(1, { use = 1 }) check("the drill works while G is held", J.hand_r[1] > 92) run(1) check("and stops", J.hand_r[1] < 81)
local mid = vector.create(J.pod_x[1], J.pod_y[1], J.pod_z[1] + J.pod_w[1])
run(2, { throttle = 1, lower = 1 }) check("W slides him to the front end, and without the remote the boom stays", J.lower[1] < .5 and slide == SLIDE and math.abs(J.pod_z[1] + J.pod_w[1] - mid.z - SLIDE) < .008)
run(3, { throttle = -1 }) check("S to the back end", slide == -SLIDE and math.abs(J.pod_z[1] + J.pod_w[1] - mid.z + SLIDE) < .008)
facing = 160 run(2) run(2, { throttle = 1 }) check("turned round, W still goes the way he faces", slide == -SLIDE) run(3, { throttle = -1 }) check("and S backs him up", slide == SLIDE)
check(string.format("he keeps up while sliding, worst %.3f m off", lag), lag < .03)
slide, facing = 0, 0 run(2) lag = 0
run(1, { steer = 1 }) run(.6) check("he turns on A", facing > 90 and math.abs(J.pod_turn[1] - facing) < 1 and J.slew[1] < .5)
local f = facing run(1, { face = -.5 }) run(.6) check("and with the mouse", facing < f - 60 and math.abs(J.pod_turn[1] - facing) < 1)
do   -- however late the game's sliders answer, he must not bounce on arrival, there or back
	local kept = LATE
	for _, late in { 0, .04, .08, .12 } do
		LATE = late
		for _, way in { "cab", "bucket" } do
			local target = if way == "bucket" then ALOFT - CAB else vector.create(0, 0, 0)
			local before, far = vector.create(J.pod_x[1], J.pod_y[1], J.pod_z[1] + J.pod_w[1]), 0
			local dir = vector.normalize(target - before)
			flip() settled = 0
			for i = 1, 90 do run(DT) far = math.max(far, vector.dot(vector.create(J.pod_x[1], J.pod_y[1], J.pod_z[1] + J.pod_w[1]) - target, dir)) end
			check(string.format("no bounce to the %s with sliders %.2f s late: %.1f cm past", way, late, far * 100), far < .02 and aloft == (way == "bucket"))
			if way == "cab" then run(.2) end
		end
	end
	LATE = kept
end
local function face(i) facing = math.deg(math.atan2(SPOTS[i].x, SPOTS[i].z - slide)) run(2.6) end
do   -- facing a hook and clicking, from the middle and from both ends
	local was = facing
	for _, from in { 0, SLIDE, -SLIDE } do
		slide = from local at = string.format(" from %+.2f", from)
		face(3) check("facing the cutters, the game says what a click does" .. at, said("Click: take the wire cutters")) table.clear(toasts)
		run(1, nil, "grab") check("a click takes them" .. at, said("Took the wire cutters") and tool == 3 and math.abs(J.hand_r[1] - 120) < 1)
		run(1, nil, "grab") check("another hangs them up" .. at, tool == 0 and J.hand_r[1] < 1)
		face(4) run(1, nil, "grab") check("a click takes the bag" .. at, bag) run(1, nil, "grab") check("and hangs it up" .. at, not bag)
		face(1) run(1, nil, "grab") face(2) run(1, nil, "grab") check("taking the drill puts the remote back" .. at, tool == 2)
		facing = 0 run(2) run(.5, nil, "grab") 
	end
	slide, facing, tool = 0, was, 2 run(2) lag = 0      -- the test set him down at each end at once, which he cannot do himself
end
run(1, nil, "bag") check("Y takes the bag", math.abs(J.hand_l[1] - 40) < 1)
run(1, nil, "tool") run(1, nil, "tool") check("then the cutters, then an empty hand", J.hand_r[1] < 1) run(1, nil, "tool")
run(5 * K, { lower = 1 }) run(6.5 * K, { upper = 1 }) run(6 * K, { reach = 1 })
check("reaches up: " .. string.format("lower %.0f upper %.0f reach %.1f", J.lower[1], J.upper[1], J.reach[1]), J.lower[1] > 60 and J.upper[1] > 125 and J.reach[1] > 2.9)
run(14 * K, { slew = 1 }); check("slews over the cab when raised", J.slew[1] > 170)
check(string.format("operator stays in the bucket, worst %.3f m off", lag), lag < .03) print(string.format("      bucket floor now %.1f m up", bucket_seat().y - .55))
run(.3, nil, "aloft"); check("no switching while the booms are up", aloft and said("Stow the booms first (P)"))
for i = 1, 5 do
	run(.3, nil, "aloft") local w = facing run(.4, { throttle = 1, steer = 1 })
	check("press " .. i .. " refused, and the truck still has no wheel or pedals", aloft and (switch or switch2) and facing > w) facing = 0
end
do   -- getting out with F drops the switches; back in, one press takes the hands off the wheel again
	occupied, switch, switch2 = false, false, false run(1) occupied = true run(1) check("getting out leaves his place aloft", aloft)
	run(.3, nil, "aloft") check("back in, one U is enough", aloft and (switch or switch2))
	PAIR = false run(.3, nil, "aloft") run(.3, nil, "aloft") check("if the game flips only one switch, U still works", aloft and (switch or switch2)) PAIR = true
end
facing, slide = 40, .2 run(2)
do   -- a save loaded while he is up there: the joints stay, the script starts over
	local before, faced = bucket_seat(), J.pod_turn[1]
	fresh, aloft, was_aloft, tool, trim, facing, last_turn, held, slide = true, false, false, 0, 0, 0, nil, false, 0
	switch, switch2, one_was, two_was = false, false, false, false
	run(2) check(string.format("a loaded save leaves him in the bucket, %.3f m off", vector.magnitude(bucket_seat() - before)), aloft and vector.magnitude(bucket_seat() - before) < .06 and math.abs(slide - .2) < .02 and tool == 1 and math.abs(J.pod_turn[1] - faced) < 1)
	local w = facing run(1, { steer = -1 }) check("A and D wait for U", facing == w)
	run(.5, nil, "aloft") run(1, { steer = -1 }) check("then turn him again", aloft and facing < w)
	facing, slide = 0, 0 run(1)
end
run(9 * K, { lower = -1 }); check("lower boom stops above the cab", J.lower[1] > 22)
run(3, { legs = -1 }); check("outriggers stay down while booms are up", J.leg_fl[1] > .45 and said("before lifting"))
lean = .97 local u = J.upper[1] run(1, { upper = 1 }); check("tilt alarm holds the upper boom", J.upper[1] - u < 1.5) lean = 1
run(.1, nil, "stow") run(75 * K); check(string.format("stows itself: %.1f %.1f %.1f %.2f", J.lower[1], J.upper[1], J.slew[1], J.reach[1]), J.lower[1] < 1 and J.upper[1] < 1 and math.abs(J.slew[1]) < 1 and J.reach[1] < .05 and said("Booms stowed"))
run(6, { legs = -1 }); check("outriggers come up", J.leg_fl[1] < .01)
check(string.format("bucket stayed level, worst %.2f deg", worst), worst < 3)
local above = math.max(0, J.pod_y[1] - (ALOFT.y - CAB.y))     -- the stowed booms rest a little up, and he with them
past = 0 run(.9, nil, "aloft") past -= above check("operator is back in the cab within 1 s", math.abs(J.pod_x[1]) + math.abs(J.pod_y[1]) + math.abs(J.pod_z[1] + J.pod_w[1]) < .02)
check(string.format("no bounce coming back: %.1f cm past", past * 100), past < .025)
run(.1, nil, "aloft") run(3) speed = 3 run(4) check("driving off brings the operator back", not aloft and not switch and not switch2 and math.abs(J.pod_z[1] + J.pod_w[1]) < .02) speed = 0
J.level[1] = 25 run(4) check(string.format("bucket rights itself after a 25 deg knock: %.2f deg", math.deg(pitch())), math.abs(math.deg(pitch())) < .5)
if failed then error("some checks failed") end
