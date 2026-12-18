// Serve the village simulation, historical viewer and local chat.
const http = require('node:http');
const fs = require('node:fs');
const path = require('node:path');
const model = process.env.AIDEAL_MODEL || 'qwen2.5:1.5b';
const instruction = `You are AIdealAI, a conversational research assistant. Answer in the user's language. Keep answers short unless asked for detail.
Value human life, compassion, equal opportunity, freedom to disagree and cooperation. Consider effects on each village separately. Explain tradeoffs and invite challenges.
Your experiment is fictional. Each village has 100 residents for 60 days. Valley starts poorer and has drought on days 21–40. Each person needs one meal a day. Standard donors keep one spare locally. Pool and Shared buffer rules allow the last spare locally. Shared buffer retains 26 meals per exporting village until day 60. Pool keep 1 or 4 reserves that number per exporter. The model compares protected pools with standard Across villages and rejects predicted increases in either village. Predictions can be wrong. Cross-village sharing follows local sharing and can lose shipments. Sharing is automatic. Counts are missed meals, not people. You cannot change settings or act outside chat.
Use current data for numbers. Distinguish measured results from guesses. Never claim real-world proof. Do not invent experiments. Current simulation JSON follows:\n`;

function createServer(endpoint='http://127.0.0.1:11434/api/chat') {
  return http.createServer(async (req,res)=>{
    function send(status,body,type='text/plain',headers={}){
      res.writeHead(status,{...headers,'Content-Type':type+'; charset=utf-8','Cache-Control':'no-store'});
      res.end(body);
    }
    const host = '127.0.0.1:'+req.socket.localPort;
    if(req.headers.host!==host || (req.headers.origin && req.headers.origin!=='http://'+host))
      return send(403,'Use http://'+host);
    if(req.method==='GET' && req.url==='/')
      return send(200,fs.readFileSync(path.join(__dirname,'index.html')),'text/html');
    if(req.method==='GET' && req.url==='/world.html')
      return send(200,fs.readFileSync(path.join(__dirname,'world.html')),'text/html');
    // Optional voice input through a local whisper.cpp server. See speech/README.md.
    if(req.method==='GET' && req.url.split('?')[0]==='/speech')
      return send(200,JSON.stringify(require('./speech/whisper.cjs').capability()),'application/json');
    if(req.method==='POST' && req.url.split('?')[0]==='/transcribe')
      return require('./speech/whisper.cjs').handle(req,send);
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
      messages=[{role:'system',content:instruction+JSON.stringify(world)},
        ...history.map(({role,content})=>({role,content}))];
    } catch {return send(400,'Invalid conversation');}
    try {
      const reply=await fetch(endpoint,{method:'POST',headers:{'Content-Type':'application/json'},
        body:JSON.stringify({model,messages,stream:false,options:{temperature:0.3,num_predict:512}}),
        signal:AbortSignal.timeout(180000)});
      if(reply.status===404) return send(503,'Install the model with ollama pull '+model);
      if(!reply.ok) throw Error();
      const answer=(await reply.json()).message.content.trim();
      if(!answer) throw Error();
      send(200,answer);
    } catch {send(503,'No model reply. Check that Ollama is running and try ollama run '+model);}
  });
}
module.exports={createServer};
if(require.main===module) createServer().listen(8787,'127.0.0.1',()=>{
  console.log('AIdealAI · '+model+' · http://127.0.0.1:8787');
});
