import test from 'node:test';
import assert from 'node:assert/strict';
import {coverageRows,rowsEqual} from '../atlas/technology-regions.js';
import {spreadFixture,technologyFixture} from './spread-fixture.js';

const data=spreadFixture(),tech=technologyFixture();

test('every package evolves at computed arrival boundaries, not a fixed example year',()=>{
  for(const pack of tech.packages){
    const claim=data.diffusion.find(c=>c.technology===pack.id);
    assert.ok(claim,'missing general inference for '+pack.id);
    const [cell,day]=claim.arrivals[0],cap=claim.capabilities[0];
    const query=(tick,mode='model',activity='cumulative')=>coverageRows(data,tech,1,pack.id,mode,tick,cap,activity);
    const has=rows=>rows.find(r=>r.cell.id===cell).diffusion.some(c=>c.id===claim.id);
    assert.equal(has(query(day-1)),false);
    assert.equal(has(query(day)),true);
    assert.equal(has(query(day+1000)),true);
    assert.equal(has(query(day,'evidence')),false);
    assert.equal(has(query(day,'polity')),false);
    assert.equal(has(query(day,'model','active')),false);
    const row=query(day).find(r=>r.cell.id===cell);
    assert.ok(row.diffusion.every(c=>tech.attestations.some(a=>a.id===c.evidence)));
  }
});

test('source dates, species and manufacturing capabilities constrain every general claim',()=>{
  for(const claim of data.diffusion){
    const source=tech.attestations.find(a=>a.id===claim.evidence);
    assert.ok(source&&source.package===claim.technology);
    assert.ok(claim.capabilities.every(c=>source.capabilities.includes(c)));
    assert.ok(claim.arrivals.every(([,day])=>day>source.temporal.latest_exclusive-1));
    assert.equal(claim.activity,undefined);
    assert.deepEqual(claim.sources,source.sources);
  }
  const paper=data.diffusion.find(c=>c.capabilities[0]==='paper-use');
  assert.ok(paper&&!paper.capabilities.includes('paper-making'));
  const potato=data.diffusion.find(c=>c.capabilities[0]==='farming-potatoes');
  assert.ok(potato&&!potato.capabilities.includes('farming-chickens'));
  assert.ok(!data.diffusion.some(c=>c.evidence==='farming-stock-la-gomera'));
});

test('an arriving source scenario refreshes a cell even when its other coverage is unchanged',()=>{
  const base={cell:{geometry:{}},evidence:[],assumptions:[],regions:[],status:'inferred',diffusion:[]};
  assert.equal(rowsEqual([base],[{...base,diffusion:[{id:'diffusion:new'}]}]),false);
  assert.equal(rowsEqual([{...base,diffusion:[{id:'a'}]}],[{...base,diffusion:[{id:'b'}]}]),false);
});
