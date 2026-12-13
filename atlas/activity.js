import {queryDay, yearBounds} from './temporal.js';

export function activeAt(record, tick) {
  const activity=record?.activity;
  return !!activity && activity.effective_from<=tick && tick<activity.valid_to;
}

export const ceasedAt = (record, tick) => record?.activity?.end_reason==='ceased' && tick>=record.activity.valid_to;

export function activityDates(records, state) {
  const daily=Number.isSafeInteger(state.day), dates=[];
  for(const record of records)if(record.activity){
    const a=record.activity;
    dates.push(daily?a.effective_from:a.from_year);
    // An inclusive end in the middle of a year matters in that same year;
    // year-end snapshots expire in the following civil year.
    const endYear=a.through_year===-1?1:a.through_year+1;
    dates.push(daily?a.valid_to:a.valid_to<yearBounds(a.through_year)[1]?a.through_year:endYear);
  }
  return [...new Set(dates)].filter(x=>daily?x<yearBounds(2026)[1]:x<=2026).sort((a,b)=>a-b);
}

export function activityDescription(record, state) {
  if(!record.activity)return 'No dated activity interval is supplied. Historical evidence does not establish current production or use.';
  const a=record.activity;
  return `${activeAt(record,queryDay(state))?'Within':'Outside'} the documented ${a.kind==='snapshot'?'reporting period':'activity interval'}. ${a.note}`;
}
