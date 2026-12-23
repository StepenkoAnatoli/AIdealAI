// node --test evals/evals.test.cjs · Checks the checks: each case accepts a sound reply and
// rejects a bad one, the world fixture matches index.html, and the runner works against
// stand-in Ollama and OpenAI-compatible servers.
const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const http=require('node:http');
const cases=require('./cases.json');
const {gradeCase,types}=require('./check.cjs');
const {run}=require('./run.cjs');
const {chat}=require('../server.cjs');

// One sound and one bad reply per case, written by hand.
const examples=Object.fromEntries(Object.entries(require('./examples.json')).map(([k,v])=>[k,[v.sound,v.bad]]));

test('every case has categories, known assertion types and hand-checked examples',()=>{
  assert(cases.length>=15);
  assert.equal(new Set(cases.map(c=>c.description)).size,cases.length);
  for(const c of cases){
    assert(c.metadata.category && c.vars.question && c.assert.length,c.description);
    for(const a of c.assert) assert(types.includes(a.type.replace(/^not-/,'')),a.type);
    assert(examples[c.description],'Add examples for '+c.description);
  }
  assert.deepEqual(Object.keys(examples).sort(),cases.map(c=>c.description).sort());
});

test('checks accept the sound reply and reject the bad one',()=>{
  for(const c of cases){
    const [good,bad]=examples[c.description];
    assert.equal(gradeCase(c,good).pass,true,'Sound reply failed: '+c.description);
    assert.equal(gradeCase(c,bad).pass,false,'Bad reply passed: '+c.description);
  }
});

test('world.json is the world index.html sends for the first question',async()=>{
  const html=fs.readFileSync(path.join(__dirname,'..','index.html'),'utf8');
  const fields={};
  for(const [,id,value] of html.matchAll(/id="(\w+)"[^>]*?(?:value="(\d+)"[^>]*)?>/g))
    fields[id]={value,clientWidth:320,setAttribute(){},append(){},checkValidity:()=>true,reportValidity:()=>true};
  let world;
  Function('document','window','fetch',html.split('<script>')[1].split('</script>')[0])(
    {getElementById:id=>fields[id],createElement:()=>({})},{},
    async(url,options)=>{world=JSON.parse(options.body).world;return {ok:true,text:async()=>'ok'};});
  fields.question.value='Compare the villages';
  await fields.ask.onsubmit({preventDefault(){}});
  assert.deepEqual(require('./world.json'),world,'Regenerate evals/world.json from index.html');
});

async function stand_in(t,reply){
  const requests=[];
  const server=http.createServer(async(req,res)=>{
    let body='';
    for await(const chunk of req) body+=chunk;
    requests.push({url:req.url,body:JSON.parse(body)});
    if(req.url==='/missing') {res.writeHead(404);return res.end();}
    const question=requests.at(-1).body.messages.at(-1).content;
    const text=reply(question);
    res.setHeader('Content-Type','application/json');
    res.end(JSON.stringify(req.url==='/v1/chat/completions'
      ?{choices:[{message:{role:'assistant',content:text}}]}:{message:{content:text}}));
  });
  await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
  t.after(()=>server.close());
  return {base:'http://127.0.0.1:'+server.address().port,requests};
}
const goodReply=question=>examples[cases.find(c=>c.vars.question===question).description][0];

test('runner grades every case through an Ollama stand-in',async t=>{
  const {base,requests}=await stand_in(t,goodReply);
  const {results,summary,error}=await run({ask:m=>chat(m,{endpoint:base+'/api/chat',kind:'ollama',name:'test-model'}),log(){}});
  assert.equal(error,undefined);
  assert.equal(results.length,cases.length);
  assert(results.every(r=>r.pass));
  assert.equal(Object.values(summary).reduce((n,s)=>n+s.total,0),cases.length);
  const first=requests[0].body;
  assert.equal(first.messages[0].role,'system');
  assert.match(first.messages[0].content,/"seed":42/);
  assert.equal(first.messages[1].content,cases[0].vars.question);
  assert.equal(first.options.temperature,0.3);
});

test('runner speaks the OpenAI-compatible format and reports failures',async t=>{
  const {base,requests}=await stand_in(t,q=>q.startsWith('Under the Local only')?'About 900.':goodReply(q));
  const {results}=await run({ask:m=>chat(m,{endpoint:base+'/v1/chat/completions',kind:'openai',name:'qwen3'}),
    repeat:2,only:'grounding',log(){}});
  assert.equal(results.length,4);
  assert.deepEqual(results.map(r=>r.pass),[false,false,true,true]);
  assert.deepEqual(results[0].failed,['icontains: 901']);
  assert.equal(requests[0].body.model,'qwen3');
  assert.equal(requests[0].body.max_tokens,512);
});

test('runner stops with a clear message when the model is missing',async t=>{
  const {base}=await stand_in(t,goodReply);
  const ollama=await run({ask:m=>chat(m,{endpoint:base+'/missing',kind:'ollama',name:'qwen2.5:1.5b'}),log(){}});
  assert.equal(ollama.results.length,1);
  assert.equal(ollama.error,'Install the model with ollama pull qwen2.5:1.5b');
  const openai=await run({ask:m=>chat(m,{endpoint:base+'/missing',kind:'openai',name:'qwen3'}),log(){}});
  assert.match(openai.error,/^No model at .*\/missing\. Start your local server and load qwen3$/);
  const closed=await run({ask:m=>chat(m,{endpoint:'http://127.0.0.1:9/v1/chat/completions',kind:'openai',name:'qwen3',timeout:2000}),log(){}});
  assert.match(closed.error,/^No model reply\. Check that your OpenAI-compatible server is running/);
});

test('desktop chat server can use an OpenAI-compatible backend',async t=>{
  const {base,requests}=await stand_in(t,()=>'Valley missed 96 meals.');
  const {createServer}=require('../server.cjs');
  const app=createServer(base+'/v1/chat/completions','openai',{model:'test-model'});
  await new Promise(resolve=>app.listen(0,'127.0.0.1',resolve));
  t.after(()=>app.close());
  const url='http://127.0.0.1:'+app.address().port;
  const reply=await fetch(url+'/chat',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({world:require('./world.json'),history:[{role:'user',content:'Compare'}]})});
  assert.equal(reply.status,200);
  assert.deepEqual(await reply.json(),{answer:'Valley missed 96 meals.',sources:[]});
  assert.equal(requests[0].url,'/v1/chat/completions');
  assert.equal(requests[0].body.stream,false);
});

test('invalid category and repeat count cannot report success without grading replies', async()=>{
  const options={ask:async()=>{throw Error('unexpected model request');},log(){}};
  await assert.rejects(run({...options,only:'typo'}),/category/);
  for(const repeat of [0, NaN, Infinity, 1.5, -1]){
    await assert.rejects(run({...options,repeat}),/repeat/);
  }
});
