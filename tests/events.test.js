import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {dayOfYear,campaignPrefix,activeEvents,campaignDateLabel} from '../atlas/events.js';
import {readState,serializeState} from '../atlas/state.js';
const data=JSON.parse(readFileSync(new URL('../atlas/data/events.json',import.meta.url)));
test('campaign progress respects each independent waypoint date',()=>{
  const c=data.campaigns[0],first=c.waypoints[0],last=c.waypoints.at(-1);
  assert.deepEqual(campaignPrefix(c,dayOfYear(first.date)-1),[]);
  assert.deepEqual(campaignPrefix(c,dayOfYear(first.date)),[first.coordinates]);
  assert.deepEqual(campaignPrefix(c,dayOfYear(c.waypoints[1].date)).at(-1),c.waypoints[1].coordinates);
  assert.deepEqual(campaignPrefix(c,dayOfYear(last.date)),c.waypoints.map(w=>w.coordinates));
});
test('1066 events obey category and intra-year date without leaking to adjacent years',()=>{
  const s={events:true,year:1066,eventCategory:'battle',campaignDay:dayOfYear('1066-09-25')};
  assert.deepEqual(activeEvents(data,s).map(e=>e.id),['fulford','stamford-bridge']);
  assert.equal(activeEvents(data,{...s,year:1067}).length,0);
  const round=readState(serializeState({...readState('#y=1066'),...s}));
  assert.equal(round.campaignDay,s.campaignDay);assert.equal(round.events,true);
});
test('day numbers come from the atlas calendar, not from the browser clock',()=>{
  assert.equal(dayOfYear('1066-09-20'),263,'20 September is day 263 of a common year');
  assert.equal(dayOfYear('1066-01-01'),1);
  assert.equal(dayOfYear('1066-12-31'),365);
  // Julian and Gregorian disagree about leap days in century years.
  assert.equal(dayOfYear('1700-03-01','julian'),61,'1700 is a leap year in the Julian calendar');
  assert.equal(dayOfYear('1700-03-01','gregorian'),60,'1700 is not a leap year in the Gregorian calendar');
  assert.equal(dayOfYear('1600-03-01','gregorian'),61,'1600 is a leap year in both');
  // BCE dates have no year zero.
  assert.equal(dayOfYear('0044-03-15 BCE'),74);
  assert.equal(dayOfYear('0001-01-01 BCE'),1);
});
test('the campaign day label reads as a date, in BCE as in CE',()=>{
  assert.equal(campaignDateLabel(1066,263),'20 Sep 1066');
  assert.equal(campaignDateLabel(1066,1),'1 Jan 1066');
  assert.equal(campaignDateLabel(44,75),'15 Mar 44','44 CE is a leap year');
  assert.equal(campaignDateLabel(-44,74),'15 Mar 44 BCE','the year before 44 BCE is 45 BCE');
});
