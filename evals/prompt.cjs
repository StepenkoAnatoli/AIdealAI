// The exact messages the desktop chat sends: the resolved system instruction (the
// compiled profile when AIDEAL_PROFILE is set, otherwise the built-in one), the fixed
// world in world.json, any earlier turns, then the question. Promptfoo calls this as
// a prompt function.
const {system}=require('../server.cjs');
const world=require('./world.json');

function messages(vars){
  return [{role:'system',content:system+JSON.stringify(world)},
    ...(vars.history||[]),{role:'user',content:vars.question}];
}
module.exports=({vars})=>messages(vars);
module.exports.messages=messages;
