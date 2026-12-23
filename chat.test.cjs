const test=require('node:test');
const assert=require('node:assert/strict');
const http=require('node:http');
const {createServer}=require('./server.cjs');

test('Chat sends paired results, remembers follow-ups and resets on world change',async t=>{
  async function start(server){
    await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
    t.after(()=>server.close());
    return 'http://127.0.0.1:'+server.address().port;
  }
  const requests=[];
  const mock=await start(http.createServer(async(req,res)=>{
    let body='';
    for await(const chunk of req) body+=chunk;
    requests.push(JSON.parse(body));
    if(requests.length===4) res.writeHead(404);
    res.end(JSON.stringify({message:{content:'Model reply'}}));
  }));
  const url=await start(createServer(mock+'/api/chat','ollama',{model:'test-model'}));
  const html=await (await fetch(url)).text();
  const viewer=await fetch(url+'/world.html');
  assert.equal(viewer.status,200);
  assert.match(await viewer.text(),/World indicators/);
  assert.equal(requests.length,0);
  const fields={};
  for(const [,id,value] of html.matchAll(/id="(\w+)"[^>]*?(?:value="(\d+)"[^>]*)?>/g))
    fields[id]={value,clientWidth:320,setAttribute(){},append(){},checkValidity:()=>true,reportValidity:()=>true};
  Function('document','window','fetch',html.split('<script>')[1].split('</script>')[0])(
    {getElementById:id=>fields[id],createElement:()=>({})},{},(path,options)=>fetch(url+path,options));
  async function ask(value){
    fields.question.value=value;
    await fields.ask.onsubmit({preventDefault(){}});
  }
  await ask('Compare the villages');
  assert.match(requests[0].messages[0].content,/"total":1606/);
  await ask('Why?');
  assert.equal(requests[1].messages[2].content,'Model reply');
  fields.controls.onsubmit({preventDefault(){}});
  await ask('What changed?');
  assert.equal(requests[2].messages.length,2);
  assert.match(requests[2].messages[0].content,/"seed":43/);
  await ask('Hello');
  assert.match(fields.status.textContent,/ollama pull/);
  assert.equal(fields.send.disabled,false);
});

test('Without a model set, chat is off and nothing is contacted',async t=>{
  // Owner's decision, 23 December 2026: no external model by default; Aidal's own model is not ready yet.
  // GPT's review of 46b960d: test the real default (AIDAL_MODEL unset, no override), and check that the library
  // search, which can download an embedding model, does not run either.
  const {spawn}=require('node:child_process');
  const script=`
const http=require('node:http');
let contacted=0, searched=0;
const mock=http.createServer((req,res)=>{contacted++;res.end('{}');});
mock.listen(0,'127.0.0.1',()=>{
  const {createServer}=require('./server.cjs');
  const server=createServer('http://127.0.0.1:'+mock.address().port+'/api/chat','ollama',
    {searcher:{search:async()=>{searched++;return [];}}});
  server.listen(0,'127.0.0.1',async()=>{
    const reply=await fetch('http://127.0.0.1:'+server.address().port+'/chat',{method:'POST',
      headers:{'Content-Type':'application/json'},
      body:JSON.stringify({world:{seed:1},history:[{role:'user',content:'How does photosynthesis make sugar in plants?'}]})});
    process.stdout.write(JSON.stringify({status:reply.status,text:await reply.text(),contacted,searched}));
    process.exit(0);
  });
});`;
  const env={...process.env,AIDAL_LIBRARY:'on',AIDAL_EMBED:'intfloat/multilingual-e5-small'};
  delete env.AIDAL_MODEL;
  const child=spawn(process.execPath,['-e',script],{cwd:__dirname,env});
  let out='';child.stdout.on('data',d=>out+=d);
  await new Promise(r=>child.on('close',r));
  const result=JSON.parse(out);
  assert.equal(result.status,503);
  assert.match(result.text,/Chat is off.*Aidal's own model.*AIDAL_MODEL/s);
  assert.equal(result.contacted,0,'the model server was contacted');
  assert.equal(result.searched,0,'the library was searched');
  assert.doesNotMatch(require('node:fs').readFileSync(require('node:path').join(__dirname,'server.cjs'),'utf8'),/qwen/i);
});

test('Chat accepts JSON with a charset, and a busy port gives one line of advice',async t=>{
  // Fable's engineering review: "application/json; charset=utf-8" got 415, and a busy port a stack trace
  const mock=http.createServer((req,res)=>res.end(JSON.stringify({message:{content:'ok'}})));
  await new Promise(resolve=>mock.listen(0,'127.0.0.1',resolve));
  t.after(()=>mock.close());
  const server=createServer('http://127.0.0.1:'+mock.address().port+'/api/chat','ollama',{model:'test-model'});
  await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
  t.after(()=>server.close());
  const url='http://127.0.0.1:'+server.address().port;
  const body=JSON.stringify({world:{seed:1},history:[{role:'user',content:'Hello'}]});
  for(const type of ['application/json','application/json; charset=utf-8','Application/JSON;charset=UTF-8']){
    const r=await fetch(url+'/chat',{method:'POST',headers:{'content-type':type},body});
    assert.equal(r.status,200,type);
  }
  assert.equal((await fetch(url+'/chat',{method:'POST',headers:{'content-type':'text/plain'},body})).status,415);
  const busy=http.createServer();  // hold 8787, the port server.cjs uses (if something already holds it, that does too)
  await new Promise(resolve=>{busy.once('error',resolve); busy.listen(8787,'127.0.0.1',resolve);});
  t.after(()=>busy.close());
  const {execFileSync}=require('node:child_process');
  let out='';
  try {
    execFileSync(process.execPath,['server.cjs'],{cwd:__dirname,encoding:'utf8',stdio:['ignore','pipe','pipe'],timeout:10000});
  } catch(e) {out=(e.stdout||'')+(e.stderr||''); assert.equal(e.status,1);}
  assert.match(out,/already in use/);
  assert.doesNotMatch(out,/at Server\.setupListenHandle|node:net/);
});

test('A chat the browser leaves is cancelled upstream',async t=>{
  // Fable's security review of 05cd184: /chat kept generating after the browser left, up to 180 s each
  let open=0, closed=0;
  const mock=http.createServer((req,res)=>{open++; req.socket.on('close',()=>closed++);});  // never answers
  await new Promise(resolve=>mock.listen(0,'127.0.0.1',resolve));
  t.after(()=>{mock.closeAllConnections(); mock.close();});
  const server=createServer('http://127.0.0.1:'+mock.address().port+'/api/chat','ollama',{model:'test-model'});
  await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
  t.after(()=>server.close());
  const port=server.address().port;
  const body=JSON.stringify({world:{seed:1},history:[{role:'user',content:'Hello'}]});
  for(let i=0;i<3;i++){
    const req=http.request({host:'127.0.0.1',port,path:'/chat',method:'POST',
      headers:{'content-type':'application/json','content-length':Buffer.byteLength(body),host:'127.0.0.1:'+port}});
    req.on('error',()=>{});
    req.end(body);
  }
  for(let i=0;i<50 && open<3;i++) await new Promise(r=>setTimeout(r,20));
  assert.equal(open,3);
  server.closeAllConnections();  // the browsers leave
  for(let i=0;i<100 && closed<3;i++) await new Promise(r=>setTimeout(r,20));
  assert.equal(closed,3,'every upstream request was cancelled');
});

test('train.cjs reads and writes the index.html beside it, from any folder',()=>{
  // Fable's security review of 05cd184: it used the current folder, so from elsewhere it failed, or with
  // --write would rewrite some other index.html. A copy beside a stand-in page shows which file it opens.
  const fs=require('node:fs'),os=require('node:os'),path=require('node:path'),{spawnSync}=require('node:child_process');
  const dir=fs.mkdtempSync(path.join(os.tmpdir(),'train-')), elsewhere=fs.mkdtempSync(path.join(os.tmpdir(),'cwd-'));
  fs.copyFileSync(path.join(__dirname,'train.cjs'),path.join(dir,'train.cjs'));
  fs.writeFileSync(path.join(dir,'index.html'),'stand-in page');
  const r=spawnSync(process.execPath,[path.join(dir,'train.cjs')],{cwd:elsewhere,encoding:'utf8',timeout:20000});
  fs.rmSync(dir,{recursive:true,force:true}); fs.rmSync(elsewhere,{recursive:true,force:true});
  assert.doesNotMatch(r.stderr,/ENOENT/,'it looked for index.html in the current folder');
});

// Voice input through a local whisper.cpp server.
require('./speech/speech.test.cjs');

// Reading files from a folder the person shared.
require('./files/files.test.cjs');
