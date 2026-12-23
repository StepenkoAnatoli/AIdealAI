// Serve the village simulation, historical viewer and local chat.
const http = require('node:http');
const fs = require('node:fs');
const path = require('node:path');
const {setup,session,usedHeader,instruction:filesInstruction,maxRounds,contextTokens} = require('./files/files.cjs');
// No model by default: Aidal's own model is not ready yet, so chat stays off until AIDAL_MODEL names one
// (owner's decision, 23 December 2026). The simulation and the world viewer work without it.
const model = process.env.AIDAL_MODEL || '';
const OFF = "Chat is off: Aidal's own model is not ready yet. To test chat with a local model, start this server with AIDAL_MODEL set to its name.";
// AIDAL_API=openai talks to any local OpenAI-compatible server (llama.cpp's llama-server,
// Magnitude, Strata, LM Studio) instead of Ollama. AIDAL_ENDPOINT overrides the URL.
const api = process.env.AIDAL_API === 'openai' ? 'openai' : 'ollama';
const defaults = {ollama:'http://127.0.0.1:11434/api/chat', openai:'http://127.0.0.1:8080/v1/chat/completions'};
const instruction = `You are Aidal, a general conversational research assistant. Answer in the user's language, on any topic, not only the experiment. Keep answers short unless asked for detail. Show your working for maths and code, admit uncertainty, and never invent sources. When library passages are provided below, cite them like [1]; when they do not cover the question, say so.
Value human life, compassion, equal opportunity, freedom to disagree and cooperation. Consider effects on each village separately. Explain tradeoffs and invite challenges.
Your experiment is fictional. Each village has 100 residents for 60 days. Valley starts poorer and has drought on days 21–40. Each person needs one meal a day. Standard donors keep one spare locally. Pool and Shared buffer rules allow the last spare locally. Shared buffer retains 26 meals per exporting village until day 60. Pool keep 1 or 4 reserves that number per exporter. The model compares protected pools with standard Across villages and rejects predicted increases in either village. Predictions can be wrong. Cross-village sharing follows local sharing and can lose shipments. Sharing is automatic. Counts are missed meals, not people. You cannot change settings or act outside chat.
Use current data for numbers. Distinguish measured results from guesses. Never claim real-world proof. Do not invent experiments. Current simulation JSON follows:\n`;

// Ask the local model for one reply. Returns the trimmed text or throws an Error whose
// message is safe to show the person. With files (a session from files/files.cjs) the model
// may list and read files first, for a few turns, and then has to answer.
async function chat(messages,{endpoint,kind=api,name=model,timeout=180000,signal,files}={}) {
  if(!name) throw Error(OFF);
  endpoint=endpoint||process.env.AIDAL_ENDPOINT||defaults[kind];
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
        body:JSON.stringify(body),redirect:files?'error':'follow',
        signal:signal?AbortSignal.any([AbortSignal.timeout(timeout),signal]):AbortSignal.timeout(timeout)});
    } catch {reply=null;}
    if(reply && reply.status===404) throw Error(kind==='openai'
      ? 'No model at '+endpoint+'. Start your local server and load '+name
      : 'Install the model with ollama pull '+name);
    if(tools && reply && !reply.ok && /tool|jinja/i.test(await reply.text().catch(()=>'')))
      throw Error(name+' cannot use files here. Choose a model with tool support'+
        (kind==='openai'?' (llama-server also needs --jinja)':'')+', or start again without AIDAL_FILES.');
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

// General questions can be grounded in the offline knowledge library (general/ground.cjs)
// before the model replies; off unless AIDAL_LIBRARY=on or AIDAL_EMBED is set. Built once, lazily, and any
// failure falls back to ungrounded chat rather than breaking the conversation.
let libraryPromise=null, libraryFailureShown=false;
function librarySearcher(){
  // Opt-in: default hybrid grounding false-grounds known gaps (3/3 in the PR #17
  // benchmark), so it stays off unless AIDAL_LIBRARY=on, or a neural embedder with a
  // calibrated abstention threshold is configured via AIDAL_EMBED.
  if(process.env.AIDAL_LIBRARY!=='on' && !process.env.AIDAL_EMBED) return Promise.resolve(null);
  if(!libraryPromise) libraryPromise=(async()=>{
    const {Searcher,loadCorpus}=require('./search/search.cjs');
    // AIDAL_EMBED=<Transformers.js model> uses neural vectors (see general/BAKEOFF.md);
    // without it, model-free BM25+LSA. First neural run downloads the model and embeds
    // the library once, then caches vectors in search/build/.
    if(process.env.AIDAL_EMBED){
      const {embeddingModel}=require('./search/neural.cjs');
      const embedder=await embeddingModel({model:process.env.AIDAL_EMBED,models:process.env.AIDAL_EMBED_MODELS});
      return Searcher.create(loadCorpus(),{embedder});
    }
    return Searcher.create(loadCorpus());
  })().catch(error=>{
    // Say why once, and try again on a later question instead of keeping the failure for the server's life.
    if(!libraryFailureShown) console.error('Library grounding is off for now: '+error.message);
    libraryFailureShown=true;
    // Keep this empty result for a while (AIDAL_LIBRARY_RETRY_MS, default a minute), then try again, so a
    // missing Transformers.js does not mean a new load attempt on every question.
    const timer=setTimeout(()=>{libraryPromise=null;},Number(process.env.AIDAL_LIBRARY_RETRY_MS ?? 60000));
    timer.unref?.();
    return null;
  });
  return libraryPromise;
}
// Neural grounding: vector mode (hybrid BM25 hurts Hebrew) with an abstention threshold.
// Default chosen in general/BAKEOFF.md for multilingual-e5-small; override per model.
function groundOptions(){
  if(!process.env.AIDAL_EMBED) return {};
  const t=Number(process.env.AIDAL_GROUND_THRESHOLD);
  // Abstention thresholds are model-specific (cosine scales differ); measured in
  // general/BAKEOFF.md. BGE-M3 separates gaps far better than e5-small.
  const fallback=/bge-m3/i.test(process.env.AIDAL_EMBED)?0.52:0.82;
  return {mode:'vector',minScore:Number.isFinite(t)&&process.env.AIDAL_GROUND_THRESHOLD? t:fallback};
}

function createServer(endpoint,kind=api,options={}) {
  const shared=options.files!==undefined ? options.files
    : setup(process.env,{endpoint:endpoint||process.env.AIDAL_ENDPOINT||defaults[kind],model:options.model ?? model});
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
    // "application/json", with or without parameters such as "; charset=utf-8"
    if((req.headers['content-type']||'').split(';')[0].trim().toLowerCase()!=='application/json')
      return send(415,'Expected JSON');
    // No model, no chat: answer before reading the conversation, so the library search (which can download an
    // embedding model) does not run either.
    if(!(options.model ?? model)) return send(503,OFF);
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
      let system=instruction+JSON.stringify(world)+(shared?.root?'\n\n'+filesInstruction:'');
      var sources=[];
      try{
        const {ground,shouldGround}=require('./general/ground.cjs');
        const question=history.at(-1).content;
        const searcher=!shouldGround(question)?null
          :options.searcher!==undefined?options.searcher:await librarySearcher();
        const grounded=await ground(searcher,question,options.ground||groundOptions());
        if(grounded){system+='\n\n'+grounded.prompt; sources=grounded.sources;}
      }catch{/* library is an aid, never a single point of failure */}
      messages=[{role:'system',content:system},
        ...history.map(({role,content})=>({role,content}))];
    } catch {return send(400,'Invalid conversation');}
    // A browser that leaves cancels its model request, so abandoned chats stop using the machine.
    // (chat is wrapped here, not given the signal at the call, so the reply line stays as it is elsewhere.)
    const gone=new AbortController();
    res.on('close',()=>{ if(!res.writableEnded) gone.abort(); });
    const chat=(list,options)=>askModel(list,{...options,signal:gone.signal});
    try {
      const files=shared?.root ? session(shared) : undefined;
      const answer=await chat(messages,{endpoint,kind,name:options.model ?? model,files});
      send(200,JSON.stringify({answer,sources}),'application/json',files?{'X-Aidal-Files':usedHeader(files.used())}:{});
    } catch(error) {send(503,error.message);}
  });
}
const askModel=chat;  // the request handler's chat() adds its cancel signal
module.exports={createServer,chat,instruction};
const mainFiles=require.main===module ? setup(process.env,{endpoint:process.env.AIDAL_ENDPOINT||defaults[api],model}) : null;
if(require.main===module) createServer(undefined,api,{files:mainFiles}).on('error',error=>{
  if(error.code!=='EADDRINUSE') throw error;
  console.error('Port 8787 is already in use: stop the other Aidal server (or the program using that port), then start again.');
  process.exit(1);
}).listen(8787,'127.0.0.1',()=>{
  console.log('Aidal · '+(model?model+' via '+api:'chat off (no model set)')+' · http://127.0.0.1:8787');
  if(mainFiles) console.log(mainFiles.problem||'The model can read text files in '+mainFiles.root);
});
