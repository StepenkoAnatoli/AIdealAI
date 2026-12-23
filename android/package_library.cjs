// Export Claude's real BM25 postings and LSA projection for mobile use.
// No network dependency. Store one section only once and group by lesson ID.
const fs=require('node:fs');
const {tokenize, STOP, passageText, BM25, LSA, lessonOf}=require('../search/search.cjs');
const lib=require('../knowledge/tool.cjs');

// A fixed-size buffer that refuses any write that does not fit. Buffer.copy would otherwise write only what
// fits and say nothing, leaving a string shorter than the length written before it.
function writer(size){
  const data=Buffer.alloc(size);
  let pos=0;
  function room(n){if(pos+n>data.length)throw Error('Index too large: '+(pos+n)+' bytes needed, '+data.length+' available')}
  const w={
    int(n){room(4);pos=data.writeInt32BE(n,pos)},
    float(n){room(4);pos=data.writeFloatBE(n,pos)},
    string(s){const b=Buffer.from(s);w.int(b.length);room(b.length);pos+=b.copy(data,pos)},
    bytes(){return data.subarray(0,pos)},
  };
  return w;
}

function main(outPath){
const rows=lib.corpus(lib.load());
const docs=rows.map(r=>tokenize(passageText(r)));
const bm=new BM25(docs),lsa=new LSA(docs,{dims:64});
const postings=new Map();
bm.tf.forEach((tf,i)=>{
  for(const [term,f] of tf){
    if(!postings.has(term))postings.set(term,[]);
    postings.get(term).push([i,bm.idf.get(term)*f*2.5/(f+1.5*(.25+.75*bm.len[i]/bm.avgdl))]);
  }
});
const {int,float,string,bytes}=writer(32*1024*1024);
int(8);int(lsa.dims);int(rows.length);
rows.forEach((r,i)=>{
  [lessonOf(r),r.subject,r.lesson,r.section,r.text,r.sources.join(', ')].forEach(string);
  lsa.docVectors[i].forEach(float);
});
string([...STOP].join(' '));int(postings.size);
for(const [term,list] of postings){
  string(term);int(list.length);
  for(const [i,weight] of list){int(i);float(weight)}
  const j=lsa.vocab.get(term);
  float(j===undefined?0:lsa.idf[j]);
  if(j!==undefined)lsa.V[j].forEach(float);
}
const related=require('./evidence/related.json');
const ids=new Set(rows.map(lessonOf));
for (const id of ids) {
  const links=related[id];
  if(!links || links.length!==2 || new Set([id,...links]).size!==3 || !links.every(k=>ids.has(k)))
    throw Error('Refresh related lessons for '+id);
  links.forEach(string);
}
const out=bytes();
fs.writeFileSync(outPath+'.part',out);
fs.renameSync(outPath+'.part',outPath);  // a cut-off write leaves the old file whole
console.log(rows.length,'sections',postings.size,'terms',out.length,'bytes');
}
module.exports={writer,main};
if(require.main===module)main(process.argv[2]);
