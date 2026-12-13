import test from 'node:test';
import assert from 'node:assert/strict';
import {coverageRows} from '../atlas/technology-regions.js';
import {spreadFixture,technologyFixture} from './spread-fixture.js';

const tech=technologyFixture();
const spread=spreadFixture();
const rows=(year,cap,mode='model',activity='cumulative')=>coverageRows(spread,tech,year,'farming',mode,null,cap,activity);
const has=(items,id)=>items.some(r=>r.regions.some(c=>c.coverage_id===id));

test('regional adoption expands potato and chicken availability before statistical reporting',()=>{
  for(const [name,year,cap] of [
    ['potato-ireland',1700,'farming-potatoes'],
    ['potato-scotland',1775,'farming-potatoes'],
    ['potato-southwest-china',1800,'farming-potatoes'],
    ['potato-northern-europe',1815,'farming-potatoes'],
    ['potato-eastern-north-america',1845,'farming-potatoes'],
    ['chicken-southern-britain',-300,'farming-chickens'],
    ['chicken-southern-scandinavia',1000,'farming-chickens'],
    ['chicken-madagascar',1000,'farming-chickens'],
  ]){
    const id='historical-'+name;
    assert.equal(has(rows(year-1,cap),id),false,id+' must wait for its regional phase');
    assert.equal(has(rows(year,cap),id),true,id+' must not wait until 1961');
    const affected=rows(year,cap).filter(r=>r.regions.some(c=>c.coverage_id===id));
    assert.ok(affected.length>3,id+' must extend beyond one source cell');
    assert.ok(affected.every(r=>r.regions.some(c=>tech.sources[c.record.sources[0]])));
  }
});

test('regional historical reach stays a species-specific hypothesis, separate from activity and observations',()=>{
  const historical=tech.coverage.filter(c=>c.id.startsWith('historical-potato-')||c.id.startsWith('historical-chicken-'));
  assert.ok(historical.length>0);
  for(const record of historical){
    const cap=record.id.startsWith('historical-potato-')?'farming-potatoes':'farming-chickens';
    assert.equal(record.basis,'regional assumption');
    assert.equal(record.scope.kind,'geometry');
    assert.equal(record.activity,undefined);
    assert.equal(has(rows(1900,cap,'evidence'),record.id),false);
    assert.equal(has(rows(1900,cap,'model','active'),record.id),false);
    assert.equal(has(rows(1900,cap==='farming-potatoes'?'farming-chickens':'farming-potatoes'),record.id),false);
  }
  assert.ok(!spread.direct.some(c=>c.attestation.startsWith('historical-')));
});

test('1746 potato availability includes early cultivation and exchange beyond later staple-adoption regions',()=>{
  const current=rows(1746,'farming-potatoes');
  for(const [key,start] of [
    ['spain-circulation',1740],['galicia',1740],['england-wales',1730],
    ['german-gardens',1725],['italian-gardens',1725],['dutch-central',1731],
    ['dutch-eastern',1746],['china-coastal',1725],['western-yunnan',1725],
    ['north-andes',1600],['central-andes',1600],
  ]){
    const id='historical-potato-'+key;
    assert.equal(has(rows(start-1,'farming-potatoes'),id),false);
    assert.equal(has(current,id),true,id+' must already contribute in 1746');
    const record=tech.coverage.find(c=>c.id===id);
    assert.match(record.meaning,/not a claim of widespread staple farming/);
    assert.ok(record.sources.every(s=>tech.sources[s]?.url));
  }
  assert.equal(has(current,'historical-potato-northern-europe'),false);
  assert.equal(has(current,'historical-potato-southwest-china'),false);
  assert.equal(has(rows(1746,'farming-chickens'),'historical-potato-china-coastal'),false);
});
