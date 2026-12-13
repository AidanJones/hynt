import {parseYear,MIN_YEAR,MAX_YEAR} from './timeline.js';
import {parseDate,dateParts,formatDate,yearBounds} from './temporal.js';
import {validBounds} from './spatial.js';
import {createUrlWriter} from './url-writer.js';
const DEFAULT_CAMERA = [22, 24, 1.8];
const writer = createUrlWriter(state => history.replaceState(null, '', serializeState(state)));
export function readState(hash = location.hash) {
  const params = new URLSearchParams(hash.replace(/^#/, ''));
  const camera = (params.get('c') || '').split(',').map(Number);
  const technologyEnabled=!params.has('l')||params.get('l').split(',').includes('technology');
  const inspection=technologyEnabled&&!['off','evidence','polity'].includes(params.get('tc'))&&/^basin:[a-z-]{1,60}$/.test(params.get('inspect')||'')?params.get('inspect'):'';
  const boundParts=(params.get('box')||'').split(',');
  const bounds=boundParts.every(v=>v.trim()!=='')?boundParts.map(Number):[];
  const validCamera = camera.length === 3 && camera.every(Number.isFinite) && Math.abs(camera[0]) <= 180 && Math.abs(camera[1]) <= 80 && camera[2] >= 0.5 && camera[2] <= (inspection?11:7);
  const calendar=params.get('cal')==='julian'?'julian':'gregorian';
  let day=parseDate(params.get('date'),calendar);
  if(day!==null&&(day<yearBounds(MIN_YEAR)[0]||day>=yearBounds(MAX_YEAR)[1]))day=null;
  return {year: day!==null?dateParts(day).year:parseYear(params.get('y')) ?? 117,day,calendar,
    polity: !params.has('l') || params.get('l').split(',').includes('polity'),
    technology: !params.has('l') || params.get('l').split(',').includes('technology'),
    technologyPackage: /^[a-z-]{1,30}$/.test(params.get('t') || '') ? params.get('t') : params.has('l')?'all':'writing',
    technologyMode: ['window','active'].includes(params.get('tm')) ? params.get('tm') : 'cumulative',
    technologyCapability: /^[a-z-]{1,50}$/.test(params.get('cap')||'')?params.get('cap'):'all',
    technologyJourney: params.get('journey')==='evidence'?'evidence':'milestones',
    technologyInspection: inspection,
    technologyCoverage: ['off','polity','evidence'].includes(params.get('tc')) ? params.get('tc') : 'model',
    trade:!params.has('l')||params.get('l').split(',').includes('trade'),
    tradeMode:params.get('tradeMode')==='history'?'history':'active',
    tradeKind:['land','sea','canal'].includes(params.get('tradeKind'))?params.get('tradeKind'):'all',
    tradeRoute:/^[a-z-]{1,50}$/.test(params.get('route')||'')?params.get('route'):'all',
    events: params.has('l') && params.get('l').split(',').includes('events'),
    religion: params.has('l') && params.get('l').split(',').includes('religion'),
    religionKind: params.get('rk')==='majority'?'majority':'official',
    compareReligion: params.get('compare')==='religion',
    ranking: params.get('rank')==='1',
    bounds: validBounds(bounds)?bounds:null,
    confidence: params.get('confidence')==='unknown'?'unknown':'all',
    eventCategory: ['battle','landing','political','founding','religious','technology','catastrophe'].includes(params.get('ec')) ? params.get('ec') : 'all',
    campaignDay: /^\d{1,3}$/.test(params.get('day')||'') && Number(params.get('day'))>=1 && Number(params.get('day'))<=365 ? Number(params.get('day')) : 365,
    britain: !params.has('l') || params.get('l').split(',').includes('britain'),
    britainKind: ['ruler','site','community','artefact'].includes(params.get('bk')) ? params.get('bk') : 'all',
    britainMode: params.get('bm') === 'window' ? 'window' : 'cumulative',
    migration: params.has('l') && params.get('l').split(',').includes('migration'),
    cultures: params.has('l') && params.get('l').split(',').includes('cultures'),
    cultureKind: ['culture:jomon','culture:ubaid','culture:narva'].includes(params.get('culture'))?params.get('culture'):'all',
    migrationStory: /^[a-z-]{1,60}$/.test(params.get('m') || '') ? params.get('m') : 'all',
    focus: (params.get('f') || '').slice(0, 120),
    camera: validCamera ? camera : [...DEFAULT_CAMERA]};
}
export function serializeState(state) {
  const params = new URLSearchParams({y: state.year, l: [state.polity && 'polity',state.technology && 'technology',state.britain && 'britain',state.migration && 'migration',state.events && 'events',state.religion && 'religion',state.cultures&&'cultures',state.trade&&'trade'].filter(Boolean).join(',')});
  if(state.tradeMode==='history')params.set('tradeMode','history');
  if(state.tradeKind&&state.tradeKind!=='all')params.set('tradeKind',state.tradeKind);
  if(state.tradeRoute&&state.tradeRoute!=='all')params.set('route',state.tradeRoute);
  if(Number.isSafeInteger(state.day))params.set('date',formatDate(state.day,state.calendar));
  if(state.calendar==='julian')params.set('cal','julian');
  if(state.cultureKind&&state.cultureKind!=='all')params.set('culture',state.cultureKind);
  if(state.religionKind==='majority')params.set('rk','majority');
  if(state.compareReligion)params.set('compare','religion');
  if(state.ranking)params.set('rank','1');
  if(state.bounds)params.set('box',state.bounds.join(','));
  if(state.confidence==='unknown')params.set('confidence','unknown');
  if(state.eventCategory&&state.eventCategory!=='all')params.set('ec',state.eventCategory);
  if(state.campaignDay&&state.campaignDay!==365)params.set('day',state.campaignDay);
  if(state.migrationStory && state.migrationStory!=='all')params.set('m',state.migrationStory);
  if (state.britainKind && state.britainKind !== 'all') params.set('bk',state.britainKind);
  if (state.britainMode === 'window') params.set('bm','window');
  if (state.technologyPackage) params.set('t',state.technologyPackage);
  if (['window','active'].includes(state.technologyMode)) params.set('tm',state.technologyMode);
  if (state.technologyCapability && state.technologyCapability!=='all') params.set('cap',state.technologyCapability);
  if (state.technologyJourney==='evidence') params.set('journey','evidence');
  if (state.technologyInspection) params.set('inspect',state.technologyInspection);
  if (state.technologyCoverage) params.set('tc',state.technologyCoverage);
  if (state.focus) params.set('f', state.focus);
  params.set('c', state.camera.map(x => Number(x.toFixed(3))).join(','));
  return '#' + params.toString();
}
export function writeState(state) {
  writer.write(state);
}
/** Write the address bar at most once a second, for continuous interaction. */
export function writeStateSoon(state) {
  writer.schedule(state);
}
/** Write any waiting address bar update now. */
export function flushState() {
  return writer.flush();
}
export function cancelState() {
  writer.cancel();
}
