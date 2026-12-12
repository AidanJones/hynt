import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {visibleAttestations,journeyNavigation,relatedObjectEvidence,evidenceReviews} from '../atlas/technology.js';
import {readState,serializeState} from '../atlas/state.js';
import {coverageRows} from '../atlas/technology-regions.js';
import {spreadFixture} from './spread-fixture.js';
const data=JSON.parse(readFileSync(new URL('../atlas/data/technologies.json',import.meta.url)));
test('iron finds cannot establish smelting; paper use cannot establish manufacture',()=>{
  const iron=visibleAttestations(data,2026,'iron','cumulative',null,'iron-smelting');
  assert.ok(iron.some(a=>a.id==='iron-rwanda-burundi-sixth-century'));
  assert.ok(iron.every(a=>!['iron-llyn-fawr','iron-xinzheng-cast','iron-merv-crucible'].includes(a.id)));
  assert.ok(!visibleAttestations(data,2026,'paper','cumulative',null,'paper-making').some(a=>a.id==='paper-egypt'));
});
test('default journey includes later regional milestones and evidence-only remains available',()=>{
  const state={...readState('#y=43&l=technology&t=writing'),technologyCapability:'writing-recording'};
  assert.ok(journeyNavigation(data,state).next>43);
  assert.equal(journeyNavigation(data,{...state,technologyJourney:'evidence'}).next,868);
  assert.deepEqual(readState(serializeState({...state,technologyJourney:'evidence'})),{...state,technologyJourney:'evidence'});
});

test('a shared object provides navigation but cannot grant manufacture or a transmission route',()=>{
  const print=data.attestations.find(a=>a.id==='printing-diamond-sutra');
  const related=relatedObjectEvidence(data,print);
  assert.deepEqual(related.records.map(r=>r.package).sort(),['paper','writing']);
  assert.deepEqual(related.records.find(r=>r.package==='paper').capabilities,['paper-use']);
  assert.ok(!data.transmissions.some(t=>related.records.some(r=>[t.origin,t.destination].includes(r.id))));
  const jikji=relatedObjectEvidence(data,data.attestations.find(a=>a.id==='printing-cheongju'));
  assert.deepEqual(jikji.records.map(r=>r.package).sort(),['paper','writing']);
  assert.deepEqual(jikji.records.find(r=>r.package==='paper').capabilities,['paper-use']);
  assert.ok(jikji.records.every(r=>!r.polity_eligible));
  assert.equal(relatedObjectEvidence(data,data.attestations.find(a=>!a.object_id)),null);
  assert.ok(!visibleAttestations(data,867,'writing').some(a=>a.object_id===print.object_id));
});

test('dating reviews stay outside milestone navigation and mapped attestations',()=>{
  const reviews=evidenceReviews(data,'mathematics');
  assert.equal(reviews.length,1);
  assert.equal(reviews[0].status,'research-only');
  assert.ok(!data.attestations.some(a=>a.id===reviews[0].id));
  assert.deepEqual(evidenceReviews(data,'paper'),[]);
  assert.equal(journeyNavigation({...data,evidence_reviews:[]},{...readState('#y=799&t=mathematics'),technologyJourney:'evidence'}).next,journeyNavigation(data,{...readState('#y=799&t=mathematics'),technologyJourney:'evidence'}).next);
});

test('directly dated maize presence never grants cultivation or raw-BP map dates',()=>{
  const before=visibleAttestations(data,-4350,'farming','cumulative',null,'farming-maize-use');
  assert.deepEqual(before.map(r=>r.id),['farming-guila-naquitz-c9']);
  const cobs=visibleAttestations(data,-4300,'farming','cumulative',null,'farming-maize-use');
  assert.equal(cobs.length,2);
  assert.ok(!visibleAttestations(data,-4300,'farming','cumulative',null,'farming-cultivation').some(r=>r.dating));
  assert.ok(!visibleAttestations(data,-5000,'farming','cumulative',null,'farming-maize-use').length);
  const withoutComparisons={...data,attestations:data.attestations.map(r=>r.dating?{...r,dating:{...r.dating,comparisons:[]}}:r)};
  const state={...readState('#y=-4355&t=farming&cap=farming-maize-use'),technologyJourney:'evidence'};
  assert.deepEqual(journeyNavigation(data,state),journeyNavigation(withoutComparisons,state));
  assert.ok(!visibleAttestations(data,-4346,'farming','cumulative',null,'farming-maize-use').some(r=>r.id==='farming-guila-naquitz-d10'));
});

test('Maya object navigation separates paper use, written recording and calculation',()=>{
  const related=relatedObjectEvidence(data,data.attestations.find(r=>r.id==='math-maya-codex'));
  assert.deepEqual(related.records.map(r=>r.package).sort(),['paper','writing']);
  assert.ok(related.records.every(r=>!r.polity_eligible&&r.date_from===1300&&r.date_to===1521));
  assert.ok(!visibleAttestations(data,1521,'paper','cumulative',null,'paper-making').some(r=>r.object_id==='dresden-maya-codex'));
});
test('smelting filters regional and polity assumptions as well as observations',()=>{
  const rows=coverageRows(spreadFixture(),data,2026,'iron','model',null,'iron-smelting');
  assert.ok(rows.some(r=>r.first?.id==='iron-hammeh'));
  assert.ok(rows.every(r=>r.evidence.every(a=>a.capabilities.includes('iron-smelting'))));
  assert.ok(rows.every(r=>r.regions.every(c=>c.capabilities.includes('iron-smelting'))));
  assert.ok(rows.every(r=>r.assumptions.every(c=>!['iron-llyn-fawr','iron-llyn-cerrig','iron-beth-shemesh'].includes(c.attestation))));
});
