// Serve the village simulation, historical viewer and local chat.
const http = require('node:http');
const fs = require('node:fs');
const path = require('node:path');
const {setup,session,usedHeader,instruction:filesInstruction,maxRounds,contextTokens} = require('./files/files.cjs');
const model = process.env.AIDEAL_MODEL || 'qwen2.5:1.5b';
// AIDEAL_API=openai talks to any local OpenAI-compatible server (llama.cpp's llama-server,
// Magnitude, Strata, LM Studio) instead of Ollama. AIDEAL_ENDPOINT overrides the URL.
const api = process.env.AIDEAL_API === 'openai' ? 'openai' : 'ollama';
const defaults = {ollama:'http://127.0.0.1:11434/api/chat', openai:'http://127.0.0.1:8080/v1/chat/completions'};
const instruction = `You are AIdealAI, a conversational research assistant. Answer in the user's language. Keep answers short unless asked for detail.
Value human life, compassion, equal opportunity, freedom to disagree and cooperation. Consider effects on each village separately. Explain tradeoffs and invite challenges.
Your experiment is fictional. Each village has 100 residents for 60 days. Valley starts poorer and has drought on days 21–40. Each person needs one meal a day. Standard donors keep one spare locally. Pool and Shared buffer rules allow the last spare locally. Shared buffer retains 26 meals per exporting village until day 60. Pool keep 1 or 4 reserves that number per exporter. The model compares protected pools with standard Across villages and rejects predicted increases in either village. Predictions can be wrong. Cross-village sharing follows local sharing and can lose shipments. Sharing is automatic. Counts are missed meals, not people. You cannot change settings or act outside chat.
Use current data for numbers. Distinguish measured results from guesses. Never claim real-world proof. Do not invent experiments. Current simulation JSON follows:\n`;

// Ask the local model for one reply. Returns the trimmed text or throws an Error whose
// message is safe to show the person. With files (a session from files/files.cjs) the model
// may list and read files first, for a few turns, and then has to answer.
async function chat(messages,{endpoint,kind=api,name=model,timeout=180000,files}={}) {
  endpoint=endpoint||process.env.AIDEAL_ENDPOINT||defaults[kind];
  const fail = kind==='openai'
    ? 'No model reply. Check that your OpenAI-compatible server is running at '+endpoint+' with model '+name
    : 'No model reply. Check that Ollama is running and try ollama run '+name;
  async function turn(messages,tools){
    const body = kind==='openai'
      ? {model:name,messages,stream:false,temperature:0.3,max_tokens:512}
      : {model:name,messages,stream:false,options:{temperature:0.3,num_predict:512}};
    if(tools) body.tools=tools;
    if(files && kind==='ollama') body.options.num_ctx=contextTokens;
    let reply;
    try {
      // File text must not be passed on to another address, so redirects are refused then.
      reply=await fetch(endpoint,{method:'POST',headers:{'Content-Type':'application/json'},
        body:JSON.stringify(body),signal:AbortSignal.timeout(timeout),redirect:files?'error':'follow'});
    } catch {reply=null;}
    if(reply && reply.status===404) throw Error(kind==='openai'
      ? 'No model at '+endpoint+'. Start your local server and load '+name
      : 'Install the model with ollama pull '+name);
    if(tools && reply && !reply.ok && /tool|jinja/i.test(await reply.text().catch(()=>'')))
      throw Error(name+' cannot use files here. Choose a model with tool support, such as qwen2.5:1.5b'+
        (kind==='openai'?' (llama-server also needs --jinja)':'')+', or start again without AIDEAL_FILES.');
    if(!reply || !reply.ok) throw Error(fail);
    try {
      const data=await reply.json();
      return kind==='openai' ? data.choices[0].message : data.message;
    } catch {throw Error(fail);}
  }
  for(let round=0;;round++){
    const tools=files && round<maxRounds ? files.definitions : undefined;
    const message=await turn(messages,tools);
    const calls=tools && Array.isArray(message?.tool_calls) ? message.tool_calls : [];
    if(!calls.length){
      const answer=typeof message?.content==='string' ? message.content.trim() : '';
      if(!answer) throw Error(fail);
      return answer;
    }
    messages=[...messages,{role:'assistant',content:message.content||'',tool_calls:calls},...calls.map(call=>{
      let args=call?.function?.arguments;
      if(typeof args==='string') try {args=JSON.parse(args);} catch {args=null;}
      const content=files.run(call?.function?.name,args);
      return kind==='openai' ? {role:'tool',tool_call_id:call?.id,content}
        : {role:'tool',tool_name:call?.function?.name,content};
    })];
  }
}

function createServer(endpoint,kind=api,options={}) {
  const shared=options.files!==undefined ? options.files
    : setup(process.env,{endpoint:endpoint||process.env.AIDEAL_ENDPOINT||defaults[kind],model});
  // The chat box says which folder the model may read, or why files are off. See files/README.md.
  function page(){
    const html=fs.readFileSync(path.join(__dirname,'index.html'),'utf8');
    if(!shared) return html;
    const note=(shared.problem||'Files in "'+shared.name+'" can be read').replace(/[&<>"]/g,c=>'&#'+c.charCodeAt()+';');
    return html.replace('Current results included</span>',found=>found.replace('</span>',' · '+note+'</span>'));
  }
  return http.createServer(async (req,res)=>{
    function send(status,body,type='text/plain',headers={}){
      // The browser may have gone (Clear cancels an upload). Nothing to answer then.
      if(res.destroyed || res.writableEnded) return;
      res.writeHead(status,{...headers,'Content-Type':type+'; charset=utf-8','Cache-Control':'no-store'});
      res.end(body);
    }
    const host = '127.0.0.1:'+req.socket.localPort;
    if(req.headers.host!==host || (req.headers.origin && req.headers.origin!=='http://'+host))
      return send(403,'Use http://'+host);
    if(req.method==='GET' && req.url==='/')
      return send(200,page(),'text/html');
    if(req.method==='GET' && req.url==='/world.html')
      return send(200,fs.readFileSync(path.join(__dirname,'world.html')),'text/html');
    // Optional voice input through a local whisper.cpp server. See speech/README.md.
    if(req.method==='GET' && req.url.split('?')[0]==='/speech')
      return send(200,JSON.stringify(require('./speech/whisper.cjs').capability()),'application/json');
    if(req.method==='POST' && req.url.split('?')[0]==='/transcribe')
      return require('./speech/whisper.cjs').handle(req,send,res);
    if(req.method!=='POST'||req.url!=='/chat') return send(404,'Unknown route');
    if(req.headers['content-type']!=='application/json') return send(415,'Expected JSON');
    let messages;
    try {
      let body='';
      req.setEncoding('utf8');
      for await(const chunk of req){
        body+=chunk;
        if(body.length>32000) return send(413,'Message too long');
      }
      const {world,history}=JSON.parse(body);
      if(!world || !Array.isArray(history) || !history.length || history.length>7 ||
          history.length%2===0 || history.some((m,i)=>m.role!==(i%2?'assistant':'user') ||
          typeof m.content!=='string'||!m.content.trim())) throw Error();
      messages=[{role:'system',content:instruction+JSON.stringify(world)+
        (shared?.root?'\n\n'+filesInstruction:'')},
        ...history.map(({role,content})=>({role,content}))];
    } catch {return send(400,'Invalid conversation');}
    try {
      const files=shared?.root ? session(shared) : undefined;
      const answer=await chat(messages,{endpoint,kind,files});
      send(200,answer,'text/plain',files?{'X-AIdeal-Files':usedHeader(files.used())}:{});
    } catch(error) {send(503,error.message);}
  });
}
module.exports={createServer,chat,instruction};
if(require.main===module) {
  const files=setup(process.env,{endpoint:process.env.AIDEAL_ENDPOINT||defaults[api],model});
  createServer(undefined,api,{files}).listen(8787,'127.0.0.1',()=>{
    console.log('AIdealAI · '+model+' via '+api+' · http://127.0.0.1:8787');
    if(files) console.log(files.problem||'The model can read text files in '+files.root);
  });
}
