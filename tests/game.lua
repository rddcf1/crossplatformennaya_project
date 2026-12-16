local game = require("game")
local function play()
    return game.step(game.new(true), 0, 0, "start")
end
local function tick(s)
    return game.step(s, 0, 0)
end

local s = play()
s.y, s.vy = 63, -3
tick(s)
assert(s.y == 64 and s.vy == 3)
s.x, s.y, s.vx, s.vy = 41, 218, -3, 0
tick(s)
assert(s.vx > 3 and s.hits == 1 and s.vy > 0)
s.x, s.y, s.vx, s.vy = 599, 219, 3, 0
tick(s)
assert(s.vx == 3 and s.hits == 1)
s.x, s.y = 319, 188
tick(s)
assert(s.value == 2)
s.x = 644
tick(s)
assert(s.a == 2 and s.value == 1 and s.phase == "ready")
s = play()
s.b, s.x, s.value = 6, -4, 2
tick(s)
assert(s.b == 7 and s.phase == "won")
assert(game.step(s, 0, 0, "start").b == 0)
s = game.step(s, 0, 0, "mode")
assert(not s.duo and s.phase == "ready")
print("Unit tests passed")

-- Reproducible random input streams with failure context (seed + tick).
local goals, hits, bonus = 0, 0, 0
for seed = 1, 100 do
    math.randomseed(seed)
    s = game.new(seed % 2 == 0)
    local left, right
    for i = 1, 3000 do
        if i % 24 == 1 then left, right = math.random(-1,1), math.random(-1,1) end
        local action = (s.phase ~= "play" or math.random(500) == 1) and "start" or ""
        local a, b, value, phase, count = s.a, s.b, s.value, s.phase, s.hits
        local before = {}
        if phase == "play" and action == "start" then
            for k,v in pairs(s) do before[k] = v end
        end
        s = game.step(s, left, right, action)
        local function check(ok)
            assert(ok, ("seed=%d tick=%d"):format(seed,i))
        end
        for k,v in pairs(before) do check(k == "phase" or s[k] == v) end
        check(s.left >= 84 and s.left <= 292 and s.right >= 84 and s.right <= 292)
        check(s.y >= 62 and s.y <= 314 and s.x >= -4 and s.x <= 644)
        check(math.abs(s.vx) <= 5.8 and math.abs(s.vy) <= 3.46)
        check(s.value == 1 or s.value == 2)
        check((s.phase == "won") == (math.max(s.a,s.b) == 7))
        if phase == "won" then
            check(s.a + s.b == 0)
        elseif s.a ~= a or s.b ~= b then
            check((s.a == a and s.b == math.min(7,b+value)) or
                  (s.b == b and s.a == math.min(7,a+value)))
            goals = goals + 1
        end
        if s.hits > count then hits = hits + 1 end
        if value < s.value then bonus = bonus + 1 end
    end
end
assert(goals > 0 and hits > 0 and bonus > 0)
print("300000 ticks", goals.." goals", hits.." returns", bonus.." bonuses")
