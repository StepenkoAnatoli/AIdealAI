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

// Predictions use initial conditions only. Keep a reserve and check both groups.
const model=Function(html.split('<script>')[1].split('const labels=')[0]+
  ';return {features,weights,decide,options}')();
for(let seed=0;seed<60;seed++){
  const drought=(seed%21)/20, loss=(seed%19)/20;
  const {pick,predictions}=model.decide(model.weights,model.features(seed,drought,loss));
  assert.equal(predictions.length,7);
  assert([1,4,5,6].includes(pick));
  for(const key of ['valley','hill']){
    assert(predictions[pick][key]<=predictions[1][key]);
    assert(predictions.every(p=>Number.isSafeInteger(p[key]) && p[key]>=0));
  }
  for(let rule=3;rule<=7;rule++){
    const result=simulate(seed,drought,loss,rule);
    assert.equal(result.total,result.daily.reduce((s,n)=>s+n,0));
    assert(result.missed.every(n=>n>=0 && n<=6000));
    assert.deepEqual(result.daily.slice(0,20),simulate(seed,0,loss,rule).daily.slice(0,20));
  }
}
console.log('Policy and village accounting checks passed.');
