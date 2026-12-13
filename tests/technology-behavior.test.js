import test from 'node:test';
import assert from 'node:assert/strict';
import {evidenceNavigation,visibleAttestations,visibleTransmissions} from '../atlas/technology.js';
import {coverageRows} from '../atlas/technology-regions.js';
import {spreadFixture,technologyFixture} from './spread-fixture.js';
const tech=technologyFixture();
const regions=spreadFixture();

test('a reader follows writing evidence forward and back without adding invented transfer routes',()=>{
  const start=evidenceNavigation(tech,-4000,'writing');
  assert.equal(start.first,-3200);assert.equal(start.previous,null);assert.equal(start.next,-3200);
  assert.equal(evidenceNavigation(tech,-3200,'writing').next,-2600);
  assert.equal(evidenceNavigation(tech,-2600,'writing').previous,-3200);
  assert.deepEqual(visibleAttestations(tech,-3200,'writing').map(a=>a.id).sort(),['writing-abydos','writing-uruk']);
  assert.ok(visibleAttestations(tech,-1200,'writing').some(a=>a.id==='writing-anyang'));
  assert.ok(!visibleTransmissions(tech,visibleAttestations(tech,-1200,'writing'),-1200).some(t=>t.destination==='writing-anyang'));
  const end=evidenceNavigation(tech,2026,'writing');assert.equal(end.next,null);assert.equal(end.reached,end.total);
});

test('switching from iron to mathematics or algebra has its own chronology and finite navigation',()=>{
  assert.equal(evidenceNavigation(tech,117,'iron').first,-930);
  assert.equal(evidenceNavigation(tech,117,'mathematics').first,-1850);
  assert.equal(evidenceNavigation(tech,117,'algebra').first,628);
  assert.equal(evidenceNavigation(tech,628,'algebra').next,820);
  assert.equal(evidenceNavigation(tech,820,'algebra').next,1145);
  assert.equal(evidenceNavigation(tech,1145,'algebra').next,1247);
  assert.equal(evidenceNavigation(tech,1247,'algebra').next,1545);
  assert.equal(evidenceNavigation(tech,1545,'algebra').next,null);
  assert.equal(visibleTransmissions(tech,visibleAttestations(tech,820,'algebra'),820).length,0);
  assert.equal(visibleTransmissions(tech,visibleAttestations(tech,1145,'algebra'),1145).length,1);
  assert.equal(evidenceNavigation(tech,117,'not-a-package').first,null);
});

test('a reader sees date uncertainty separately from optional whole-polity coverage',()=>{
  const row=year=>coverageRows(regions,tech,year,'writing','evidence').find(r=>r.evidence.some(a=>a.id==='writing-uruk'));
  assert.equal(row(-3200).status,'window');assert.equal(row(-3000).status,'direct');
  assert.ok(coverageRows(regions,tech,117,'writing','evidence').every(r=>!r.assumptions.length));
  const inferred=coverageRows(regions,tech,117,'writing','polity').filter(r=>r.status==='inferred');
  assert.ok(inferred.length>0);
  assert.ok(inferred.every(r=>!r.evidence.length&&r.assumptions.every(a=>a.year<=117)));
});
