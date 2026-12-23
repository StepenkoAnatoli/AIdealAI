// Reproduce the original scenario draws and evaluate two additional seed ranges.
const fs=require('node:fs');
const page=require('node:path').join(__dirname,'index.html');  // the page beside this script, from any folder
const html=fs.readFileSync(page,'utf8');
const code=html.split('<script>')[1].split('const labels=')[0];
const {simulate,random,forecast,weights,features,decide,options}=Function(code+
  ';return {simulate,random,forecast,weights,features,decide,options}')();
const rng=random(419);
function sample(seed){
  const drought=Math.floor(rng()*21)/20, loss=Math.floor(rng()*19)/20;
  const trials=options.map((_,i)=>simulate(seed,drought,loss,i+1));
  const y=trials.flatMap(t=>[t.missed[0]/2000,t.missed[1]/200]);
  return {x:features(seed,drought,loss),y,trials};
}
const train=Array.from({length:1800},(_,i)=>sample(i+1000));
const test=Array.from({length:400},(_,i)=>sample(i+10000));
const fresh=Array.from({length:400},(_,i)=>sample(i+20000));
const audit=Array.from({length:500},(_,i)=>sample(i+30000));
const init=random(731);
const matrix=(n,m)=>Array.from({length:n},()=>Array.from({length:m},()=>init()*.5-.25));
const net={hidden:matrix(24,7),out:matrix(14,25)};
for(let epoch=0;epoch<180;epoch++){
  const lr=.02/(1+epoch/30);
  for(const {x,y} of train){
    const {input,hidden,output}=forecast(net,x);
    const err=output.map((v,i)=>v-y[i]);
    for(let j=0;j<24;j++){
      let grad=0;
      for(let i=0;i<14;i++) grad+=err[i]*net.out[i][j];
      grad*=1-hidden[j]**2;
      for(let k=0;k<7;k++) net.hidden[j][k]-=lr*grad*input[k];
    }
    for(let i=0;i<14;i++)
      for(let j=0;j<25;j++) net.out[i][j]-=lr*err[i]*hidden[j];
  }
}
function evaluate(data){
  const rows=[...options,'Learned'].map(rule=>({rule,valley:0,hill:0,total:0,worst:0}));
  const choices=options.map(()=>0);
  let error=0,harm=0;
  for(const {x,trials} of data){
    const {predictions,pick}=decide(net,x);
    choices[pick]++;
    if(trials[pick].missed.some((n,i)=>n>trials[1].missed[i])) harm++;
    [...trials,trials[pick]].forEach(({missed:[a,b],total},i)=>{
      const r=rows[i];
      r.valley+=a; r.hill+=b; r.total+=total; r.worst+=Math.max(a,b);
      if(i<options.length) error+=Math.abs(predictions[i].total-total);
    });
  }
  for(const r of rows) for(const k of ['valley','hill','total','worst']) r[k]/=data.length;
  const bootstrap=random(579);
  function interval(control){
    const diffs=data.map(({x,trials})=>trials[decide(net,x).pick].total-trials[control].total);
    const means=Array.from({length:2000},()=>{
      let total=0;
      for(let i=0;i<diffs.length;i++) total+=diffs[Math.floor(bootstrap()*diffs.length)];
      return total/diffs.length;
    }).sort((a,b)=>a-b);
    return [means[50],means[1949]];
  }
  console.log('Paired 95% intervals vs across and shared buffer',interval(1),interval(6));
  // Ceiling for any chooser of these rules: pick each world's best allowed rule
  // with hindsight of its actual harvests. Better forecasts cannot beat this.
  const score=({missed:[a,b]})=>a+b+Math.max(a,b);
  let ceiling=0;
  for(const {trials} of data){
    const ref=trials[1].missed;
    let best=1;
    for(const i of [5,4,6]){
      const m=trials[i].missed;
      if(m[0]<=ref[0] && m[1]<=ref[1] && score(trials[i])<=score(trials[best])) best=i;
    }
    ceiling+=trials[best].total;
  }
  console.log('Hindsight ceiling for the learned choice, mean total',ceiling/data.length);
  console.table(rows);
  console.log({choices,anyVillageWorseThanAcross:harm,meanAbsoluteError:error/(options.length*data.length)});
  if(!Number.isFinite(error)) throw Error('Training failed');
}
console.log("Original comparison, seeds 10000-10399"); evaluate(test);
console.log("Development, seeds 20000-20399"); evaluate(fresh);
console.log("Audit, seeds 30000-30499"); evaluate(audit);
if(process.argv.includes('--write')){
  fs.writeFileSync(page+'.part',html.replace(/^const weights = .*; \/\/ learned parameters$/m,
    'const weights = '+JSON.stringify(net)+'; // learned parameters'));
  fs.renameSync(page+'.part',page);  // a cut-off write leaves the old page whole
} else if(JSON.stringify(weights)!==JSON.stringify(net)){
  throw Error('Weights differ. Use node train.cjs --write to replace them.');
}
