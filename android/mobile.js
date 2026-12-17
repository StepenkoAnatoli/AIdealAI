const id = key => document.getElementById(key);
const nav = document.querySelector('#lab nav');
const ask = document.querySelector('#access aside');
const settings = document.querySelector('#access > .row');
const setup = document.createElement('details');
setup.id = 'setup';
setup.innerHTML = '<summary></summary>';
id('access').prepend(ask, setup);
setup.append(settings);
ask.querySelector('h2').textContent = 'Ask about hunger warnings';
ask.querySelector('p').textContent = 'Use short English questions about the 2021–2024 results. Try a suggestion or ask about a particular year.';
id('reachQuestion').setAttribute('enterkeyhint','send');
id('questionForm').addEventListener('submit', () => id('reachQuestion').blur());
function describe() {
  const choice = name => id(name).selectedOptions[0].textContent;
  setup.querySelector('summary').textContent = choice('plan') + ' · ' + choice('reachBudget') + ' budget · ' + choice('reachRise');
}
settings.addEventListener('change', describe);
describe();
const titles = {ask:'Hunger research', hunger:'Early warnings', places:'Explore the world', villages:'Two villages, one drought'};
const starts = {ask:'reachTab', hunger:'warnings', places:'explore'};
const dock = document.querySelectorAll('#dock button');
let current = 'ask';
function show(name) {
  current = name;
  if (document.activeElement) document.activeElement.blur();
  id('heading').textContent = titles[name];
  id('lab').hidden = name === 'villages';
  nav.hidden = name !== 'hunger';
  id('village').hidden = name !== 'villages';
  for(const item of dock) item.setAttribute('aria-pressed',String(item.dataset.view === name));
  if (name === 'villages') window.drawVillages();
  else id(starts[name]).click();
  describe();
  window.scrollTo(0,0);
}
for (const button of dock) button.onclick = () => show(button.dataset.view);
id('openAccess').onclick = () => {
  id('plan').selectedIndex = +id('reserved').value;
  id('reachBudget').value = '.2';
  id('reachRise').value = '1';
  id('plan').dispatchEvent(new Event('change',{bubbles:true}));
  show('ask');
};
window.appBack = () => {
  if (current !== 'ask') { show('ask'); return true; }
  if (setup.open) { setup.open = false; return true; }
  if (window.scrollY > 8) { window.scrollTo(0,0); return true; }
  return false;
};
function answer(key) {
  const state = window.villageState();
  const [, local, shared] = state.missedMeals;
  const diff = (a,b) => a===b ? 'the same number of' : Math.abs(a-b)+(a>b?' fewer':' more');
  let text;
  if(key==='sharing') text='Across-village sharing led to '+diff(local.total,shared.total)+' missed meals compared with sharing only within villages.';
  if(key==='benefit') text='Compared with local sharing, Valley had '+diff(local.valley,shared.valley)+' missed meals and Hill had '+diff(local.hill,shared.hill)+' missed meals.';
  if(key==='forecast') {
    const i=state.optionOrder.indexOf(state.recommendation);
    text='For '+state.recommendation+', the model predicted '+state.predictions[i].total+' missed meals. The simulation recorded '+state.policyResults[i].total+'.';
  }
  id('villageAnswer').textContent=text;
  id('villageAnswer').hidden=false;
}
for(const key of ['sharing','benefit','forecast']) id(key).onclick=()=>answer(key);
window.addEventListener('resize',()=>{if(current==='villages')window.drawVillages()});
show('ask');
