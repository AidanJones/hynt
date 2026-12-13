import {activeAt, ceasedAt} from './activity.js';
import {hydrateTechnologyData} from './technology-data.js';
import {bindHelp} from './help.js';
import {cameraControls, renderWorldCopies, wrapLongitude} from './camera.js';
import {bindTimeline, formatYear} from './timeline.js';
import {readState, writeState, writeStateSoon, flushState, cancelState} from './state.js';
import {EraStore, loadJSON, makeLayers, updateFilters,representativeYear} from './layers.js';
import {element, link, showDetails} from './panel.js';
import {TechnologyLayer, visibleAttestations, evidenceNavigation, journeyNavigation, matchesCapability} from './technology.js';
import {TechnologyRegions, RegionalStatus} from './technology-regions.js';
import {EventsLayer,dayOfYear} from './events.js';
import {ReligionLayer} from './religion.js';
import {Ranking} from './ranking.js';
import {BoxFilter,spatialIDs,spatialIDSet} from './spatial.js';
import {activePolityCount, isEntityActive, findActiveFeature} from './polities.js';
import {BritainLayer} from './britain.js';
import {MigrationLayer} from './migrations.js';
import {bpToCivil} from './chronology.js';
import {CultureLayer} from './cultures.js';
import {dateParts,dayNumber} from './temporal.js';
import {TradeRoutes} from './trade-routes.js';
import {clearSelections, hasOpenDetails} from './selection.js';
import {mapPadding, isDesktop, mapCaption} from './layout.js';

const $ = selector => document.querySelector(selector);
let state = readState(), map, store, sources, entities = [], currentChunk = '', collection = null, ready = false, sequence = 0;
let mapCamera;
let selectedID = '', opacity = 0.58;
let technologies, selectedTechnology = null, selectedTechnologyReview = null;
let technologyRegions;
let inspectionReturn=null;
let eventLayer;
let religionLayer;
let ranking;
let boxFilter;
let regionalPromise,rankingPromise;
let britain, selectedBritish = null;
let migrations, selectedMigration = null;
let reviewNotes=[];
let lastCaption='';
let cultureLayer,culturePromise;
let tradeLayer,tradePromise,pendingTrade;
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;
const status = message => {$('#status').textContent = message;};
const timelineHeight = () => $('.timeline').offsetHeight;
// The regional-evidence controls have one owner; the app only decides whether
// to build it.
const regionalStatus = new RegionalStatus(document, () => syncTechnology());
const timeline = bindTimeline((year,day=null,calendar=state.calendar,source='discrete') => {state.year = year;state.day=day;state.calendar=calendar;update({url:source});},() => flushState());
bindHelp({onOpen:()=>timeline.stop(), onStart:()=>$('#technology-tour').click()});
new ResizeObserver(entries=>document.documentElement.style.setProperty('--timeline-height',`${entries[0].borderBoxSize?.[0]?.blockSize||entries[0].target.offsetHeight}px`)).observe($('#year-slider').closest('.timeline'));
timeline.update(state.year,state.day,state.calendar);
$('#polity-toggle').checked = state.polity;
$('#technology-toggle').checked = state.technology;
$('#britain-toggle').checked = state.britain;
$('#migration-toggle').checked=state.migration;

function applyPolityFilters() {
  const year=collection?.features.length?representativeYear(collection,state.year):state.year<store.manifest.minimum_year?store.manifest.minimum_year-1:state.year;
  updateFilters(map,state,opacity,year,spatialIDs(collection,state.bounds));
  boxFilter?.update(state.bounds);
  religionLayer?.update(state,collection);
}

function syncMigrations() {
  $('#migration-toggle').checked=state.migration;$('#migration-story').value=state.migrationStory;
  if(migrations) {
    migrations.update(state);
    if(selectedMigration&&state.migration)migrations.showDetails(selectedMigration);
    else if(selectedMigration){selectedMigration=null;$('#details').hidden=true;}
  }
}
function syncCultures() {
  $('#culture-toggle').checked=state.cultures;$('#culture-explorer').hidden=!state.cultures;
  if(state.cultures&&!cultureLayer&&!culturePromise) {
    $('#culture-count').textContent='Loading selected culture reconstructions…';
    culturePromise=loadJSON('data/cultures.json').then(data=>{
      cultureLayer=new CultureLayer(map,data,(feature,jump)=>{
        resetSelection();state.cultures=true;
        if(jump){state.year=feature.properties.snapshot_year;state.cultureKind=feature.properties.entity;
          const points=feature.geometry.coordinates.flat(feature.geometry.type==='MultiPolygon'?2:1);
          const bounds=points.reduce((b,p)=>b.extend(p),new maplibregl.LngLatBounds());
          mapCamera.fitBounds(bounds,{padding:mapPadding('details'),maxZoom:5,duration:0});}
        update();
      });
      $('#culture-kind').value=state.cultureKind;cultureLayer.update(state);
    }).catch(()=>{culturePromise=null;$('#culture-count').textContent='Culture data could not load. Toggle the layer to retry.';});
  }
  if(cultureLayer){$('#culture-kind').value=state.cultureKind;cultureLayer.update(state);}
}
function selectMigration(record,jump=false) {
  resetSelection();
  selectedMigration=record;
  state.migration=true;state.focus='';$('#clear-focus').hidden=true;
  if(jump) {
    state.year=record.date_from;state.migrationStory=record.id;
    const bounds=record.coordinates.reduce((b,p)=>b.extend(p),new maplibregl.LngLatBounds());
    mapCamera.fitBounds(bounds,{maxZoom:3,padding:mapPadding('details'),duration:reducedMotion?0:650});
  }
  update();migrations.showDetails(record);
}

function syncBritain() {
  $('#britain-toggle').checked = state.britain;
  $('#britain-kind').value = state.britainKind; $('#britain-mode').value = state.britainMode;
  if (britain) {
    britain.update(state);
    if (selectedBritish && state.britain) britain.showDetails(selectedBritish,state.year);
    else if (selectedBritish) {selectedBritish = null; $('#details').hidden = true;}
  }
}
function selectBritish(record,jump = false) {
  resetSelection();
  selectedBritish = record;
  state.britain = true; state.focus = ''; $('#clear-focus').hidden = true;
  if (jump) {
    state.year = record.date_from; state.britainKind = 'all';
    mapCamera.flyTo({center:record.coordinates,zoom:5,duration:reducedMotion ? 0 : 650});
  }
  update(); britain.showDetails(record,state.year);
}

function syncTechnology() {
  $('#technology-activity-hint').hidden=state.technologyMode!=='active';
  if(state.technologyInspection&&(!state.technology||state.technologyCoverage!=='model'||state.technologyPackage==='all'||state.technologyMode==='active')){inspectTechnologyClaim(null);return;}
  const maxZoom=state.technologyInspection?11:7;
  if(map.getMaxZoom()!==maxZoom)map.setMaxZoom(maxZoom);
  $('#technology-inspection-exit').hidden=!state.technologyInspection;
  document.body.dataset.technologyView=state.technology&&state.technologyCoverage==='model'?'model':'evidence';
  $('#technology-toggle').checked = state.technology;
  $('#technology-package').value = state.technologyPackage;
  $('#technology-mode').value = state.technologyMode;
  $('#technology-coverage').value = state.technologyCoverage;
  if (technologies) {
    technologies.update(state);
    if (selectedTechnology && state.technology) technologies.showDetails(selectedTechnology, state.year,state.day);
    else if (selectedTechnology) {selectedTechnology = null; $('#details').hidden = true;}
    if(selectedTechnologyReview){
      if(state.technology&&state.technologyPackage===selectedTechnologyReview.package)technologies.showReview(selectedTechnologyReview,false);
      else{selectedTechnologyReview=null;$('#details').hidden=true;}
    }
    const needsRegions=state.technology&&state.technologyCoverage!=='off'&&state.technologyPackage!=='all';
    regionalStatus.sync(state);
    if(needsRegions&&!technologyRegions&&!regionalPromise) {
      regionalStatus.loading('Loading regional evidence…');
      regionalPromise=loadJSON('data/technology-regions.json').then(data=>{
        technologyRegions=new TechnologyRegions(map,data,technologies.data,selectTechnology,()=>{
          resetSelection();
        },id=>openTradeRoute(id),regionalStatus,inspectTechnologyClaim);technologyRegions.update(state);
      }).catch(()=>{regionalPromise=null;regionalStatus.failed('Regional evidence could not load. Your technology markers are still available.');});
    }
    technologyRegions?.update(state);
  }
}
function inspectTechnologyClaim(claim) {
  if(!claim){
    state.technologyInspection='';
    const camera=inspectionReturn?.camera||[state.camera[0],state.camera[1],Math.min(7,state.camera[2])];
    if(inspectionReturn){Object.assign(state,inspectionReturn.layers);inspectionReturn=null;}
    technologyRegions?.clear();$('#details').hidden=true;
    map.setMaxZoom(7);mapCamera.jumpTo({center:camera.slice(0,2),zoom:camera[2]});update();return;
  }
  if(!state.technologyInspection)inspectionReturn={camera:[...state.camera],layers:Object.fromEntries(['polity','trade','britain','migration','cultures','events','religion','compareReligion','ranking'].map(k=>[k,state[k]]))};
  state.technologyInspection=claim.id;
  for(const key of ['polity','trade','britain','migration','cultures','events','religion','compareReligion','ranking'])state[key]=false;
  technologyRegions.clear();$('#details').hidden=true;
  if(!isDesktop()&&!$('#map-controls').hidden)$('#controls-toggle').click();
  update();
  const bounds=new maplibregl.LngLatBounds();
  const collect=coordinates=>{if(typeof coordinates[0]==='number')bounds.extend(coordinates);else coordinates.forEach(collect);};
  collect(claim.display_geometry.coordinates);
  mapCamera.fitBounds(bounds,{padding:mapPadding('inspection',{timelineHeight:timelineHeight()}),maxZoom:11,duration:0});
  $('#technology-inspection-exit').focus();
}
$('#technology-inspection-exit').onclick=()=>inspectTechnologyClaim(null);
function clearTradeSelection(){pendingTrade=null;tradeLayer?.clear();}

/**
 * The layers that can hold a selection.
 *
 * A new layer is registered here once: the reset and the detail check both
 * read this list, so neither can forget a layer the other knows about.
 */
function selectionLayers() {
  return {trade: tradeLayer, cultures: cultureLayer, religion: religionLayer, events: eventLayer, technologyRegions};
}

/**
 * Clear every selection except the one the caller is about to make.
 *
 * This sequence used to be written out by hand at fifteen call sites, which
 * meant a new layer had to be added in fifteen places and forgetting one left
 * a stale detail panel behind instead of an error.
 *
 * @param {object} options `keep` names the layer that keeps its selection,
 *   `stopTimeline` says whether playback should stop, `clearFocus` says
 *   whether the followed polity should be dropped.
 */
function resetSelection({keep = [], stopTimeline = true, clearFocus = false} = {}) {
  if (stopTimeline) timeline.stop();
  clearSelections(selectionLayers(), {keep});
  if (!keep.includes('trade')) pendingTrade = null;
  selectedID = '';
  selectedBritish = null;
  selectedTechnology = null;
  selectedTechnologyReview = null;
  selectedMigration = null;
  if (clearFocus) {state.focus = ''; $('#clear-focus').hidden = true;}
}

/** Is anything open in the detail panel? */
function detailsAreOpen() {
  return hasOpenDetails({selectedID, selectedTechnology, selectedTechnologyReview, selectedBritish, selectedMigration, ...selectionLayers()});
}
function syncTrade(){
  $('#trade-toggle').checked=state.trade;$('#trade-explorer').hidden=!state.trade;
  $('#trade-mode').value=state.tradeMode;$('#trade-kind').value=state.tradeKind;
  if(state.trade&&!tradeLayer&&!tradePromise){
    $('#trade-count').textContent='Loading sourced trade-route catalogue…';
    tradePromise=loadJSON('data/trade-routes.json').then(data=>{
      tradeLayer=new TradeRoutes(map,data,selectTrade);
      if(state.tradeRoute!=='all'&&!data.routes.some(r=>r.id===state.tradeRoute))state.tradeRoute='all';
      tradeLayer.update(state);
      if(pendingTrade&&state.trade){const r=data.routes.find(r=>r.id===pendingTrade);pendingTrade=null;if(r)tradeLayer.select(r);}
    }).catch(()=>{tradePromise=null;$('#trade-count').textContent='Trade routes could not load. Toggle the layer to retry.';});
  }
  tradeLayer?.update(state);
}
function selectTrade(route,jump=false){
  resetSelection({keep:['trade']});
  state.trade=true;state.tradeRoute=route.id;state.focus='';$('#clear-focus').hidden=true;
  if(jump){state.year=route.from;state.day=null;if(route.start_date){const [y,m,d]=route.start_date.split('-').map(Number);state.day=dayNumber(y,m,d);state.year=dateParts(state.day).year;}
    const points=route.segments.flatMap(s=>s.coordinates),xs=points.map(p=>p[0]);
    if(Math.max(...xs)-Math.min(...xs)>180)mapCamera.jumpTo({center:[180,20],zoom:1});
    else{const bounds=points.reduce((b,p)=>b.extend(p),new maplibregl.LngLatBounds());mapCamera.fitBounds(bounds,{padding:mapPadding('trade',{timelineHeight:timelineHeight()}),maxZoom:5,duration:0});}}
  update();
}
function openTradeRoute(id){state.trade=true;state.tradeRoute=id;state.tradeKind='all';state.tradeMode='history';$('#trade-explorer').open=true;pendingTrade=id;update();if(tradeLayer){pendingTrade=null;const r=tradeLayer.data.routes.find(r=>r.id===id);if(r)tradeLayer.select(r);}}
function syncRanking() {
  if((state.ranking||state.focus)&&!ranking&&!rankingPromise) {
    $('#ranking-list').textContent='Loading territorial extent history…';
    if(state.focus){$('#entity-lifespan').hidden=false;$('#entity-lifespan').textContent='Loading extent history…';}
    rankingPromise=loadJSON('data/influence.json').then(data=>{
      ranking=new Ranking(data,id=>fitEntity(id),year=>{timeline.stop();state.year=year;update();});ranking.update(state);
    }).catch(()=>{rankingPromise=null;$('#ranking-list').textContent='Extent history could not load. Toggle ranking to retry.';});
  }
  $('#ranking-explorer').hidden=!state.ranking;ranking?.update(state);
}
function selectTechnology(record, jump = false) {
  resetSelection();
  selectedTechnology = record;
  state.focus = ''; $('#clear-focus').hidden = true;
  state.technology = true;
  if (jump) {
    state.year = record.date_to;state.day=null; state.technologyPackage = record.package;
    mapCamera.flyTo({center:record.coordinates, zoom:record.place.includes('regional anchor') ? 2.8 : 4,
      offset:[0,Math.min(0,(100-timelineHeight())/2)],
      duration:reducedMotion ? 0 : 650});
  }
  update();
  technologies.showDetails(record, state.year,state.day);
}

function focusEntity(id) {
  state.focus = id; $('#clear-focus').hidden = !id;
  syncRanking();
  applyPolityFilters(); writeState(state);
}
function details(feature, candidates) {
  resetSelection({stopTimeline:false});
  selectedID = feature.properties.id;
  showDetails(feature, sources, focusEntity, candidates, () => {selectedID = '';},reviewNotes,entities);
}
function countActive() {
  const allowed=spatialIDSet(collection,state.bounds);
  const count=activePolityCount(collection?.features,state.year,allowed,state.confidence);
  $('#feature-count').textContent = state.polity ? `${count.toLocaleString()} polities ${state.bounds?'touching window':'recorded'} · ${formatYear(state.year)}` : 'Polity layer hidden';
  const focused = entities.find(e => e.id === state.focus);
  if (!state.polity && state.technology && technologies && state.technologyPackage!=='all') {
    const total=visibleAttestations(technologies.data,state.year,state.technologyPackage,state.technologyMode,state.day,state.technologyCapability).length;
    const label=technologies.packages.get(state.technologyPackage)?.name || 'Technology';
    $('#feature-count').textContent=`${total} selected evidence records`;
    if(state.technologyMode==='active'&&state.technology){
      const tick=state.day??dayNumber(state.year,12,31);
      const matches=a=>(state.technologyPackage==='all'||a.package===state.technologyPackage)&&matchesCapability(a,state.technologyCapability);
      const reports=state.technologyCoverage==='off'?0:technologies.data.coverage.filter(a=>matches(a)&&activeAt(a,tick)).length;
      const ended=technologies.data.attestations.filter(a=>matches(a)&&ceasedAt(a,tick)).length;
      $('#feature-count').textContent=`${total} active observations · ${reports} reporting areas · ${ended} ceased processes`;
      status(`${label} · ${reports} documented reporting areas; other activity is unknown.`);
    }else status(`${label} · ${total} selected records. Blank land means a gap in this selection.`);
  }
  else if(!state.polity&&state.trade&&tradeLayer){
    $('#feature-count').textContent=`${tradeLayer.visibleCount} route phases displayed`;
    status(state.tradeMode==='history'?'Trade history · all catalogue periods; muted routes are inactive at this date.':'Trade-route time envelopes · click a line for its history and sources.');
  }
  else if (state.year < store.manifest.minimum_year) status('Before 3400 BCE: no polity data. Other enabled layers show separate evidence.');
  else if (state.year > store.manifest.coverage_to) status(`No polity data after ${store.manifest.coverage_to}. Borders have not been extrapolated.`);
  else if (!state.polity) status('Polity layer hidden · enable it in map layers.');
  else if (focused) status(`${focused.name} · ${isEntityActive(collection?.features,state.year,focused.id,allowed,state.confidence) ? 'recorded in this year' : collection?.features.some(f=>f.properties.entity===focused.id&&f.properties.from<=state.year&&state.year<f.properties.to)?'filtered out of this view':'no shape recorded in this year'}`);
  else status(count ? `${count} polities recorded · select a shape to see its sources` : 'No polity records for this year.');
  if (selectedID) {
    const current = findActiveFeature(collection?.features,state.year,selectedID,allowed,state.confidence);
    if (!current) {$('#details').hidden = true; selectedID = '';}
  }
}
async function update({url='discrete'}={}) {
  if(state.day!==null&&dateParts(state.day).year!==state.year)state.day=null;
  if(state.day!==null)state.campaignDay=Math.max(1,Math.min(365,state.day-dayNumber(state.year,1,1,'julian')+1));
  timeline.update(state.year,state.day,state.calendar);
  // Continuous interaction writes the address bar about once a second; a
  // discrete action lands immediately.
  if(url==='discrete')writeState(state);else writeStateSoon(state);
  if (!ready) return;
  $('#polity-toggle').checked=state.polity;
  syncCultures();
  syncTrade();
  syncTechnology();
  syncBritain();
  syncMigrations();
  const caption=mapCaption(state);
  if(caption!==lastCaption){$('#map-caption-text').textContent=caption;lastCaption=caption;}
  $('#event-toggle').checked=state.events;$('#event-category').value=state.eventCategory;
  eventLayer?.update(state);
  $('#religion-toggle').checked=state.religion;$('#religion-kind').value=state.religionKind;$('#religion-compare').checked=state.compareReligion;
  $('#ranking-toggle').checked=state.ranking;syncRanking();
  $('#confidence-filter').value=state.confidence;
  applyPolityFilters();
  const chunk = store.chunk(state.year), request = ++sequence;
  if (!chunk) {
    if(!collection||collection.features.length){collection={type:'FeatureCollection',features:[]};map.getSource('polities').setData(collection);}
    currentChunk = '';selectedID = '';
    if (!detailsAreOpen()) $('#details').hidden = true;
    $('#retry').hidden = true; countActive(); return;
  }
  if (chunk.url === currentChunk && collection) {
    countActive();
    store.prefetch(state.year);
    return;
  }
  // Never leave a previous era's polygons visible while another era loads.
  map.getSource('polities').setData({type:'FeatureCollection', features:[]});
  collection = null; currentChunk = ''; selectedID = '';
  if (!detailsAreOpen()) $('#details').hidden = true;
  status(`Loading records for ${formatYear(state.year)}…`); $('#retry').hidden = true;
  try {
    const result = await store.load(chunk);
    if (request !== sequence) return;
    collection = result; currentChunk = chunk.url;
    map.getSource('polities').setData(collection);
    applyPolityFilters(); countActive();
    store.prefetch(state.year);
  } catch (error) {
    if (request !== sequence) return;
    status('Historical data could not load. Check the connection and retry.'); $('#retry').hidden = false;
    console.error(error);
  }
}
function fitEntity(id) {
  resetSelection();
  state.bounds=null;
  const entity = entities.find(e => e.id === id);
  if (!entity) return;
  timeline.stop();
  if (!(entity.from <= state.year && state.year < entity.to)) state.year = entity.from;
  focusEntity(id);
  update().then(() => {
    const feature = collection?.features.find(f => f.properties.entity === id && f.properties.from <= state.year && state.year < f.properties.to);
    if (!feature) return;
    const points = feature.geometry.coordinates.flat(feature.geometry.type === 'MultiPolygon' ? 2 : 1);
    const bounds = points.reduce((b, point) => b.extend(point), new maplibregl.LngLatBounds());
    mapCamera.fitBounds(bounds, {padding: mapPadding('details'), maxZoom:5, duration: reducedMotion ? 0 : 700});
    details(feature);
  });
}

$('#search').addEventListener('input', () => {
  const query = $('#search').value.trim().toLocaleLowerCase();
  const results = $('#search-results'); results.replaceChildren();
  const empty = $('#search-empty'); empty.hidden = true;
  results.hidden = !query;
  $('#search').setAttribute('aria-expanded', String(!!query));
  if (!query) return;
  const exactName = name => name.toLocaleLowerCase().replace(/^\(|\)$/g,'').trim() === query;
  const matches = entities.filter(e => [e.name,...(e.aliases||[])].some(name=>name.toLocaleLowerCase().includes(query)))
    .sort((a,b)=>Number(exactName(b.name))-Number(exactName(a.name))||a.name.localeCompare(b.name)).slice(0, 15);
  const evidenceMatches = britain?.data.records.filter(r => `${r.name} ${r.place}`.toLocaleLowerCase().includes(query)) || [];
  const addOption = (label, onSelect) => {
    const button = element('button', label);
    button.setAttribute('role', 'option');
    button.id = `search-option-${results.children.length}`;
    button.onclick = onSelect;
    results.append(button);
  };
  for (const record of evidenceMatches.slice(0,8)) {
    addOption(`${record.name} · ${record.date_label} · ${record.kind}`, () => {results.hidden = true; $('#search').setAttribute('aria-expanded','false'); $('#search').value = record.name; selectBritish(record,true);});
  }
  for (const entity of matches) {
    addOption(`${entity.name} · ${formatYear(entity.from)}`, () => {results.hidden = true; $('#search').setAttribute('aria-expanded','false'); $('#search').value = entity.name; fitEntity(entity.id);});
  }
  if (!matches.length && !evidenceMatches.length) {
    empty.textContent = 'No matching polity or British evidence in this dataset.';
    empty.hidden = false;
  }
});
$('#search').addEventListener('keydown', event => {
  if (event.key === 'ArrowDown') {event.preventDefault(); $('#search-results button')?.focus();}
  if (event.key === 'Escape') {$('#search-results').hidden = true; $('#search-empty').hidden = true; $('#search').setAttribute('aria-expanded', 'false');}
});
$('#clear-focus').onclick = () => {focusEntity(''); countActive();};
$('#polity-toggle').onchange = event => {state.polity = event.target.checked; update();};
$('#migration-toggle').onchange=event=>{state.migration=event.target.checked;$('#migration-explorer').open=state.migration;update();};
$('#culture-toggle').onchange=e=>{state.cultures=e.target.checked;$('#culture-explorer').open=state.cultures;update();};
$('#culture-kind').onchange=e=>{state.cultureKind=e.target.value;update();};
$('#culture-tour').onclick=()=>{
  if(!ready)return;state.cultures=true;state.cultureKind='all';state.year=-5000;
  resetSelection({clearFocus:true});
  $('#details').hidden=true;
  $('#culture-explorer').open=true;mapCamera.fitBounds([[18,24],[146,65]],{padding:mapPadding('wide'),duration:0});update();
};
$('#migration-story').onchange=event=>{state.migrationStory=event.target.value;selectedMigration=null;$('#details').hidden=true;update();};
$('#migration-tour').onclick=()=>{
  resetSelection({clearFocus:true});
  if(!ready)return;$('#details').hidden=true;
  state.year=bpToCivil(100000);state.migration=true;state.migrationStory='all';
  mapCamera.flyTo({center:[40,15],zoom:1.5,duration:reducedMotion?0:650});update();
};
$('#technology-toggle').onchange = event => {state.technology = event.target.checked; $('#technology-explorer').open = state.technology; update();};
$('#britain-toggle').onchange = event => {state.britain = event.target.checked; $('#britain-explorer').open = state.britain; update();};
$('#britain-kind').onchange = event => {state.britainKind = event.target.value; selectedBritish = null; $('#details').hidden = true; update();};
$('#britain-mode').onchange = event => {state.britainMode = event.target.value; update();};
$('#britain-tour').onclick = () => {
  resetSelection({clearFocus:true});
  if (!ready) return;
  $('#details').hidden = true;
  state.year = -700; state.britain = true; state.britainKind = 'all'; state.britainMode = 'cumulative';
  $('#britain-explorer').open = true;
  mapCamera.fitBounds([[-5.5,51.3],[-2.5,53.6]],{padding:mapPadding('britain'),duration:reducedMotion ? 0 : 650});
  update();
};
$('#technology-package').onchange = event => {
  state.technologyPackage = event.target.value; state.technologyCapability='all'; selectedTechnology = null; state.focus = ''; $('#clear-focus').hidden = true; $('#details').hidden = true; update();
};
$('#technology-capability').onchange=event=>{state.technologyCapability=event.target.value;resetSelection({clearFocus:true});update();};
$('#technology-journey').onchange=event=>{state.technologyJourney=event.target.value;update();};
function technologyDate(target, fit = false,unit='year') {
  if (!ready || !technologies || target === null) return;
  resetSelection({clearFocus:true});
  state.year=unit==='day'?dateParts(target).year:target;state.day=unit==='day'?target:null;state.technology=true;
  update();
  if(fit) {
    const points=technologies.data.attestations.filter(a=>a.package===state.technologyPackage&&matchesCapability(a,state.technologyCapability));
    const bounds=points.reduce((b,a)=>b.extend(a.coordinates),new maplibregl.LngLatBounds());
    mapCamera.fitBounds(bounds,{maxZoom:3,padding:mapPadding('evidence',{timelineHeight:timelineHeight()}),duration:0});
  }
}
function startTechnology() {
  if(!ready || !technologies)return;
  if(!technologies.packages.has(state.technologyPackage))state.technologyPackage='writing';
  clearTradeSelection();state.tradeRoute='all';state.tradeMode='active';state.technologyMode='cumulative';state.technologyCoverage='model';state.bounds=null;
  state.polity=false;state.britain=false;state.migration=false;state.cultures=false;state.events=false;
  state.religion=false;state.compareReligion=false;state.ranking=false;
  $('#technology-explorer').open=true;
  technologyDate(evidenceNavigation(technologies.data,state.year,state.technologyPackage,null,state.technologyCapability).first,true);
  if(!isDesktop() && !$('#map-controls').hidden)$('#controls-toggle').click();
}
$('#technology-tour').onclick=startTechnology;
$('#technology-start').onclick=startTechnology;
for(const button of document.querySelectorAll('[data-technology-example]'))button.onclick=()=>{
  if(!technologies)return;
  state.technologyPackage=button.dataset.technologyExample;state.technologyCapability=button.dataset.capability;state.technologyJourney='milestones';
  startTechnology();
};
function fitTechnologyCoverage(record) {
  if(!isDesktop()&&!$('#map-controls').hidden)$('#controls-toggle').click();
  let bounds=[[-179,-55],[179,80]];
  if(record?.scope.kind==='geometry') {
    const [w,s,e,n]=record.scope.bounds;
    bounds=[[w,s],[e,n]];
  }
  mapCamera.fitBounds(bounds,{maxZoom:3,padding:mapPadding('coverage',{timelineHeight:timelineHeight()}),duration:0});
}
$('#technology-coverage-next').onclick=()=>{
  if(!technologies)return;
  const next=(technologies.data.coverage||[]).filter(c=>c.package===state.technologyPackage&&matchesCapability(c,state.technologyCapability)&&c.from_year>state.year).sort((a,b)=>a.from_year-b.from_year)[0];
  if(!next)return;
  state.technologyCoverage='model';state.polity=false;state.trade=false;
  technologyDate(next.from_year);
  fitTechnologyCoverage(next);
};
$('#technology-modern').onclick=()=>{
  if(!technologies)return;
  state.technologyCoverage='model';state.polity=false;state.trade=false;
  const activityYear=Number($('#technology-modern').dataset.activityYear);
  if(activityYear)state.technologyMode='active';
  else if(state.technologyMode==='active')state.technologyMode='cumulative';
  technologyDate(activityYear||2026);
  fitTechnologyCoverage();
};
for(const direction of ['first','previous','next'])$('#technology-'+direction).onclick=()=>{
  if(technologies){const nav=journeyNavigation(technologies.data,state);technologyDate(nav[direction],false,nav.unit);}
};
$('#technology-fit').onclick = () => {
  if (!technologies) return;
  const points = visibleAttestations(technologies.data,state.year,state.technologyPackage,state.technologyMode,state.day,state.technologyCapability);
  if (!points.length) return;
  const bounds = points.reduce((b,a) => b.extend(a.coordinates),new maplibregl.LngLatBounds());
  mapCamera.fitBounds(bounds,{maxZoom:4, padding: mapPadding('fit',{timelineHeight:timelineHeight(), detailsOpen: !$('#details').hidden}), duration:reducedMotion ? 0 : 650});
};
$('#technology-mode').onchange = event => {state.technologyMode = event.target.value; update();};
$('#technology-coverage').onchange = event => {state.technologyCoverage = event.target.value; update();};
$('#trade-toggle').onchange=e=>{state.trade=e.target.checked;$('#trade-explorer').open=state.trade;update();};
$('#trade-mode').onchange=e=>{state.tradeMode=e.target.value;update();};
$('#trade-kind').onchange=e=>{state.tradeKind=e.target.value;state.tradeRoute='all';clearTradeSelection();$('#details').hidden=true;update();};
$('#trade-show-all').onclick=()=>{state.tradeRoute='all';clearTradeSelection();$('#details').hidden=true;update();};
$('#trade-fit').onclick=()=>mapCamera.fitBounds([[-170,-55],[179,72]],{padding:mapPadding('timeline',{timelineHeight:timelineHeight()}),duration:0});
$('#trade-tour').onclick=()=>{state.year=800;state.day=null;state.trade=true;state.tradeMode='active';state.tradeKind='land';openTradeRoute('silk-tianshan');state.tradeMode='active';update();mapCamera.fitBounds([[60,25],[116,48]],{padding:mapPadding('timeline',{timelineHeight:timelineHeight()}),duration:0});};
$('#trade-entry').onclick=()=>$('#trade-tour').click();
$('#religion-toggle').onchange=e=>{state.religion=e.target.checked;$('#religion-explorer').open=state.religion;update();};
$('#religion-kind').onchange=e=>{state.religionKind=e.target.value;update();};
$('#religion-compare').onchange=e=>{state.compareReligion=e.target.checked;update();};
function religionTour(majority=false) {
  if(!ready)return;resetSelection({clearFocus:true});
  $('#details').hidden=true;
  state.year=majority?2011:750;state.religion=true;state.religionKind=majority?'majority':'official';state.compareReligion=true;state.polity=true;
  state.technologyCoverage='off';$('#religion-explorer').open=true;
  mapCamera.fitBounds(majority?[[65,5],[95,37]]:[[-12,5],[70,55]],{padding:mapPadding('standard'),duration:0});update();
}
$('#religion-tour').onclick=()=>religionTour();$('#religion-majority-tour').onclick=()=>religionTour(true);
$('#ranking-toggle').onchange=e=>{state.ranking=e.target.checked;$('#ranking-explorer').open=state.ranking;update();};
$('#confidence-filter').onchange=e=>{state.confidence=e.target.value;update();};
$('#controls-toggle').onclick=()=>{const controls=$('#map-controls');controls.hidden=!controls.hidden;$('#controls-toggle').textContent=controls.hidden?'Show controls':'Hide controls';$('#controls-toggle').setAttribute('aria-expanded',String(!controls.hidden));};
$('#event-toggle').onchange=e=>{state.events=e.target.checked;$('#event-explorer').open=state.events;update();};
$('#event-category').onchange=e=>{state.eventCategory=e.target.value;update();};
$('#campaign-day').oninput=e=>{timeline.stop();state.campaignDay=Number(e.target.value);if(state.day!==null)state.day=dayNumber(state.year,1,1,'julian')+state.campaignDay-1;update();};
$('#event-tour').onclick=()=>{
  if(!ready)return;resetSelection({clearFocus:true});
  $('#details').hidden=true;
  state.year=1066;state.events=true;state.eventCategory='all';state.campaignDay=365;
  $('#event-explorer').open=true;
  mapCamera.fitBounds([[-2,50],[1,55]],{padding:mapPadding('standard'),duration:0});update();
};
let campaignTimer=null;
$('#campaign-play').onclick=()=>{
  if(campaignTimer){clearInterval(campaignTimer);campaignTimer=null;$('#campaign-play').textContent='Play dated sequence';return;}
  timeline.stop();state.year=1066;state.events=true;state.campaignDay=260;update();$('#campaign-play').textContent='Pause dated sequence';
  campaignTimer=setInterval(()=>{
    if(!state.events||state.year!==1066||state.campaignDay>=290){clearInterval(campaignTimer);campaignTimer=null;$('#campaign-play').textContent='Play dated sequence';return;}
    state.campaignDay++;update();
  },150);
};
$('#opacity').oninput = event => {opacity = Number(event.target.value) / 100; if (ready) applyPolityFilters();};
$('#retry').onclick = () => ready ? update() : location.reload();
$('#region').onchange = event => {
  const regions = {world:[[-170,-55],[179,75]], mediterranean:[[-12,25],[48,50]], britain:[[-12,49],[3,61]], asia:[[95,5],[145,55]], southasia:[[60,0],[100,38]], africa:[[-20,-35],[53,20]], americas:[[-165,-55],[-30,70]]};
  if (map) mapCamera.fitBounds(regions[event.target.value], {padding: mapPadding('wide'), duration:reducedMotion ? 0 : 700});
};
$('#share').onclick = async () => {
  writeState(state);
  try {await navigator.clipboard.writeText(location.href); $('#share').textContent = 'View link copied ✓';}
  catch {$('#share').textContent = 'Copy the URL from the address bar';}
  setTimeout(() => {$('#share').textContent = 'Copy view link ↗';}, 3000);
};
$('#about-button').onclick = () => $('#about').showModal();
$('#close-about').onclick = () => $('#about').close();
window.addEventListener('hashchange', () => {
  const incoming = readState();
  cancelState();
  timeline.stop(); state = incoming; $('#polity-toggle').checked = state.polity;
  if(tradeLayer?.selected&&tradeLayer.selected.id!==state.tradeRoute){tradeLayer.clear();$('#details').hidden=true;}
  $('#technology-explorer').open=state.technology&&state.technologyPackage!=='all';
  if (technologies && state.technologyPackage !== 'all' && !technologies.packages.has(state.technologyPackage)) state.technologyPackage = 'all';
  if(migrations&&state.migrationStory!=='all'&&!migrations.data.records.some(r=>r.id===state.migrationStory))state.migrationStory='all';
  $('#clear-focus').hidden = !state.focus;
  if (map) {const camera=[...state.camera];map.setMaxZoom(state.technologyInspection?11:7);mapCamera.jumpTo({center:camera.slice(0,2), zoom:camera[2]});}
  update();
});

async function init() {
  if (!window.maplibregl?.Map) throw new Error('MapLibre could not load. Check the local viewer assets.');
  const layerCount = document.querySelectorAll('.layer-switcher .layer-row').length;
  $('#layer-count').textContent = `${String(layerCount).padStart(2, '0')} AVAILABLE`;
  const probe = document.createElement('canvas');
  const context = probe.getContext('webgl2');
  if (!context) throw new Error('WebGL 2 is not available in this browser.');
  context.getExtension('WEBGL_lose_context')?.loseContext();
  const [manifest, sourceData, entityData, technologyData, britainData, migrationData, notes, eventData, religionData] = await Promise.all(['manifest', 'sources', 'entities', 'technologies', 'britain', 'migrations', 'review-notes', 'events', 'religion'].map(async file => {const data=await loadJSON(`data/${file}.json`);return file==='technologies'?hydrateTechnologyData(data):data;}));
  reviewNotes=notes;
  sources = sourceData; entities = entityData; store = new EraStore(manifest);
  if (!entities.some(e => e.id === state.focus)) state.focus = '';
  $('#clear-focus').hidden = !state.focus;
  map = new maplibregl.Map({container:'map', center:state.camera.slice(0,2), zoom:state.camera[2], minZoom:0.5, maxZoom:state.technologyInspection?11:7,
    renderWorldCopies:renderWorldCopies(state.camera[2], $('#map').clientWidth), attributionControl:false,
    style:{version:8, sources:{land:{type:'geojson', data:'data/land.geojson'}}, layers:[
      {id:'water', type:'background', paint:{'background-color':'#dce6e4'}},
      {id:'land', type:'fill', source:'land', paint:{'fill-color':'#eeeade'}},
      {id:'coast', type:'line', source:'land', paint:{'line-color':'#c3cbbf','line-width':0.6}},
    ]}});
  map.addControl(new maplibregl.NavigationControl({showCompass:false}), 'top-right');
  map.addControl(new maplibregl.AttributionControl({compact:true, customAttribution:'Cliopatria / Seshat · CC BY 4.0 | Natural Earth · public domain'}));
  mapCamera=cameraControls(map);
  await new Promise((resolve, reject) => {
    map.once('load', resolve);
    map.once('error', event => reject(event.error));
  });
  makeLayers(map);
  technologies = new TechnologyLayer(map, technologyData, selectTechnology, () => {selectedTechnology = null;selectedTechnologyReview = null;}, review => {resetSelection();selectedTechnologyReview=review;});
  britain = new BritainLayer(map,britainData,selectBritish,() => {selectedBritish = null;});
  migrations=new MigrationLayer(map,migrationData,selectMigration,()=>{selectedMigration=null;});
  eventLayer=new EventsLayer(map,eventData,(r,jump)=>{
    resetSelection();
    state.events=true;
    if(jump){state.year=r.year;state.eventCategory='all';state.campaignDay=r.date?dayOfYear(r.date):365;
      const points=r.waypoints?r.waypoints.map(w=>w.coordinates):r.origin?r.coordinates:[r.coordinates];
      const bounds=points.reduce((b,p)=>b.extend(p),new maplibregl.LngLatBounds());
      mapCamera.fitBounds(bounds,{padding:mapPadding('details'),maxZoom:5,duration:0});}
    update();
  });
  $('#event-explorer').open=state.events;
  religionLayer=new ReligionLayer(map,religionData,()=>{
    resetSelection();
  });
  $('#religion-explorer').open=state.religion;
  $('#ranking-explorer').open=state.ranking;
  boxFilter=new BoxFilter(map,bounds=>{state.bounds=bounds;update();});
  if(state.migrationStory!=='all'&&!migrationData.records.some(r=>r.id===state.migrationStory))state.migrationStory='all';
  $('#migration-explorer').open=state.migration;
  $('#culture-explorer').open=state.cultures;
  $('#about').append(element('h3','Selected archaeological cultures'),element('p','Six partial Jōmon, Ubaid and Narva snapshots are available from 10,000 to before 3400 BCE. Snapshot persistence is a display assumption; the cutoff is the import limit, not a culture end date. These reconstructions are separate from polities, languages and ancestry.'));
  const cultureLicence=element('a','Culture source, transformations and GPL-3.0 licence');cultureLicence.href='data/cultures/NOTICE.txt';$('#about').append(cultureLicence);
  $('#technology-explorer').open = state.technology && state.technologyPackage !== 'all';
  $('#britain-explorer').open = state.britain && state.britainKind !== 'all';
  $('#about').append(element('h3','Britain & Wales evidence'),element('p','A small cited selection of monuments, objects, named rulers and community attestations. Dates may refer to construction, object dating or one historical episode; each record explains which. Regional anchors are illustrative, not borders. The compilation is CC0; linked sources retain their own rights.'));
  const note = element('p','Technology markers are a small curated selection of dated evidence for farming, ironworking, algebra, printing, writing, paper and mathematics. Regional and city anchors are approximate. Past evidence persists in the cumulative display; it does not imply continued or universal adoption. Dashed connections have their own citations. The original factual compilation is CC0; linked publications retain their own rights.');
  $('#about').append(element('h3','Technology & knowledge'),note);
  const productionNote=element('p','Annual crop and livestock reports: Food and Agriculture Organization of the United Nations (2025), processed by Our World in Data, CC BY 4.0. Atlas changes: selected species/years, normalized country values, positive-presence intervals and generalized country indices. These derived data retain source attribution; they are not included in the original-summary CC0 dedication.');
  productionNote.append(element('br'),link('FAO statistical database terms','https://www.fao.org/contact-us/terms/db-terms-of-use/'),element('br'),link('Our World in Data source and processing','https://ourworldindata.org/grapher/live-farmed-animals'));
  $('#about').append(element('h3','Crop, livestock and production reports'),productionNote);

  const reviewLink=element('a','Browse source-review flags ↗');reviewLink.href='./review.html';
  $('#about').append(element('h3','Review the historical record'),reviewLink,element('p','Regional technology coverage can optionally include a labelled polity assumption. Events/campaigns and religion proxies are selected sourced records, with their own date and scope limits. Rankings measure mapped territorial extent; overlapping entities are not additive.'));
  if (state.technologyPackage !== 'all' && !technologies.packages.has(state.technologyPackage)) state.technologyPackage = 'all';
  ready = true;
  $('#help-start').disabled=false;
  map.on('moveend', () => {const c = map.getCenter(); state.camera = [wrapLongitude(c.lng), c.lat, map.getZoom()]; writeState(state);});
  map.on('click', 'polity-fill', event => {
    if(state.religion&&!state.compareReligion&&map.queryRenderedFeatures(event.point,{layers:['religion-fill']}).length)return;
    if(state.technology && state.technologyCoverage!=='off' && state.technologyPackage!=='all')return;
    const ids = [...new Set(event.features.map(f => f.properties.id))];
    const candidates = ids.map(id => collection?.features.find(f => f.properties.id === id)).filter(Boolean);
    if (candidates.length) details(candidates[0], candidates);
  });
  map.on('mouseenter','polity-fill',() => {map.getCanvas().style.cursor = 'pointer';});
  map.on('mouseleave','polity-fill',() => {map.getCanvas().style.cursor = '';});
  map.on('click','migration-routes',event=>{const r=migrationData.records.find(r=>r.id===event.features[0]?.properties.id);if(r)selectMigration(r);});
  map.on('click','technology-links',event => {
    const edge = technologyData.transmissions.find(t => t.id === event.features[0]?.properties.id);
    if (edge) selectTechnology(technologyData.attestations.find(a => a.id === edge.destination));
  });
  map.on('error', () => {status('A map resource failed to load. Reload or retry if the map is incomplete.'); $('#retry').hidden = false;});
  await update();
  // Read-only diagnostics for smoke tests and performance measurements.
  window.atlas = {map, get comparisonMap(){return religionLayer.compare;}, get state() {return {...state};}, get features() {return collection?.features || [];}};
}
init().catch(error => {status(error.message.includes('WebGL') ? error.message : 'The atlas could not start. Check local data files and retry.'); $('#retry').hidden = false; console.error(error);});
