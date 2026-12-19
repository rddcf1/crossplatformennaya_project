// Test real page JavaScript with mocked DOM/dialogs; this is NOT a visual browser test.
import fs from 'node:fs/promises';
import assert from 'node:assert/strict';
const elements=new Map();
for(const id of ['status','formula','sum','n','formula-result','sum-result'])elements.set('#'+id,{value:'10',disabled:true,textContent:'',handlers:{},addEventListener(event,fn){this.handlers[event]=fn;}});
globalThis.document={querySelector:id=>elements.get(id)};
globalThis.fetch=async name=>({ok:true,arrayBuffer:async()=>fs.readFile(new URL('../web/'+name,import.meta.url))});
let replies=[],alerts=[];
globalThis.window={prompt:()=>{assert.ok(replies.length);return replies.shift();},alert:value=>alerts.push(value)};
await import('../web/app.mjs');
assert.equal(elements.get('#formula').disabled,false);
assert.equal(elements.get('#sum').disabled,false);
elements.get('#formula').handlers.click();assert.equal(elements.get('#formula-result').textContent,'S(10) = 55');
elements.get('#n').value='';elements.get('#formula').handlers.click();assert.match(elements.get('#formula-result').textContent,/Введите/);
replies=['bad','1','2','3','0'];elements.get('#sum').handlers.click();assert.equal(replies.length,0);assert.equal(alerts.at(-1),'Сумма: 6');
replies=[null];elements.get('#sum').handlers.click();assert.match(elements.get('#sum-result').textContent,/отменён/);
replies=['0'];elements.get('#sum').handlers.click();assert.equal(alerts.at(-1),'Сумма: 0');
console.log('PASS page JS: load, button actions, invalid input, cancellation and restart (mocked DOM).');
