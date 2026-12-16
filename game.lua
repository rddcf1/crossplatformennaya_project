-- One tick is 1/120 second. Coordinates refer to object centres.
local game = {}
local function serve(s, direction)
    s.x, s.y, s.left, s.right = 320, 188, 188, 188
    s.vx = direction * 2.6
    s.vy = (s.a + s.b) % 2 == 0 and 1.2 or -1.2
    s.gate, s.drift, s.value, s.hits = 188, 0.8, 1, 0
    s.phase = "ready"
end

function game.new(duo)
    local s = {a=0, b=0, duo=duo or false}
    serve(s, -1)
    return s
end

local function clamp(n, lo, hi)
    return math.max(lo, math.min(hi, n))
end

local function rebound(s, pad, direction)
    local offset = s.y - pad
    if math.abs(offset) > 30 then return end
    s.hits = s.hits + 1
    s.vx = direction * math.min(5.8, math.abs(s.vx) + 0.22)
    s.vy = offset * 0.115
end

function game.step(s, left, right, action)
    if action == "mode" then return game.new(not s.duo) end
    if action == "reset" then return game.new(s.duo) end
    if action == "start" then
        if s.phase == "won" then return game.new(s.duo) end
        s.phase = s.phase == "play" and "pause" or "play"
        return s
    end
    if s.phase ~= "play" then return s end

    s.left = clamp(s.left + left * 3.4, 84, 292)
    if s.duo then
        s.right = clamp(s.right + right * 3.4, 84, 292)
    else
        local target = s.vx > 0 and s.y or 188
        s.right = clamp(s.right + clamp(target - s.right, -1.65, 1.65), 84, 292)
    end

    s.gate = s.gate + s.drift
    if s.gate >= 280 or s.gate <= 96 then s.drift = -s.drift end
    local old = s.x
    s.x, s.y = old + s.vx, s.y + s.vy
    if s.y < 62 then s.y, s.vy = 124 - s.y, -s.vy end
    if s.y > 314 then s.y, s.vy = 628 - s.y, -s.vy end

    if (old < 320 and s.x >= 320) or (old > 320 and s.x <= 320) then
        if math.abs(s.y - s.gate) <= 24 then s.value = 2 end
    end
    if old > 40 and s.x <= 40 then rebound(s, s.left, 1) end
    if old < 600 and s.x >= 600 then rebound(s, s.right, -1) end

    if s.x < -4 or s.x > 644 then
        local side = s.x < 0 and "b" or "a"
        s[side] = math.min(7, s[side] + s.value)
        serve(s, side == "b" and -1 or 1)
        if s[side] == 7 then s.phase = "won" end
    end
    return s
end

return game
