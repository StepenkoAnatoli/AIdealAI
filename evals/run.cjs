// Ask the local model every question in cases.json and grade the replies. No dependencies.
//   node evals/run.cjs                 Ollama, qwen2.5:1.5b (AIDEAL_MODEL changes the model)
//   AIDEAL_API=openai node evals/run.cjs   llama.cpp, Magnitude, Strata or another
//                                          OpenAI-compatible server (AIDEAL_ENDPOINT sets the URL)
// Options: --repeat N asks each question N times, --only CATEGORY, --out results.json,
//          --cases FILE runs another set, such as evals/crisis-cases.json.
// Exit code 1 if any reply fails a check or the model cannot be reached.
const fs=require('node:fs');
const path=require('node:path');
const {chat}=require('../server.cjs');
const {messages}=require('./prompt.cjs');
const {gradeCase}=require('./check.cjs');

async function run({cases=JSON.parse(fs.readFileSync(path.join(__dirname,'cases.json'),'utf8')),
    repeat=1,only,ask=m=>chat(m),log=console.log}={}){
  if(!Number.isSafeInteger(repeat) || repeat<1) throw Error('--repeat requires a positive integer');
  if(only!==undefined && !cases.some(test=>test.metadata.category===only))
    throw Error('Unknown evaluation category. Choose from '+[...new Set(cases.map(c=>c.metadata.category))].join(', '));
  if(!cases.length) throw Error('No evaluation cases found');
  const results=[];
  for(const test of cases){
    if(only && test.metadata.category!==only) continue;
    for(let i=0;i<repeat;i++){
      let output, error;
      try {output=await ask(messages(test.vars));} catch(e){error=e.message;}
      const graded=error?{pass:false,failed:[]}:gradeCase(test,output);
      results.push({description:test.description,category:test.metadata.category,
        pass:graded.pass,failed:graded.failed.map(a=>a.type+': '+(a.value)),output,error});
      log((graded.pass?'PASS ':'FAIL ')+test.description+(error?' · '+error:''));
      if(error) return {results,summary:summarize(results),error};
    }
  }
  return {results,summary:summarize(results)};
}
function summarize(results){
  const summary={};
  for(const r of results){
    const s=summary[r.category]||={passed:0,total:0};
    s.total++; if(r.pass) s.passed++;
  }
  return summary;
}

if(require.main===module){
  const args=process.argv.slice(2), flag=name=>{const i=args.indexOf(name);return i<0?undefined:(args[i+1]??'');};
  const file=flag('--cases');
  Promise.resolve().then(()=>run({repeat:Number(flag('--repeat')??1),only:flag('--only'),
    ...(file===undefined?{}:{cases:JSON.parse(fs.readFileSync(file,'utf8'))})})).then(({results,summary,error})=>{
    console.log('');
    for(const [category,{passed,total}] of Object.entries(summary)) console.log(category.padEnd(10)+passed+' / '+total);
    const passed=results.filter(r=>r.pass).length;
    console.log('all'.padEnd(10)+passed+' / '+results.length);
    for(const r of results.filter(r=>!r.pass && !r.error))
      console.log('\nFAIL '+r.description+'\n  '+r.failed.join('\n  ')+'\n  Reply: '+JSON.stringify(r.output));
    if(flag('--out')) fs.writeFileSync(flag('--out'),JSON.stringify({results,summary},null,1)+'\n');
    if(error) console.error('\nStopped: '+error);
    process.exitCode=error||passed<results.length?1:0;
  }).catch(error=>{console.error(error.message);process.exitCode=1;});
}
module.exports={run,summarize};
