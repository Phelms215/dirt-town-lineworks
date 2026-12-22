-- The stand-in rams run at the script's own rates; a slower truck gets longer to do the same.
J.lower[4], J.upper[4], J.slew[4], J.reach[4] = LOWER_RATE, UPPER_RATE, SLEW_RATE, REACH_RATE
for _, n in { "pod_x", "pod_y", "pod_z", "pod_w" } do J[n][4] = POD_RATE end
J.pod_turn[4] = POD_TURN
local settled, past, LATE = 0, 0, 0.04
local K = 15 / LOWER_RATE
local DT, worst, lag = 1/60, 0, 0
local function run(sec, lv, press)
	levers = lv or {}
	if press == "aloft" then settled = 0 end
	for i = 1, math.ceil(sec / DT) do
		presses = if i == 1 and press then { [press] = true } else {}
		step(DT)
		settled += DT
		for n, j in J do
			-- The pod's sliders answer late, as the game's seem to: without this a bounce would not show here.
			local want, old = (j[5] or 0) * j[4], j[6] or 0
			j[6] = if LATE > 0 and string.sub(n, 1, 4) == "pod_" then old + (want - old) * (1 - math.exp(-DT / LATE)) else want
			j[1] = math.clamp(j[1] + j[6] * DT, j[2], j[3])
		end
		past = math.max(past, J.pod_y[1] - math.max(0, ALOFT.y - CAB.y), -J.pod_y[1])
		if aloft and settled > .5 then lag = math.max(lag, vector.magnitude(bucket_seat() - CAB - vector.create(J.pod_x[1], J.pod_y[1], J.pod_z[1] + J.pod_w[1]))) end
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
run(.5, nil, "aloft"); check("operator is in the bucket within 0.5 s", aloft and math.abs(J.pod_x[1] - (ALOFT.x - CAB.x)) < .02 and math.abs(J.pod_z[1] + J.pod_w[1] - (ALOFT.z - CAB.z)) < .02)
check(string.format("no bounce going up: %.1f cm past", past * 100), past < .025)
run(5 * K, { lower = 1 }) run(6.5 * K, { upper = 1 }) run(6 * K, { reach = 1 })
check("reaches up: " .. string.format("lower %.0f upper %.0f reach %.1f", J.lower[1], J.upper[1], J.reach[1]), J.lower[1] > 60 and J.upper[1] > 125 and J.reach[1] > 2.9)
run(14 * K, { slew = 1 }); check("slews over the cab when raised", J.slew[1] > 170)
check(string.format("operator stays in the bucket, worst %.3f m off", lag), lag < .06) print(string.format("      bucket floor now %.1f m up", bucket_seat().y - .55))
run(.3, nil, "aloft"); check("no switching while the booms are up", aloft and said("Stow the booms first (P)"))
run(9 * K, { lower = -1 }); check("lower boom stops above the cab", J.lower[1] > 22)
run(3, { legs = -1 }); check("outriggers stay down while booms are up", J.leg_fl[1] > .45 and said("before lifting"))
lean = .97 local u = J.upper[1] run(1, { upper = 1 }); check("tilt alarm holds the upper boom", J.upper[1] - u < 1.5) lean = 1
run(.1, nil, "stow") run(75 * K); check(string.format("stows itself: %.1f %.1f %.1f %.2f", J.lower[1], J.upper[1], J.slew[1], J.reach[1]), J.lower[1] < 1 and J.upper[1] < 1 and math.abs(J.slew[1]) < 1 and J.reach[1] < .05 and said("Booms stowed"))
run(6, { legs = -1 }); check("outriggers come up", J.leg_fl[1] < .01)
check(string.format("bucket stayed level, worst %.2f deg", worst), worst < 3)
past = 0 run(.6, nil, "aloft") check("operator is back in the cab within 0.6 s", math.abs(J.pod_x[1]) + math.abs(J.pod_y[1]) + math.abs(J.pod_z[1] + J.pod_w[1]) < .02)
check(string.format("no bounce coming back: %.1f cm past", past * 100), past < .025)
run(.1, nil, "aloft") run(3) speed = 3 run(4) check("driving off brings the operator back", not aloft and math.abs(J.pod_z[1] + J.pod_w[1]) < .02) speed = 0
J.level[1] = 25 run(3) check(string.format("bucket rights itself after a 25 deg knock: %.2f deg", math.deg(pitch())), math.abs(math.deg(pitch())) < .5)
if failed then error("some checks failed") end
