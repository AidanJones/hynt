import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import {activeAt, ceasedAt, activityDates} from '../atlas/activity.js';
import {hydrateTechnologyData} from '../atlas/technology-data.js';
import {visibleAttestations, journeyNavigation} from '../atlas/technology.js';
import {coverageRows} from '../atlas/technology-regions.js';
import {readState, serializeState} from '../atlas/state.js';
import {dayNumber, yearBounds} from '../atlas/temporal.js';
import {spreadFixture} from './spread-fixture.js';

const root=new URL('../atlas/',import.meta.url);
const core=JSON.parse(readFileSync(new URL('data/technologies.json',root)));
const tech=await hydrateTechnologyData(core,async ref=>JSON.parse(gunzipSync(readFileSync(new URL(ref.url,root)))));

test('a cessation ends activity, preserves history and does not turn an expired report into closure',()=>{
  const facility=tech.attestations.find(a=>a.id==='iron-port-talbot-legacy');
  assert.equal(activeAt(facility,dayNumber(2024,9,30)),true);
  assert.equal(activeAt(facility,dayNumber(2024,10,1)),false);
  assert.equal(ceasedAt(facility,dayNumber(2024,10,1)),true);
  assert.ok(visibleAttestations(tech,2025,'iron','cumulative').includes(facility));
  assert.ok(!visibleAttestations(tech,2025,'iron','active').includes(facility));
  const nz=tech.coverage.find(c=>c.scope.code==='NZL'&&c.package==='farming'&&c.activity?.through_year===2024);
  assert.equal(activeAt(nz,dayNumber(2024,12,31)),true);
  assert.equal(activeAt(nz,dayNumber(2025)),false);
  assert.equal(ceasedAt(nz,dayNumber(2025)),false);
});

test('an uncertain archaeological window is not an operating lifespan',()=>{
  const chicken=tech.attestations.find(a=>a.id==='farming-chickens-ban-non-wat');
  assert.equal(activeAt(chicken,dayNumber(-1400)),false);
  assert.ok(visibleAttestations(tech,-1400,'farming','cumulative').includes(chicken));
  assert.ok(!visibleAttestations(tech,-1400,'farming','active').includes(chicken));
});

test('active regional maps omit retained contact and polity hypotheses and expire snapshots',()=>{
  const data=spreadFixture();
  const rows=(year,activityMode)=>coverageRows(data,tech,year,'farming','model',null,'farming-potatoes',activityMode);
  assert.ok(rows(2024,'active').some(r=>r.regions.some(c=>c.record.scope.code==='NZL')));
  assert.ok(rows(2025,'active').every(r=>!r.regions.length&&!r.assumptions.length&&!r.evidence.length));
  assert.ok(rows(2025,'cumulative').some(r=>r.regions.some(c=>c.record.scope.code==='NZL')));
  assert.ok(rows(2024,'active').every(r=>r.regions.every(c=>!!c.record.activity)));
});

test('activity navigation includes documented closure boundaries and shared links retain the mode',()=>{
  const facility=tech.attestations.find(a=>a.id==='iron-port-talbot-legacy');
  assert.deepEqual(activityDates([facility],{year:2023}),[1953,2024]);
  const dates=activityDates([facility],{year:2024,day:dayNumber(2024,9,30)});
  assert.equal(dates.at(-1),dayNumber(2024,10,1));
  const state=readState('#y=2024&l=technology&t=iron&cap=iron-blast-furnace&tm=active');
  assert.equal(readState(serializeState(state)).technologyMode,'active');
  const next=journeyNavigation(tech,{...state,year:2023,day:null});
  assert.equal(next.next,2024);
  assert.equal(activityDates([{activity:{from_year:-1,through_year:-1,effective_from:dayNumber(-1),valid_to:yearBounds(-1)[1]}}],{}).at(-1),1);
});

test('compressed production hydration rejects incomplete or overlapping records without mutating the core',async()=>{
  assert.equal(tech.coverage.length,core.coverage.length+core.production_snapshot.records+core.regional_snapshot.records);
  const input={coverage:[{id:'one'}],production_snapshot:{records:1}};
  await assert.rejects(()=>hydrateTechnologyData(input,async()=>({coverage:[]})),/Incomplete/);
  await assert.rejects(()=>hydrateTechnologyData(input,async()=>({coverage:[{id:'one'}]})),/Duplicate/);
  assert.equal(input.coverage.length,1);
});
