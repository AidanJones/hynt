import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {routeStatus,splitDateline} from '../atlas/trade-routes.js';
import {readState,serializeState} from '../atlas/state.js';
import {dayNumber} from '../atlas/temporal.js';
const data=JSON.parse(readFileSync(new URL('../atlas/data/trade-routes.json',import.meta.url)));
test('trade history respects ancient phases, closures and exact canal openings',()=>{
  const route=id=>data.routes.find(r=>r.id===id);
  assert.equal(routeStatus(route('silk-tianshan'),{year:-201}),'future');
  assert.equal(routeStatus(route('silk-tianshan'),{year:800}),'active');
  assert.equal(routeStatus(route('santa-fe'),{year:1881}),'past');
  assert.equal(routeStatus(route('suez'),{year:1970}),'closure');
  assert.equal(routeStatus(route('suez'),{year:1976}),'active');
  assert.equal(routeStatus(route('panama'),{year:1914,day:dayNumber(1914,8,14)}),'future');
  assert.equal(routeStatus(route('panama'),{year:1914,day:dayNumber(1914,8,15)}),'active');
});
test('ocean routes split at the date line and route history round-trips in a link',()=>{
  const route=data.routes.find(r=>r.id==='manila-galleon');
  const lines=splitDateline(route.segments[0].coordinates);
  assert.equal(lines.length,2);assert.ok(lines.every(l=>l.slice(1).every((p,i)=>Math.abs(p[0]-l[i][0])<=180)));
  const state={...readState('#y=800'),trade:true,tradeMode:'history',tradeKind:'land',tradeRoute:'silk-tianshan'};
  assert.deepEqual(readState(serializeState(state)),state);
});
