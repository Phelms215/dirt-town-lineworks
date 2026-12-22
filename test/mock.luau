-- A kinematic stand-in for the game: rams move their joints at rate * ask, within the joints' stops.
local J = { leg_fl={0,0,.90,.26}, leg_fr={0,0,.90,.26}, leg_rl={0,0,.90,.26}, leg_rr={0,0,.90,.26},
	slew={0,-175,175,22}, lower={0,0,85,15}, upper={0,0,170,22}, reach={0,0,3,.65}, level={0,-110,178,70},
	hand_r={0,-5,150,180}, hand_l={0,-5,150,180}, pod_x={0,-15,15,7}, pod_y={0,-3,16,7}, pod_z={0,-18,14,7}, pod_w={0,-18,14,7}, pod_turn={0,-175,175,120} }
occupied = true
switch, switch2, tremble = false, false, 0
local levers, presses, toasts, speed, lean = {}, {}, {}, 0, 1
local function pitch() return math.rad(J.upper[1] - J.lower[1] - J.level[1]) end
local bodies = {
	chassis = { forward=function() return vector.create(0,0,1) end, right=function() return vector.create(-1,0,0) end, up=function() return vector.create(0,lean,0) end },
	basket = { forward=function() return vector.create(0,math.sin(pitch()),math.cos(pitch())) end, up=function() return vector.create(0,math.cos(pitch()),-math.sin(pitch())) end } }
machine = { occupied=function() return occupied end, body=function(n) return assert(bodies[n], n) end, joint=function(n) return assert(J[n], n)[1] + (if n == "slew" or n == "lower" then tremble else 0) end, joint_speed=function(n) return assert(J[n], n)[6] or 0 end, lever=function(n) if n == "aloft" then return switch and 1 or 0 end if n == "aloft_too" then return switch2 and 1 or 0 end return levers[n] or 0 end, release=function(n) if n == "aloft" then switch = false else assert(n == "aloft_too") switch2 = false end end,
	pressed=function(n) return presses[n] == true end, toast=function(t) table.insert(toasts, t) end, forward_speed=function() return speed end,
	ram=function(n) local j = assert(J[(string.gsub(n, "_ram$", ""))], n); return { ask=function(_, v) assert(v == v and math.abs(v) <= 1.0001, n .. " ask " .. tostring(v)); j[5] = v end } end }
