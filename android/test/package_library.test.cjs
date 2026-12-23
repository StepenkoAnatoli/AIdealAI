// Fable's engineering review: a write past the end of the index buffer could be cut short without an error.
const test=require('node:test');
const assert=require('node:assert/strict');
const {writer}=require('../package_library.cjs');

test('the index writer refuses a write that does not fit, and keeps what fits exactly',()=>{
  const w=writer(16);
  w.int(7); w.string('abc');
  assert.equal(w.bytes().length,11);
  assert.throws(()=>w.string('too long to fit'),/Index too large/);
  assert.throws(()=>writer(2).int(1),/Index too large/);
});
