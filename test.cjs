// Run with node test.cjs from the repository root. No dependencies.
const assert = require('node:assert/strict');
const html = require('node:fs').readFileSync('index.html','utf8');
const fields = {};
for (const [,id,value] of html.matchAll(/id="(\w+)"[^>]*?(?:value="(\d+)"[^>]*)?>/g)) {
  fields[id] = {value,clientWidth:300,setAttribute(){},checkValidity:()=>true};
}
const simulate = Function('document','window',html.split('<script>')[1].split('</script>')[0]+';return simulate;')(
  {getElementById:id=>fields[id]}, {});
console.log(fields.results.innerHTML, fields.note.textContent);
assert.equal(fields.loss.value,'70%');
fields.controls.onsubmit({preventDefault(){}});
assert.equal(fields.seed.value,43);
fields.drought.value=0;
fields.controls.oninput();
assert.equal(fields.loss.value,'0%');
assert(!fields.chart.innerHTML.includes('NaN'));
const totals=[0,0,0];
for(let seed=1;seed<=100;seed++){
  for(let rule=0;rule<3;rule++){
    const r=simulate(seed,.7,.1,rule);
    assert.equal(r.daily.length,60);
    assert(r.daily.every(n=>Number.isInteger(n)&&n>=0&&n<=200));
    assert.equal(r.daily.reduce((a,b)=>a+b),r.total);
    assert.deepEqual(r,simulate(seed,.7,rule === 2 ? .1 : 1,rule));
    totals[rule]+=r.total;
  }
  assert.deepEqual(simulate(seed,0,0,0).daily.slice(0,20),simulate(seed,1,0,0).daily.slice(0,20));
}
console.log('Mean missed meals, seeds 1 through 100:', totals.map(n=>n/100));
