// The exact messages the desktop chat sends: AIdealAI's instruction, the fixed world in
// world.json, any earlier turns, then the question. Promptfoo calls this as a prompt function.
const {instruction}=require('../server.cjs');
const world=require('./world.json');

function messages(vars){
  return [{role:'system',content:instruction+JSON.stringify(world)},
    ...(vars.history||[]),{role:'user',content:vars.question}];
}
module.exports=({vars})=>messages(vars);
module.exports.messages=messages;
