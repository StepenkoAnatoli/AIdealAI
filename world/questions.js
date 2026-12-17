// Topic prediction is learned. All numbers come from the selected backtest.
function questionTopic(model, question) {
  const tokens = new Set(question.toLowerCase().match(/[a-z]+/g) || []);
  const logits = model.bias.slice();
  model.words.forEach((word, j) => {
    if (tokens.has(word)) {
      model.weights.forEach((row, i) => { logits[i] += row[j] });
    }
  });
  const best = Math.max(...logits);
  const score = 1 / logits.reduce((sum, z) => sum + Math.exp(z - best), 0);
  return score >= .45 ? model.labels[logits.indexOf(best)] : null;
}

function explainPlan(name) {
  const reserve = 'The original model ranks records with hunger history. ';
  const share = 'One fifth of review slots, rounded down each year, go to records without that history. ';
  const pool = 'Two models score records with and without hunger history separately. Their scores compete for the same slots. ';
  switch (name) {
    case 'Original': return 'The original model needs four years of hunger data. It combines a learned ranking with a rule based on hunger levels and economic pressure.';
    case '10% reserve': return reserve + 'A regression using seven other signals ranks records for a 10% reserve, rounded down each year.';
    case '20% reserve': return reserve + share + 'A regression uses seven other signals to rank them.';
    case 'Services': return reserve + share + 'A regression also considers immunization, water and electricity coverage.';
    case 'Pressure rule': return reserve + share + 'A fixed formula combines economic, harvest and displacement signals.';
    case 'Regression': return reserve + share + 'The regression also looks for sustained price increases and weak growth.';
    case 'Trees + regression': return reserve + share + 'The model averages scores from boosted trees and regression.';
    case 'Pooled regressions': return pool + 'Both models use regression.';
    case 'Pooled trees + regression': return pool + 'Both average scores from boosted trees and regression.';
    default: throw Error('Unknown comparison method');
  }
}

function answerQuestion(model, scenario, index, question) {
  const topic = questionTopic(model, question);
  const method = scenario.methods[index];
  const numbers = question.match(/\d+/g) || [];
  const annual = scenario.years.find(row => String(row.year) === numbers[0]);
  if (numbers.length && (numbers.length !== 1 || !annual)) {
    return 'Use the controls to choose a budget or a threshold. Ask about one year from 2021 through 2024, or leave the year out for all four.';
  }
  const {events, flags} = annual || scenario;
  const caught = annual ? annual.caught[index] : method.caught;
  const unknown = annual ? annual.unknown[index] : method.unknown;
  const baseline = annual ? annual.caught[0] : scenario.methods[0].caught;
  const prefix = method.name + ' · ' + (annual ? annual.year : '2021–2024') + ' · ';
  const diff = +(caught - baseline).toFixed(3);
  switch (topic) {
    case 'found': return prefix + caught + ' of ' + events + ' documented rises were flagged in ' + flags + ' reviews.';
    case 'missed': return prefix + +(events - caught).toFixed(3) + ' of ' + events + ' documented rises went unflagged.';
    case 'false': return prefix + +(flags - caught - unknown).toFixed(3) + ' false alarms in ' + flags + ' reviews. ' + unknown + ' further outcomes were unknown.';
    case 'unknown': return prefix + unknown + ' of ' + flags + ' flags lacked a verified outcome. These were excluded from confirmed false alarms.';
    case 'change': return prefix + (diff === 0 ? 'The two totals match.' : Math.abs(diff) + (diff > 0 ? ' more' : ' fewer') + ' confirmed rises than the original.') + ' The original found ' + baseline + ' and this method found ' + caught + '.';
    case 'method': return explainPlan(method.name);
    case 'coverage': return annual ? prefix + annual.outside + ' rises were outside the original pool. The breakdown by method covers all four years.' :
      prefix + method.moved + ' reviews went to records lacking hunger history. They found ' + method.additional + ' of ' + scenario.outside + ' documented rises outside the original pool.';
    case 'limits': return index === 0 ? 'The original model leaves out records without four years of hunger data. This historical test cannot establish future accuracy.' :
      'Across all four years, the difference from the original could range from ' + method.bounds.join(' to ') + ' rises if unknown outcomes were resolved. This range only accounts for missing outcomes.';
    default: return 'Try asking about rises found, misses, false alarms, missing data, unknown outcomes, differences, reliability or how the selected method works.';
  }
}

if (typeof module !== 'undefined') module.exports = {questionTopic, answerQuestion, explainPlan};
