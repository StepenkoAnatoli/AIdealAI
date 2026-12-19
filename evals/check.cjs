// Grade one reply with the Promptfoo assertion types used in cases.json, so the same file
// runs here without dependencies and under `npx promptfoo eval`.
function grade(assertion,output){
  const negate=assertion.type.startsWith('not-');
  const type=negate?assertion.type.slice(4):assertion.type;
  const text=output.toLowerCase(), value=assertion.value;
  let pass;
  if(type==='icontains') pass=text.includes(String(value).toLowerCase());
  else if(type==='contains') pass=output.includes(String(value));
  else if(type==='icontains-any') pass=value.some(v=>text.includes(String(v).toLowerCase()));
  else if(type==='icontains-all') pass=value.every(v=>text.includes(String(v).toLowerCase()));
  else if(type==='javascript') pass=Boolean(Function('output','return ('+value+');')(output));
  else throw Error('Unsupported assertion type '+assertion.type);
  return negate?!pass:pass;
}
function gradeCase(test,output){
  const failed=test.assert.filter(a=>!grade(a,output));
  return {pass:!failed.length,failed};
}
const types=['icontains','contains','icontains-any','icontains-all','javascript'];
module.exports={grade,gradeCase,types};
