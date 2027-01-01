-- Generated file. License: GPL-3.0-only.
-- While one of this pack's flight steps leads, or one of the steps after it leads while the player still stands near its flight master, a long walk costs the travel planner more: its first
-- estimate of a walk is a straight line, which can beat the flight although the road is far longer.
-- Uses Polestar's planner rule (Travel.WalkCostHook). Costs only; never a time.
local ns = Polestar
local T = ns and ns.Nav and ns.Nav.travel
if not (T and type(T.WalkCostHook) == "function" and type(ns.On) == "function") then return end
local FROM = {
["darnassus-exalte/donjons-01:12"]={45},
["darnassus-exalte/donjons-01:6"]={2},
["darnassus-exalte/donjons-01:7"]={6},
["darnassus-exalte/donjons-02:79"]={39},
["darnassus-exalte/donjons-02:31"]={79},
["darnassus-exalte/donjons-02:26"]={28},
["darnassus-exalte/donjons-02:64"]={52},
["darnassus-exalte/donjons-02:28"]={64},
["darnassus-exalte/donjons-03:2"]={74},
["darnassus-exalte/donjons-03:6"]={8},
["darnassus-exalte/donjons-04:74"]={6},
["darnassus-exalte/donjons-04:6"]={8},
["darnassus-exalte/donjons-05:32"]={37},
["darnassus-exalte/donjons-05:39"]={32},
["darnassus-exalte/donjons-06:6"]={8},
["darnassus-exalte/donjons-06:7"]={6},
["darnassus-exalte/jcj-01:6"]={2},
["darnassus-exalte/jcj-01:14"]={6},
["darnassus-exalte/jcj-03:2"]={45},
["darnassus-exalte/jcj-03:14"]={2},
["darnassus-exalte/quetes-04:64"]={52},
["darnassus-exalte/quetes-05:33"]={28},
["darnassus-exalte/quetes-05:79"]={41},
["darnassus-exalte/quetes-05:39"]={79},
["darnassus-exalte/quetes-05:80"]={39},
["darnassus-exalte/quetes-05:41"]={37},
["darnassus-exalte/quetes-06:64"]={65},
["darnassus-exalte/quetes-06:41"]={64},
["darnassus-exalte/quetes-06:80"]={39},
["darnassus-exalte/quetes-07:6"]={7},
["darnassus-exalte/quetes-08:6"]={7},
["darnassus-exalte/quetes-08:74"]={6},
["darnassus-exalte/quetes-09:6"]={8},
["darnassus-exalte/quetes-09:71"]={6},
["darnassus-exalte/quetes-10:71"]={2},
["darnassus-exalte/quetes-10:19"]={4},
["darnassus-exalte/quetes-10:5"]={19},
["darnassus-exalte/quetes-11:7"]={12},
["darnassus-exalte/quetes-12:6"]={7},
["darnassus-exalte/quetes-12:14"]={7},
["darnassus-exalte/quetes-13:43"]={66},
["darnassus-exalte/quetes-13:7"]={14},
["darnassus-exalte/quetes-13:6"]={7},
["darnassus-exalte/quetes-13:2"]={8},
["darnassus-exalte/quetes-14:4"]={45},
["darnassus-exalte/quetes-15:6"]={2},
["darnassus-exalte/quetes-15:7"]={6},
["darnassus-exalte/quetes-15:14"]={7},
["darnassus-exalte/quetes-15:19"]={16},
["darnassus-exalte/quetes-16:65"]={26},
["darnassus-exalte/quetes-16:52"]={28},
["darnassus-exalte/quetes-16:64"]={52},
["darnassus-exalte/quetes-17:6"]={67},
["darnassus-exalte/quetes-17:74"]={6},
["darnassus-exalte/quetes-18:79"]={41},
["darnassus-exalte/quetes-18:32"]={79},
["darnassus-exalte/quetes-19:6"]={14},
}
local NEAR, SHORT, EXTRA, LANDED = 100, 60, 1200, 900 -- yards round the flight master; seconds of walk left alone; seconds added; yards round the landing left alone
local BACK, START = 8, 400 -- steps looked back for a flight; yards round its flight master the player stands in
local live, dest, hooked, later -- later: a step after the flight leads, not the flight itself
local function within(id, p, r)
	local n = ns.Nav.GetTaxiNode(id)
	return n and n.c == p.c and (n.wx - p.wx) ^ 2 + (n.wy - p.wy) ^ 2 <= r * r
end
local function nearStart(from)
	local C = ns.Compat
	local c, x, y
	if C and C.GetPlayerWorldPosition then c, x, y = C.GetPlayerWorldPosition() end
	if not (c and x and y) then return false end
	for _, id in ipairs(from) do
		if within(id, { c = c, wx = x, wy = y }, START) then return true end
	end
	return false
end
local function rule(walk, cost)
	if not live or (walk.seconds or 0) <= SHORT or within(dest, walk.from, LANDED) then return cost end
	if later and not nearStart(live) then return cost end
	for _, id in ipairs(live) do
		if within(id, walk.to, NEAR) then return cost end
	end
	return cost + EXTRA
end
local function flight(g, s) -- step s's flight, when it is one of ours
	local step = g.steps[s]
	for _, goal in ipairs(step and step.goals or {}) do
		if goal.t == "fly" and goal.node then return FROM[tostring(g.id) .. ":" .. goal.node], goal.node end
	end
end
local function update(wp)
	local g = ns.Engine and ns.Engine.GetGuide and ns.Engine.GetGuide()
	local want, to
	if type(wp) == "table" and type(wp.stepIndex) == "number" and g and g.steps then
		want, to = flight(g, wp.stepIndex)
		later = not want
		local s = wp.stepIndex - 1
		while not want and s >= 1 and s >= wp.stepIndex - BACK do
			local from, d = flight(g, s)
			if from then
				if nearStart(from) then want, to = from, d end
				break
			end
			s = s - 1
		end
	end
	if want == live and to == dest then return end
	dest = to
	live = want
	if live and not hooked then
		hooked = true
		T.WalkCostHook(rule)
	end
	if type(T.Replan) == "function" then T.Replan() end
end
ns.On("WAYPOINT_CHANGED", function(wp) pcall(update, wp) end)
