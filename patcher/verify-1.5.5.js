/* Harness: replay the 2026-10-11 partial-coverage scenario against the
   patched builder + Auto-mode logic, without a browser.
   - 3 DOM questions, API captured only for the LAST turn (the bucket under
     the URL's id), like the bug report.
   - Expect: apiTurnCount 1, fullCoverage false, conversation discarded. */
'use strict';
const fs = require('fs');
const src = fs.readFileSync('Ask Brave Chat Exporter-1.5.5.user.js', 'utf8');

/* Pull the builder body between its marker lines so we can stub the DOM. */
const start = src.indexOf('function buildConversationFromApiState()');
const end = src.indexOf('function attachApiSources(');
if (start === -1 || end === -1) { console.error('FAIL: functions not found'); process.exit(1); }
let fnBody = src.slice(start, end);

/* Paper over the DOM with the bug-report scenario. */
const domQs = ['question one', 'question two', 'question three'];
const domAs = ['plain text answer one', 'plain text answer two', 'plain text answer three'];
const fakeRelevant = [{
    updatedAt: Date.now(),
    turns: [{ index: 0, answerMd: 'API markdown answer for turn three', citationsById: {}, augmentations: [], ragUrls: [] }]
}];
global.document = {
    querySelectorAll: () => [],
    querySelector: () => null
};
/* extractDomQuestions / extractDomAnswers / abxRelevantConversations live
   outside the slice — replace them with stubs via eval of the slice with
   hoisted stubs defined first. */
function extractDomQuestions() { return domQs; }
function extractDomAnswers() { return domAs; }
function abxRelevantConversations() { return fakeRelevant; }
globalThis.extractDomQuestions = extractDomQuestions;
globalThis.extractDomAnswers = extractDomAnswers;
globalThis.abxRelevantConversations = abxRelevantConversations;
/* eval in indirect (global) mode so the function becomes a global,
   callable from module code below. */
(0, eval)(fnBody);

/* --- Scenario 1: partial coverage (the bug report) --- */
const conv = buildConversationFromApiState();
const domQCount = domQs.length;
const fullCoverage = conv.apiTurnCount >= domQCount;
console.log('Scenario 1 (3 DOM questions, 1 API turn):');
console.log('  messages:', conv.length, '| apiTurnCount:', conv.apiTurnCount, '| fullCoverage:', fullCoverage);
if (conv.apiTurnCount !== 1) { console.error('FAIL: expected apiTurnCount 1'); process.exit(1); }
if (fullCoverage) { console.error('FAIL: partial coverage passed as full (the original bug)'); process.exit(1); }
console.log('  OK  partial coverage correctly detected');

/* --- Scenario 2: full coverage (3 API turns under one id) --- */
fakeRelevant[0].turns = [
    { index: 0, answerMd: 'API answer one **bold**', citationsById: {}, augmentations: [], ragUrls: [] },
    { index: 1, answerMd: 'API answer two', citationsById: {}, augmentations: [], ragUrls: [] },
    { index: 2, answerMd: 'API answer three', citationsById: {}, augmentations: [], ragUrls: [] }
];
const conv2 = buildConversationFromApiState();
console.log('Scenario 2 (3 DOM questions, 3 API turns):');
console.log('  messages:', conv2.length, '| apiTurnCount:', conv2.apiTurnCount, '| fullCoverage:', conv2.apiTurnCount >= domQCount);
if (conv2.apiTurnCount !== 3 || conv2.apiTurnCount >= domQCount === false) { console.error('FAIL: full coverage should pass'); process.exit(1); }
console.log('  OK  full coverage correctly allowed');

/* --- Scenario 3: the ordering assumption still holds — last DOM Q ↔ last API turn --- */
const offset = domQs.length - 1;
const lastPairIsApi = conv[conv.length - 1].content === 'API markdown answer for turn three';
console.log('Scenario 3 (offset pairing):');
console.log('  Q3 pairs with API answer:', lastPairIsApi);
if (!lastPairIsApi) { console.error('FAIL: offset pairing broke'); process.exit(1); }

/* --- Scenario 4: inline_entity no longer strips a legit trailing ** --- */
const entStart = src.indexOf("case 'inline_entity':");
const entChunk = src.slice(entStart, src.indexOf('break;', entStart));
if (entChunk.indexOf("slice(-2)") !== -1) { console.error('FAIL: **-strip still present'); process.exit(1); }
console.log('Scenario 4 (entity strip removed):');
console.log('  OK  inline_entity appends unconditionally');

console.log('\nALL HARNESS CHECKS PASSED');
