// Arithmetic day coordinates; no JavaScript Date or timezone-dependent BCE parsing.
export const astronomical = year => {if(!Number.isInteger(year)||year===0)throw Error('No civil year zero');return year<0?year+1:year;};
export const leap = (year,calendar='gregorian') => {const y=astronomical(year);return y%4===0&&(calendar==='julian'||y%100!==0||y%400===0);};
export function dayNumber(year,month=1,day=1,calendar='gregorian') {
  if(!['gregorian','julian'].includes(calendar))throw Error('Unsupported calendar');
  const y=astronomical(year),lengths=[31,leap(year,calendar)?29:28,31,30,31,30,31,31,30,31,30,31];
  if(!Number.isInteger(month)||!Number.isInteger(day)||month<1||month>12||day<1||day>lengths[month-1])throw Error('Invalid date');
  const a=Math.floor((14-month)/12),yy=y+4800-a,mm=month+12*a-3;
  return day+Math.floor((153*mm+2)/5)+365*yy+Math.floor(yy/4)+(calendar==='gregorian'?-Math.floor(yy/100)+Math.floor(yy/400)-32045:-32083)-1721426;
}
export function yearBounds(year,calendar='gregorian'){return [dayNumber(year,1,1,calendar),dayNumber(year===-1?1:year+1,1,1,calendar)];}
export function dateParts(tick,calendar='gregorian') {
  if(!Number.isSafeInteger(tick))throw Error('Invalid day');
  let lo=-1000000,hi=1000000;
  const civil=y=>y<=0?y-1:y;
  while(lo<hi){const mid=Math.ceil((lo+hi)/2);if(dayNumber(civil(mid),1,1,calendar)<=tick)lo=mid;else hi=mid-1;}
  const year=civil(lo);let month=1;
  while(month<12&&dayNumber(year,month+1,1,calendar)<=tick)month++;
  return {year,month,day:tick-dayNumber(year,month,1,calendar)+1};
}
export function parseDate(text,calendar='gregorian') {
  const m=String(text).trim().match(/^(\d{1,6})-(\d{2})-(\d{2})\s*(BCE|BC|CE|AD)?$/i);
  if(!m)return null;
  try{return dayNumber(/^BC/i.test(m[4]||'')?-Number(m[1]):Number(m[1]),Number(m[2]),Number(m[3]),calendar);}catch{return null;}
}
export function formatDate(tick,calendar='gregorian') {
  const p=dateParts(tick,calendar);return `${String(Math.abs(p.year)).padStart(4,'0')}-${String(p.month).padStart(2,'0')}-${String(p.day).padStart(2,'0')} ${p.year<0?'BCE':'CE'}`;
}
export const queryDay = state => Number.isSafeInteger(state.day)?state.day:yearBounds(state.year)[1]-1;
export function temporal(record) {return record.temporal || {earliest:yearBounds(record.date_from??record.year)[0],latest_exclusive:yearBounds(record.date_to??record.year)[1],precision:'year'};}
export const possible = (record,day) => temporal(record).earliest<=day;
export const uncertain = (record,day) => day<temporal(record).latest_exclusive-1;
