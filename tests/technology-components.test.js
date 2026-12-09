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
  assert.equal(relatedObjectEvidence(data,data.attestations.find(a=>a.id==='printing-cheongju')),null);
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
test('smelting filters regional and polity assumptions as well as observations',()=>{
  const rows=coverageRows(spreadFixture(),data,2026,'iron','model',null,'iron-smelting');
  assert.ok(rows.some(r=>r.first?.id==='iron-hammeh'));
  assert.ok(rows.every(r=>r.evidence.every(a=>a.capabilities.includes('iron-smelting'))));
  assert.ok(rows.every(r=>r.regions.every(c=>c.capabilities.includes('iron-smelting'))));
  assert.ok(rows.every(r=>r.assumptions.every(c=>!['iron-llyn-fawr','iron-llyn-cerrig','iron-beth-shemesh'].includes(c.attestation))));
});
