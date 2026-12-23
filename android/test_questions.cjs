// Compare Android's native classifier with the browser model on the same inputs.
const {execFileSync} = require('node:child_process');
const {mkdtempSync, rmSync, writeFileSync} = require('node:fs');
const {tmpdir} = require('node:os');
const {join} = require('node:path');
const assert = require('node:assert/strict');
const {answerQuestion} = require('../world/questions.js');
const model = require('../world/questions.json');
const s = require('../world/reach.json').later.find(r => r.budget===.2 && r.threshold===1);
const plan = s.methods.findIndex(m => m.name==='20% reserve');
const questions = [
    'Who was left out?', 'How many false alarms?', 'What changed?', 'What was found?',
    'Can I trust this?', 'What did we miss?', 'How does the model work?', 'Unknown outcomes?',
    'WHICH warnings were false positives?', 'Is this reliable?', 'Missing records?',
    'What are the limits here?', 'What is different from the baseline?', 'What was found found?',
    'Tell a joke', 'What is the world population?', 'What caused hunger?', ''
];
const inputs = questions.flatMap(q => ['', ' 2021',' 2022',' 2023',' 2024',' 2025',' 2021 2022'].map(y=>q+y));
const temp = mkdtempSync(join(tmpdir(), 'aidealai-'));
try {
    const javaFile = join(temp,'Probe.java');
    const modelFile = join(temp,'Model.java');
    execFileSync(process.execPath, [join(__dirname,'model.cjs'), modelFile]);
    writeFileSync(javaFile, `package io.github.stepenkoanatoli.aidealai;
        class Probe {
            public static void main(String[] args) {
                for (String question : args) System.out.println(Questions.answer(question));
            }
        }`);
    execFileSync('java', ['-m', 'jdk.compiler/com.sun.tools.javac.Main', '-encoding', 'UTF-8', '-d', temp,
        javaFile, modelFile, join(__dirname, 'src','Questions.java')]);
    const actual = execFileSync('java', ['-Dfile.encoding=UTF-8','-Dstdout.encoding=UTF-8','-cp', temp,
        'io.github.stepenkoanatoli.aidealai.Probe', ...inputs], {encoding:'utf8'}).trim().split(/\r?\n/);
    assert.equal(actual.length, inputs.length);
    inputs.forEach((q,i) => {
        const expected = answerQuestion(model,s,plan,q);
        if (expected.startsWith('Try asking')) assert.match(actual[i], /^Try asking/,q);
        else if (expected.startsWith('Use the controls')) assert.match(actual[i], /^Ask about one year/,q);
        else assert.equal(actual[i], expected, q);
    });
    console.log('Native answers checked against dashboard:',inputs.length);
} finally {
    rmSync(temp, {recursive:true,force:true});
}
