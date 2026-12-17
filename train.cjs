// Train a small feed-forward network from paired simulations, no packages.
const fs=require('node:fs');
const html=fs.readFileSync('index.html','utf8');
const code=html.split('<script>')[1].split('const labels=')[0];
const {simulate,random,forecast,weights}=Function(code+';return {simulate,random,forecast,weights}')();
const rng=random(419);
function sample(seed){
  const x=[Math.floor(rng()*21)/20,Math.floor(rng()*19)/20];
  return {x,y:[1,2,3].map(rule=>simulate(seed,...x,rule).total/2000)};
}
const train=Array.from({length:1800},(_,i)=>sample(i+1000));
const test=Array.from({length:400},(_,i)=>sample(i+10000));
const matrix=(n,m)=>Array.from({length:n},()=>Array.from({length:m},()=>rng()-.5));
const net={hidden:matrix(16,3),out:matrix(3,17)};
for(let epoch=0;epoch<160;epoch++){
  const lr=.025/(1+epoch/35);
  for(const {x,y} of train){
    const {input,hidden,output}=forecast(net,...x);
    const err=output.map((v,i)=>v-y[i]);
    for(let j=0;j<16;j++){
      const grad=err.reduce((a,e,i)=>a+e*net.out[i][j],0)*(1-hidden[j]**2);
      for(let k=0;k<3;k++) net.hidden[j][k]-=lr*grad*input[k];
    }
    for(let i=0;i<3;i++)
      for(let j=0;j<17;j++) net.out[i][j]-=lr*err[i]*hidden[j];
  }
}
const totals=[0,0,0,0], choices=[0,0,0];
let error=0;
for(const {x,y} of test){
  const p=forecast(net,...x).output.map(v=>Math.max(0,Math.round(v*2000)));
  const pick=p.indexOf(Math.min(...p));
  choices[pick]++;
  [...y,y[pick]].forEach((v,i)=>totals[i]+=Math.round(v*2000));
  p.forEach((v,i)=>error+=Math.abs(v-Math.round(y[i]*2000)));
}
console.log({choices,meanMisses:totals.map(t=>t/test.length),meanAbsoluteError:error/(3*test.length)});
if(!Number.isFinite(error)) throw Error('Training failed');
if(process.argv.includes('--write')){
  fs.writeFileSync('index.html',html.replace(/^const weights = .*; \/\/ learned parameters$/m,
    'const weights = '+JSON.stringify(net)+'; // learned parameters'));
} else if(JSON.stringify(weights)!==JSON.stringify(net)){
  throw Error('Weights differ. Use node train.cjs --write to replace them.');
}
