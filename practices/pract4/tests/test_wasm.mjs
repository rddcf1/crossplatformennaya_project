import fs from 'node:fs/promises';
import assert from 'node:assert/strict';
const read=name=>fs.readFile(new URL('../web/'+name,import.meta.url));
const {instance:wasmInstance}=await WebAssembly.instantiate(await read('task10.wasm'));
for(const [n,want] of [[0,0],[1,1],[10,55],[100,5050],[1000000,500000500000]])assert.equal(wasmInstance.exports.S(n),want);
console.log('PASS task 10: five formula cases, S(10) = 55');
const module=await WebAssembly.compile(await read('task11.wasm'));
assert.deepEqual(WebAssembly.Module.imports(module).map(x=>`${x.module}.${x.name}`).sort(),['env.alert','env.prompt']);
for(const [numbers,want] of [[[1,2,3,4,5,6,7,8,9,0],45],[[0],0],[[-8,3,0],-5]]) {
 let position=0;const outputs=[];
 const instance=await WebAssembly.instantiate(module,{env:{prompt(){assert.ok(position<numbers.length);return numbers[position++];},alert(value){outputs.push(value);}}});
 assert.equal(instance.exports.run_sum(),0);assert.equal(position,numbers.length);assert.deepEqual(outputs,[want]);
}
console.log('PASS task 11: three sum dialogues; imports are env.prompt and env.alert');
