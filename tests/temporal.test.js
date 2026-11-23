import test from 'node:test';
import assert from 'node:assert/strict';
import {dayNumber,dateParts,parseDate,formatDate,yearBounds} from '../atlas/temporal.js';
import {readState,serializeState} from '../atlas/state.js';
import {visibleAttestations,evidenceNavigation} from '../atlas/technology.js';
test('daily chronology crosses BCE/CE, leap centuries and deep time without Date',()=>{
  assert.equal(dayNumber(1),0);assert.equal(dayNumber(-1,12,31)+1,0);
  for(const year of [-298051,-4801,-1,1,4,100,400,1066,2026])for(const calendar of ['gregorian','julian']){
    const t=dayNumber(year,3,1,calendar);assert.deepEqual(dateParts(t,calendar),{year,month:3,day:1});
    assert.equal(parseDate(formatDate(t,calendar),calendar),t);
  }
  assert.equal(parseDate('1900-02-29 CE'),null);assert.notEqual(parseDate('1900-02-29 CE','julian'),null);
  assert.equal(parseDate('0000-01-01 CE'),null);
  assert.equal(dayNumber(1066,10,14,'julian'),dayNumber(1066,10,20));
});
test('old annual links remain annual; exact day and calendar round-trip',()=>{
  assert.equal(readState('#y=117').day,null);
  const s=readState('#date=1066-10-14%20CE&cal=julian&l=events');
  assert.equal(s.day,dayNumber(1066,10,20));assert.deepEqual(readState(serializeState(s)),s);
  assert.equal(readState('#y=117&date=1900-02-29%20CE').day,null);
});
test('daily evidence does not appear early and year-only evidence retains its interval',()=>{
  const t=dayNumber(105,6,1),data={attestations:[{id:'day',package:'paper',date_from:105,date_to:105,temporal:{earliest:t,latest_exclusive:t+1,precision:'day'}}]};
  assert.equal(visibleAttestations(data,105,'paper','cumulative',t-1).length,0);
  assert.equal(visibleAttestations(data,105,'paper','window',t).length,1);
  assert.equal(visibleAttestations(data,105,'paper','window',t+1).length,0);
  assert.equal(visibleAttestations(data,105,'paper','cumulative',t+1).length,1);
  assert.equal(evidenceNavigation(data,105,'paper',t-1).next,t);
  assert.equal(evidenceNavigation(data,105,'paper',t).next,null);
});
