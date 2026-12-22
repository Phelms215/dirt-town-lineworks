local DT, worst = 1/60, 0
local function run(sec, lv, press)
	levers = lv or {}
	for i = 1, math.ceil(sec / DT) do
		presses = if i == 1 and press then { [press] = true } else {}
		step(DT)
		for _, j in J do j[1] = math.clamp(j[1] + (j[5] or 0) * j[4] * DT, j[2], j[3]) end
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
run(7, { lower = 1 }) run(10, { upper = 1 }) run(8, { reach = 1 })
check("reaches up: " .. string.format("lower %.0f upper %.0f reach %.1f", J.lower[1], J.upper[1], J.reach[1]), J.lower[1] > 60 and J.upper[1] > 125 and J.reach[1] > 2.3)
run(14, { slew = 1 }); check("slews over the cab when raised", J.slew[1] > 170)
run(9, { lower = -1 }); check("lower boom stops above the cab", J.lower[1] > 22)
run(3, { legs = -1 }); check("outriggers stay down while booms are up", J.leg_fl[1] > .45 and said("before lifting"))
lean = .97 local u = J.upper[1] run(1, { upper = 1 }); check("tilt alarm holds the upper boom", J.upper[1] - u < 1.5) lean = 1
run(.1, nil, "stow") run(75); check(string.format("stows itself: %.1f %.1f %.1f %.2f", J.lower[1], J.upper[1], J.slew[1], J.reach[1]), J.lower[1] < 1 and J.upper[1] < 1 and math.abs(J.slew[1]) < 1 and J.reach[1] < .05 and said("Booms stowed"))
run(6, { legs = -1 }); check("outriggers come up", J.leg_fl[1] < .01)
check(string.format("bucket stayed level, worst %.2f deg", worst), worst < 3)
J.level[1] = 25 run(3) check(string.format("bucket rights itself after a 25 deg knock: %.2f deg", math.deg(pitch())), math.abs(math.deg(pitch())) < .5)
if failed then error("some checks failed") end
