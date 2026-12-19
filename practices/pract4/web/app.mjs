const status=document.querySelector('#status');
const formulaButton=document.querySelector('#formula'),sumButton=document.querySelector('#sum');
async function load(name,imports={}) {
  const response=await fetch(name);
  if(!response.ok)throw new Error(`Не удалось загрузить ${name}: HTTP ${response.status}`);
  return (await WebAssembly.instantiate(await response.arrayBuffer(),imports)).instance;
}
try {
  const wasmInstance=await load('task10.wasm');
  console.log(wasmInstance.exports.S(10));
  const sumInstance=await load('task11.wasm',{env:{
    prompt(){
      for(;;){
        const text=window.prompt('Введите целое число (0 — вывести сумму):','0');
        if(text===null)throw new Error('Ввод отменён пользователем.');
        const value=Number(text);
        if(text.trim()!==''&&Number.isInteger(value)&&Math.abs(value)<=1000000000)return value;
        window.alert('Введите целое число от -1000000000 до 1000000000.');
      }
    },
    alert(value){window.alert(`Сумма: ${value}`);document.querySelector('#sum-result').textContent=`Сумма: ${value}`;}
  }});
  formulaButton.disabled=sumButton.disabled=false;status.textContent='Оба Wasm-модуля загружены.';
  formulaButton.addEventListener('click',()=>{
    const text=document.querySelector('#n').value,n=Number(text);
    if(text===''||!Number.isInteger(n)||n<0||n>1000000){document.querySelector('#formula-result').textContent='Введите целое n от 0 до 1000000.';return;}
    const value=wasmInstance.exports.S(n);document.querySelector('#formula-result').textContent=`S(${n}) = ${value}`;console.log(value);
  });
  sumButton.addEventListener('click',()=>{
    try {if(sumInstance.exports.run_sum()!==0)throw new Error('Превышен предел в 1000000 вводов.');}
    catch(e){document.querySelector('#sum-result').textContent=e.message;}
  });
} catch(e){status.textContent=`Ошибка: ${e.message}. Запустите сервер из инструкции README.`;}
