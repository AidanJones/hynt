import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {coverageRows,bandSignature,rowsEqual,sameCellIds,TechnologyRegions} from '../atlas/technology-regions.js';
import {readState,serializeState} from '../atlas/state.js';
import {spreadFixture} from './spread-fixture.js';
import {dayNumber} from '../atlas/temporal.js';
const data=spreadFixture();
const tech=JSON.parse(readFileSync(new URL('../atlas/data/technologies.json',import.meta.url)));

test('modern coverage is a finite assumption, never backdated or presented as direct evidence',()=>{
  for(const packageID of ['mathematics','writing']) {
    const rows=(year,mode='model',day=null)=>coverageRows(data,tech,year,packageID,mode,day);
    const modern=r=>r.regions.filter(c=>c.record.scope.kind==='world-land');
    assert.ok(rows(2020).every(r=>!modern(r).length));
    assert.ok(rows(2021,'model',dayNumber(2021)).every(r=>modern(r).length===1));
    assert.ok(rows(2026).every(r=>modern(r).length===1&&r.status!=='unknown'));
    assert.ok(rows(2027).every(r=>!r.regions.length));
    for(const mode of ['evidence','polity'])assert.ok(rows(2026,mode).every(r=>r.regions.every(c=>c.basis==='regional evidence')));
    assert.ok(rows(2026).filter(r=>r.status==='regional').every(r=>!r.first));
  }
  assert.ok(coverageRows(data,tech,2026,'iron','model').every(r=>r.regions.every(c=>c.record.scope.kind!=='world-land')));
});

test('historical mathematics grows through dated regional milestones before the modern benchmark',()=>{
  const count=year=>coverageRows(data,tech,year,'mathematics','model').filter(r=>r.regions.length).length;
  const years=[-2000,-1850,-1600,-250,263,628,900,1000,1200,1300,1600];
  const counts=years.map(count);
  assert.equal(counts[0],0);
  for(let i=1;i<counts.length;i++)assert.ok(counts[i]>counts[i-1],`${years[i]} should add regional coverage`);
  assert.ok(count(2020)<count(2021));
  for(const record of tech.coverage.filter(c=>c.package==='mathematics'&&c.scope.kind==='geometry')) {
    assert.ok(coverageRows(data,tech,record.from_year-1,'mathematics','model').every(r=>!r.regions.some(c=>c.coverage_id===record.id)));
    assert.ok(coverageRows(data,tech,record.from_year,'mathematics','model').some(r=>r.regions.some(c=>c.coverage_id===record.id)));
  }
});

test('regional writing retains pre-Roman evidence and date uncertainty',()=>{
  const id=data.direct.find(a=>a.attestation==='writing-commius').cell;
  const row=year=>coverageRows(data,tech,year,'writing').find(r=>r.cell.id===id);
  assert.equal(row(-41).status,'unknown');
  assert.equal(row(-30).status,'window');
  assert.equal(row(-25).status,'direct');
  assert.equal(row(2026).first.id,'writing-commius');
});

test('1771 American mathematics includes Atlantic practice and independent Andean accounting',()=>{
  const rows=coverageRows(data,tech,1771,'mathematics','model');
  // Stable S2 level-6 cells containing Boston, New York, Philadelphia, Virginia and Cusco.
  for(const id of ['s2:6:89e3','s2:6:89c3','s2:6:89c7','s2:6:89b7','s2:6:916d']) {
    const row=rows.find(r=>r.cell.id===id);
    assert.ok(row?.regions.length,`${id} should have historical regional coverage in 1771`);
    assert.notEqual(row.status,'unknown');
  }
  const before=coverageRows(data,tech,1649,'mathematics','model');
  assert.ok(!before.find(r=>r.cell.id==='s2:6:89e3').regions.some(c=>c.coverage_id==='math-region-new-england'));
  assert.ok(rows.find(r=>r.cell.id==='s2:6:916d').regions.some(c=>c.coverage_id==='math-region-andes'));
  assert.ok(!rows.find(r=>r.cell.id==='s2:6:8095').regions.some(c=>c.coverage_id==='math-region-atlantic-america'));
  const recorded=tech.attestations.filter(a=>a.package==='mathematics'&&a.date_to<1771);
  assert.ok(recorded.some(a=>a.id==='math-harvard-colonial')&&recorded.some(a=>a.id==='math-washington-copybooks'));
  assert.ok(!tech.transmissions.some(t=>t.destination==='math-inka-chulpaca'));
});
test('polity assumption is optional, starts at latest date and persists without new conquests',()=>{
  const model=data.inferred.find(m=>m.attestation==='writing-bloomberg'&&m.cells.some(id=>!data.direct.some(d=>d.cell===id&&tech.attestations.find(a=>a.id===d.attestation)?.package==='writing')));
  assert.ok(model);
  const id=model.cells.find(id=>!data.direct.some(d=>d.cell===id&&tech.attestations.find(a=>a.id===d.attestation)?.package==='writing'));
  const row=(year,mode)=>coverageRows(data,tech,year,'writing',mode).find(r=>r.cell.id===id);
  assert.equal(row(2026,'evidence').status,'unknown');
  assert.ok(!row(model.year-1,'polity').assumptions.some(m=>m.attestation==='writing-bloomberg'));
  assert.ok(row(model.year,'polity').assumptions.some(m=>m.attestation==='writing-bloomberg'));
  assert.equal(row(2026,'polity').status,'inferred');
});
test('all coverage modes and old links round-trip safely',()=>{
  for(const mode of ['off','evidence','polity','model']) {
    const state={...readState('#y=117'),technologyCoverage:mode};
    assert.equal(readState(serializeState(state)).technologyCoverage,mode);
  }
  assert.equal(readState('#y=117&tc=bad').technologyCoverage,'model');
  assert.equal(readState('').technologyPackage,'writing');
  assert.equal(readState('').technologyCoverage,'model');
});

test('the regional change key depends only on its inputs, not on the cells',()=>{
  const inputs={package:'writing',coverage:'model',tick:42,revision:7};
  const key=bandSignature(inputs);
  assert.equal(key,bandSignature({...inputs}),'the same inputs must give the same key');
  assert.notEqual(key,bandSignature({...inputs,tick:43}),'a different day is a different key');
  assert.notEqual(key,bandSignature({...inputs,package:'iron'}),'a different package is a different key');
  assert.notEqual(key,bandSignature({...inputs,coverage:'evidence'}),'a different coverage is a different key');
  assert.notEqual(key,bandSignature({...inputs,revision:8}),'newly loaded data is a different key');
  // The key must not grow with the number of cells, or it is no cheaper than
  // stringifying them.
  assert.ok(key.length<32,`the key should stay short, got ${key.length} characters`);
});

const row=(over={})=>({cell:{geometry:{type:'Point',coordinates:[0,0]},properties:{}},status:'direct',first:{id:'writing-uruk'},model:{attestation:'writing-uruk'},evidence:[{id:'a'}],assumptions:[],regions:[{id:'r1'}],...over});

test('row comparison notices every field that changes the map',()=>{
  const base=row();
  assert.equal(rowsEqual([base],[row()]),true);
  assert.equal(rowsEqual([base],[row({status:'window'})]),false);
  assert.equal(rowsEqual([base],[row({first:{id:'writing-harappa'}})]),false);
  assert.equal(rowsEqual([base],[row({model:{attestation:'writing-harappa'}})]),false);
  assert.equal(rowsEqual([base],[row({evidence:[{id:'a'},{id:'b'}]})]),false);
  assert.equal(rowsEqual([base],[row({assumptions:[{id:'x'}]})]),false);
  assert.equal(rowsEqual([base],[row({regions:[{id:'r1'},{id:'r2'}]})]),false);
  assert.equal(rowsEqual([base],[row({regions:[{id:'r9'}]})]),false);
  assert.equal(rowsEqual([base],[row({cell:{geometry:null,properties:{}}})]),false);
  assert.equal(rowsEqual([base],[row({first:null})]),false);
  assert.equal(rowsEqual([base,row({status:'window'})],[row(),row({status:'window'})]),true);
  assert.equal(rowsEqual([base],[row(),row()]),false,'different row counts differ');
  assert.equal(rowsEqual(null,[row()]),false);
  assert.equal(rowsEqual([row()],null),false);
});

test('cell lists are compared by identity, not by being rebuilt',()=>{
  const a=[{id:'s2:6:89e3'},{id:'s2:6:89c3'}];
  assert.equal(sameCellIds(a,[{id:'s2:6:89e3'},{id:'s2:6:89c3'}]),true);
  assert.equal(sameCellIds(a,[{id:'s2:6:89e3'},{id:'s2:6:89c7'}]),false);
  assert.equal(sameCellIds(a,[{id:'s2:6:89e3'}]),false);
  assert.equal(sameCellIds(a,[]),false);
  assert.equal(sameCellIds(null,a),false);
  assert.equal(sameCellIds(a,null),false);
  assert.equal(sameCellIds([],[]),true);
});

test('reach expiry refreshes the list even when every coverage row is unchanged',async()=>{
  const layer=Object.create(TechnologyRegions.prototype),lists=[],sources=new Map();
  layer.map={getSource:id=>({setData:value=>sources.set(id,value)})};
  layer.data={direct:[],inferred:[],regional:[],cells:{features:[]},reach:[{
    id:'trade:paper',effective_from:0,valid_to:dayNumber(1601),basis:'trade-network scenario',
    display_geometry:{type:'Polygon',coordinates:[[[0,0],[1,0],[1,1],[0,0]]]},
  }]};
  layer.technologies={attestations:[]};
  layer.status={sync(){},loading(){}};
  layer.renderList=()=>lists.push(layer.activeReach.map(c=>c.id));
  const state={technology:true,technologyPackage:'paper',technologyCoverage:'model',year:1600};
  await layer.update(state);
  await layer.update({...state,year:1601});
  assert.deepEqual(lists,[['trade:paper'],[]]);
  assert.deepEqual(sources.get('technology-reach').features,[]);
  await layer.update(state);
  assert.deepEqual(lists.at(-1),['trade:paper']);
});
