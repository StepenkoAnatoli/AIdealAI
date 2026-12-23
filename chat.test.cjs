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
  const url=await start(createServer(mock+'/api/chat'));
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

test('Chat accepts JSON with a charset, and a busy port gives one line of advice',async t=>{
  // Fable's engineering review: "application/json; charset=utf-8" got 415, and a busy port a stack trace
  const mock=http.createServer((req,res)=>res.end(JSON.stringify({message:{content:'ok'}})));
  await new Promise(resolve=>mock.listen(0,'127.0.0.1',resolve));
  t.after(()=>mock.close());
  const server=createServer('http://127.0.0.1:'+mock.address().port+'/api/chat');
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

// Voice input through a local whisper.cpp server.
require('./speech/speech.test.cjs');
