local keys = {}
gfx = {key = function(name) return keys[name] or false end,
       clear = function() end, rect = function() end}
dofile('lua/game.lua')
local x,y,score = state()
assert(x == 80 and y == 220 and score == 0)
keys.Right = true
for i = 1,100 do update(1/60) end
x,y,score = state()
assert(x > 479 and x < 481 and score == 1)
for i = 1,100 do update(1/60) end
assert(state() == 612)
keys.Right = nil; keys.R = true; update(0)
x,y,score = state()
assert(x == 80 and y == 220 and score == 0)
keys.R = nil; keys.Up = true
for i = 1,200 do update(1/60) end
x,y = state(); assert(y == 40)
draw()
print('Game movement, collision, bounds, restart: PASS')
