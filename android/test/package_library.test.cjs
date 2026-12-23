// Fable's engineering review: a write past the end of the index buffer could be cut short without an error.
const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const os=require('node:os');
const path=require('node:path');
const {writer,main}=require('../package_library.cjs');

test('the index writer refuses a write that does not fit, and keeps what fits exactly',()=>{
  const w=writer(16);
  w.int(7); w.string('abc');
  assert.equal(w.bytes().length,11);
  assert.throws(()=>w.string('too long to fit'),/Index too large/);
  assert.throws(()=>writer(2).int(1),/Index too large/);
});

test('a library write cut off half way leaves the old file whole',()=>{
  // GPT's review: the final write went straight to the output name, so an interruption left a short file
  const out=path.join(fs.mkdtempSync(path.join(os.tmpdir(),'library-')),'library.bin');
  fs.writeFileSync(out,'old');
  const real=fs.writeFileSync;
  fs.writeFileSync=(file,data,...rest)=>{
    if(String(file).startsWith(out)){real(file,Buffer.from(data).subarray(0,10));throw new Error('cut off');}
    return real(file,data,...rest);
  };
  try{assert.throws(()=>main(out),/cut off/);}finally{fs.writeFileSync=real;}
  assert.equal(fs.readFileSync(out,'utf8'),'old');
  main(out);
  assert.ok(fs.statSync(out).size>1000);
  assert.ok(!fs.existsSync(out+'.part'));
});
