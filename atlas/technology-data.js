import {loadCompressed} from './spread-store.js';

export async function hydrateTechnologyData(data, load=loadCompressed) {
  const refs=[data.regional_snapshot,data.production_snapshot].filter(Boolean);
  if(!refs.length)return data;
  const snapshots=await Promise.all(refs.map(load));
  for(let i=0;i<refs.length;i++)if(!Array.isArray(snapshots[i].coverage)||snapshots[i].coverage.length!==refs[i].records)throw Error('Incomplete coverage snapshot');
  const coverage=[...data.coverage,...snapshots.flatMap(s=>s.coverage)];
  if(new Set(coverage.map(c=>c.id)).size!==coverage.length)throw Error('Duplicate production coverage');
  return {...data,coverage};
}
