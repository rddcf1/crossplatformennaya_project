-- Collect the yellow square. Arrows/WASD move; R restarts; Escape exits.
local x, y, score, target = 80, 220, 0, 1
local targets = {{480,220}, {300,80}, {120,360}, {500,360}, {100,80}}
function update(dt)
    if gfx.key('R') then x,y,score,target = 80,220,0,1 end
    local dx, dy = 0, 0
    if gfx.key('Left') or gfx.key('A') then dx = dx - 1 end
    if gfx.key('Right') or gfx.key('D') then dx = dx + 1 end
    if gfx.key('Up') or gfx.key('W') then dy = dy - 1 end
    if gfx.key('Down') or gfx.key('S') then dy = dy + 1 end
    if dx ~= 0 and dy ~= 0 then dx,dy = dx/math.sqrt(2),dy/math.sqrt(2) end
    x = math.max(0, math.min(612, x + dx * 240 * dt))
    y = math.max(40, math.min(452, y + dy * 240 * dt))
    local tx,ty = table.unpack(targets[target])
    if x < tx + 20 and x + 28 > tx and y < ty + 20 and y + 28 > ty then
        score = score + 1
        target = target % #targets + 1
        print('Score: '..score)
    end
end
function draw()
    gfx.clear(22, 26, 38)
    gfx.rect(0, 0, 640, 36, 40, 48, 66)
    for i = 1, math.min(score, 30) do gfx.rect(10+(i-1)*20, 10, 14, 16, 90, 220, 130) end
    local tx,ty = table.unpack(targets[target])
    gfx.rect(tx, ty, 20, 20, 255, 205, 60)
    gfx.rect(math.floor(x), math.floor(y), 28, 28, 70, 170, 255)
end
-- Read-only snapshot for the automated logic test.
function state() return x,y,score,target end
