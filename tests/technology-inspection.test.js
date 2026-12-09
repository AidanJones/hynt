import test from 'node:test';
import assert from 'node:assert/strict';
import {readState,serializeState} from '../atlas/state.js';
import {mapCaption} from '../atlas/layout.js';
test('local contact links preserve their claim and higher zoom without changing old overview links',()=>{
  const local=readState('#y=-599&l=technology&t=iron&tc=model&inspect=basin:iron-llyn-fawr&c=-3.57,51.73,10.5');
  assert.equal(local.technologyInspection,'basin:iron-llyn-fawr');assert.equal(local.camera[2],10.5);
  assert.deepEqual(readState(serializeState(local)),local);
  assert.match(mapCaption(local),/does not improve historical precision/);
  for(const hash of ['#c=0,0,10','#inspect=bad&c=0,0,10','#l=polity&inspect=basin:iron-llyn-fawr&c=0,0,10','#tc=evidence&inspect=basin:iron-llyn-fawr&c=0,0,10']){
    const invalid=readState(hash);assert.equal(invalid.technologyInspection,'');assert.equal(invalid.camera[2],1.8);
  }
});
