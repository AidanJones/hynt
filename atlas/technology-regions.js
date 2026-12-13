import {activeAt, activityDescription} from './activity.js';
import {cameraControls} from './camera.js';
import {element, link, openPanel} from './panel.js';
import {matchesCapability} from './technology.js';
import {formatYear} from './timeline.js';
import {SpreadStore} from './spread-store.js';
import {queryDay,possible,uncertain,temporal,dateParts} from './temporal.js';
import {mapPadding} from './layout.js';

/**
 * Should the regional-evidence panel be shown?
 *
 * The regional map only means anything once a single technology package has
 * been chosen.
 */
export function regionalControlsVisible(state) {
  return !!state.technology && state.technologyCoverage !== 'off' && state.technologyPackage !== 'all';
}

/**
 * Should the "choose one package" hint be shown?
 *
 * The hint is the opposite case: the technology layer is on, but no single
 * package has been chosen yet.
 */
export function regionalHintVisible(state) {
  return !!state.technology && state.technologyCoverage !== 'off' && state.technologyPackage === 'all';
}

/**
 * The one owner of the regional-evidence controls.
 *
 * `app.js` used to write the same four elements the layer wrote, so whichever
 * module ran last won and the panel could flicker between "Loading regional
 * evidence…" and the real count. This object owns them: the app decides
 * whether to construct it and never touches the elements itself.
 */
export class RegionalStatus {
  constructor(doc = document, onRetry = () => {}) {
    this.controls = doc.querySelector('#technology-regional-controls');
    this.hint = doc.querySelector('#technology-regional-hint');
    this.retry = doc.querySelector('#technology-regional-retry');
    this.count = doc.querySelector('#technology-region-count');
    this.retry.onclick = onRetry;
  }
  /** Show the regional panel and the hint according to the current state. */
  sync(state) {
    this.controls.hidden = !regionalControlsVisible(state);
    this.hint.hidden = !regionalHintVisible(state);
  }
  loading(message) { this.count.textContent = message; this.retry.hidden = true; }
  ready(message) { if (message !== undefined) this.count.textContent = message; this.retry.hidden = true; }
  failed(message) { this.count.textContent = message; this.retry.hidden = false; }
  setCount(message) { this.count.textContent = message; }
}

/**
 * A constant-time key for "has anything that feeds the regional rows changed?".
 *
 * The rows and the reach set are rebuilt from the package, the coverage mode,
 * the day on screen and the loaded cell data. Those four inputs decide the
 * result, so the key can name them directly. The previous key stringified
 * every cell on every year change, which cost more than the rebuild it was
 * meant to avoid.
 */
export function bandSignature({package: packageID, coverage, tick, revision}) {
  return `${packageID}|${coverage}|${tick}|${revision}`;
}

/** Do two lists of cells name the same cells, in the same order? */
export function sameCellIds(a, b) {
  if (!a || !b || a.length !== b.length) return false;
  for (let i = 0; i < a.length; i++) if (a[i].id !== b[i].id) return false;
  return true;
}

/**
 * Do two sets of coverage rows put the same thing on the map?
 *
 * This compares the fields that decide the rendered cells, without building a
 * string out of thousands of rows to find out whether anything moved.
 */
export function rowsEqual(a, b) {
  if (!a || !b || a.length !== b.length) return false;
  for (let i = 0; i < a.length; i++) {
    const x = a[i], y = b[i];
    if (!!x.cell.geometry !== !!y.cell.geometry) return false;
    if (x.status !== y.status) return false;
    if ((x.first?.id ?? null) !== (y.first?.id ?? null)) return false;
    if ((x.model?.attestation ?? null) !== (y.model?.attestation ?? null)) return false;
    if (x.evidence.length !== y.evidence.length) return false;
    if (x.assumptions.length !== y.assumptions.length) return false;
    if (x.regions.length !== y.regions.length) return false;
    for (let j = 0; j < x.regions.length; j++) if (x.regions[j].id !== y.regions[j].id) return false;
    if ((x.diffusion?.length||0) !== (y.diffusion?.length||0)) return false;
    for(let j=0;j<(x.diffusion?.length||0);j++)if(x.diffusion[j].id!==y.diffusion[j].id)return false;
  }
  return true;
}

// Chunk membership is an index of evidence/model provenance, never a literacy rate.
export function coverageRows(data, technologies, year, packageID, mode='evidence',day=null,capability='all',activityMode='cumulative') {
  const tick=queryDay({year,day});
  const records=new Map(technologies.attestations.filter(a=>a.package===packageID&&matchesCapability(a,capability)).map(a=>[a.id,a]));
  const direct=new Map(), inferred=new Map(), regional=new Map(),diffused=new Map();
  const countryReports=new Map();
  for(const claim of data.regional||[]){
    if(claim.technology!==packageID||!matchesCapability(claim,capability)||tick<claim.effective_from||tick>=claim.valid_to)continue;
    const record=technologies.coverage?.find(c=>c.id===claim.coverage_id);
    if(record?.scope.kind!=='modern-country'||(activityMode==='active'&&!activeAt(record,tick)))continue;
    const key=record.scope.code,old=countryReports.get(key);
    if(!old||record.activity.valid_to>old.activity.valid_to)countryReports.set(key,record);
  }

  for(const claim of data.regional||[]) {
    if(mode==='off')continue;
    if(claim.technology!==packageID||!matchesCapability(claim,capability)||tick<claim.effective_from||tick>=claim.valid_to)continue;
    if(claim.basis==='regional assumption'&&mode!=='model')continue;
    const record=technologies.coverage?.find(c=>c.id===claim.coverage_id);if(!record||(activityMode==='active'&&!activeAt(record,tick)))continue;
    if(record.scope.kind==='modern-country'&&countryReports.get(record.scope.code)?.id!==record.id)continue;
    for(const id of claim.cells){if(!regional.has(id))regional.set(id,[]);regional.get(id).push({...claim,record});}
  }
  for(const item of data.direct) {
    if(item.claim?.valid_to!==null&&item.claim?.valid_to!==undefined&&tick>=item.claim.valid_to)continue;
    const a=records.get(item.attestation);
    if(a&&possible(a,tick)&&(activityMode!=='active'||activeAt(a,tick))) {
      if(!direct.has(item.cell))direct.set(item.cell,[]);
      direct.get(item.cell).push(a);
    }
  }
  if(activityMode!=='active'&&['polity','model'].includes(mode))for(const item of data.inferred) {
    if(item.valid_to!==null&&item.valid_to!==undefined&&tick>=item.valid_to)continue;
    if(!records.has(item.attestation)||(item.effective_from!==undefined?item.effective_from>tick:item.year>year))continue;
    for(const id of item.cells) {
      if(!inferred.has(id))inferred.set(id,[]);
      inferred.get(id).push(item);
    }
  }
  if(mode==='model'&&activityMode!=='active')for(const claim of data.diffusion||[]){
    if(claim.technology!==packageID||!matchesCapability(claim,capability)||tick<claim.effective_from||(claim.valid_to!==null&&tick>=claim.valid_to))continue;
    for(const [id,arrival] of claim.arrivals)if(arrival<=tick){
      if(!diffused.has(id))diffused.set(id,[]);
      diffused.get(id).push({...claim,arrival_day:arrival});
    }
  }
  return data.cells.features.map(cell=>{
    const evidence=(direct.get(cell.id)||[]).sort((a,b)=>temporal(a).earliest-temporal(b).earliest||temporal(a).latest_exclusive-temporal(b).latest_exclusive||a.id.localeCompare(b.id));
    const assumptions=(inferred.get(cell.id)||[]).sort((a,b)=>(a.effective_from??queryDay({year:a.year}))-(b.effective_from??queryDay({year:b.year}))||a.attestation.localeCompare(b.attestation)||a.polity.id.localeCompare(b.polity.id));
    const first=evidence[0], model=assumptions[0];
    const regions=(regional.get(cell.id)||[]).sort((a,b)=>(b.record.priority||0)-(a.record.priority||0));
    const diffusion=(diffused.get(cell.id)||[]).sort((a,b)=>a.arrival_day-b.arrival_day||a.id.localeCompare(b.id));
    return {cell,evidence,assumptions,first,model,regions,diffusion,
      status:first?(uncertain(first,tick)?'window':'direct'):regions.length?'regional':model||diffusion.length?'inferred':'unknown'};
  });
}

export class TechnologyRegions {
  constructor(map,data,technologies,onEvidence,onSelect,onRoute=()=>{},status=null,onInspect=()=>{}) {
    this.camera=cameraControls(map);
    this.map=map;this.data=data;this.technologies=technologies;this.onEvidence=onEvidence;this.onSelect=onSelect;
    this.onRoute=onRoute;
    this.onInspect=onInspect;
    this.status=status??new RegionalStatus();
    this.limit=24;this.selected=null;
    this.selectedReach=null;
    this.pushedRows=null;this.pushedReach=null;this.revision=1;
    if(data.schema_version===2){this.store=new SpreadStore(data);map.on('moveend',()=>{if(this.state)this.update(this.state);});}
    map.addSource('technology-regions',{type:'geojson',data:{type:'FeatureCollection',features:[]}});
    map.addSource('technology-reach',{type:'geojson',data:{type:'FeatureCollection',features:[]},attribution:'<a href="https://datamap.gov.wales/layers/geonode:nrw_wfd_river_waterbody_catchments_c2/metadata_detail">© NRW / Crown / OS · OGL</a>'});
    map.addLayer({id:'technology-reach-fill',type:'fill',source:'technology-reach',paint:{'fill-color':['match',['get','basis'],'transmission corridor scenario','#8367a0','trade-network scenario','#6a77aa','#52949a'],'fill-opacity':0.3,'fill-antialias':false}},'polity-line');
    map.addLayer({id:'technology-reach-line',type:'line',source:'technology-reach',paint:{'line-color':['match',['get','basis'],'transmission corridor scenario','#664d84','trade-network scenario','#485786','#37777e'],'line-width':1.5,'line-dasharray':[3,2]}},'polity-line');
    const hatch=new Uint8Array(8*8*4);
    for(let y=0;y<8;y++)for(let x=0;x<8;x++)if((x+y)%8<2)hatch.set([96,66,30,150],(y*8+x)*4);
    map.addImage('technology-inference-hatch',{width:8,height:8,data:hatch});
    map.addLayer({id:'technology-region-fill',type:'fill',source:'technology-regions',paint:{
      'fill-color':['match',['get','status'],'direct','#427b68','window','#79a99b','regional','#5279b5','inferred','#bf9147','#a2aba4'],
      'fill-opacity':['match',['get','status'],'unknown',0,0.58],'fill-antialias':false}},'polity-line');
    map.addLayer({id:'technology-region-inference',type:'fill',source:'technology-regions',filter:['==',['get','status'],'inferred'],paint:{'fill-pattern':'technology-inference-hatch','fill-opacity':0.6}},'polity-line');
    map.addLayer({id:'technology-region-line',type:'line',source:'technology-regions',paint:{
      'line-color':['match',['get','status'],'inferred','#885d27','unknown','#79877d','#315e4f'],
      'line-width':0.8,'line-dasharray':[2,2],
      'line-opacity':['match',['get','status'],'unknown',0,'regional',0,1]}},'polity-line');
    map.moveLayer('technology-reach-fill','polity-line');map.moveLayer('technology-reach-line','polity-line');
    map.on('click','technology-region-fill',event=>{
      if(map.getLayer('trade-route-hit')&&map.queryRenderedFeatures(event.point,{layers:['trade-route-hit']}).length)return;
      const row=this.rows?.find(r=>r.cell.id===event.features[0]?.properties.id);
      if(row&&!(row.status==='unknown'&&this.state.polity)){this.onSelect();this.showDetails(row.cell.id);}
    });
    map.on('click','technology-reach-fill',event=>{
      if(map.getLayer('trade-route-hit')&&map.queryRenderedFeatures(event.point,{layers:['trade-route-hit']}).length)return;
      const claim=this.activeReach?.find(c=>c.id===event.features[0]?.properties.id);
      if(claim){this.onSelect();this.showReachDetails(claim.id);}
    });
    for(const id of ['technology-area','technology-research'])document.querySelector(`#${id}`).addEventListener('input',()=>{this.limit=24;this.renderList();});
    document.querySelector('#technology-more').onclick=()=>{this.limit+=24;this.renderList();};
  }
  async update(state) {
    this.state=state;
    const request=this.request=(this.request||0)+1;
    const enabled=regionalControlsVisible(state);
    this.status.sync(state);
    if(!enabled) {
      if(this.selectedReach)document.querySelector('#details').hidden=true;
      this.map.getSource('technology-reach').setData({type:'FeatureCollection',features:[]});this.pushedReach=null;this.selectedReach=null;
      if(this.pushedRows!==null){this.map.getSource('technology-regions').setData({type:'FeatureCollection',features:[]});this.pushedRows=null;}
      if(this.selected||this.selectedReach)document.querySelector('#details').hidden=true;
      this.selected=null;this.rowsData=null;return;
    }
    const scope=JSON.stringify([state.technologyPackage,state.technologyCoverage,state.technologyCapability,state.technologyInspection,state.technologyMode]);
    for(const id of ['technology-region-fill','technology-region-line','technology-region-inference'])if(this.map.getLayer?.(id))this.map.setLayoutProperty(id,'visibility',state.technologyInspection?'none':'visible');
    if(this.scope!==scope){
      this.scope=scope;this.pushedRows=null;this.rowsData=null;
      this.map.getSource('technology-regions').setData({type:'FeatureCollection',features:[]});
      this.map.getSource('technology-reach').setData({type:'FeatureCollection',features:[]});this.pushedReach=null;
      this.status.loading('Loading map-cell evidence…');
      if(this.selected||this.selectedReach)document.querySelector('#details').hidden=true;
    }
    if(this.store) {
      try {
        const b=this.map.getBounds();
        const data=await this.store.frame(state.technologyPackage,[b.getWest(),b.getSouth(),b.getEast(),b.getNorth()]);
        if(request!==this.request)return;
        // The store hands back the same frame until the window moves; only new
        // data is a new revision.
        if(this.data!==data){this.data=data;this.revision=(this.revision||0)+1;}
        this.status.ready();
      } catch {        if(request!==this.request)return;
        this.map.getSource('technology-regions').setData({type:'FeatureCollection',features:[]});this.pushedRows=null;
        this.rowsData=null;
        this.map.getSource('technology-reach').setData({type:'FeatureCollection',features:[]});this.pushedReach=null;
        this.status.failed('Map cells could not load. Retry regional evidence.');
        return;
      }
    }
    // Most day ticks do not cross an evidence boundary. Reuse the 8k-cell result.
    const tick=queryDay(state);
    this.activeReach=state.technologyCoverage==='model'&&state.technologyMode!=='active'?(this.data.reach||[]).filter(c=>matchesCapability(c,state.technologyCapability)&&c.effective_from<=tick&&(c.valid_to===null||tick<c.valid_to)):[];
    if(state.technologyInspection){
      const selected=this.activeReach.find(c=>c.id===state.technologyInspection&&c.basis==='catchment contact scenario');
      if(!selected){this.onInspect(null);return;}
      this.activeReach=[selected];
    }
    const reachChanged=!sameCellIds(this.pushedReach,this.activeReach);
    if(reachChanged){
      this.pushedReach=this.activeReach;
      this.map.getSource('technology-reach').setData({type:'FeatureCollection',features:this.activeReach.flatMap(c=>[{type:'Feature',id:c.id,properties:{id:c.id,basis:c.basis},geometry:c.display_geometry},...(c.network_geometry?[{type:'Feature',id:c.id+':river',properties:{id:c.id,basis:c.basis,context:'Present-day rivers; not a historical itinerary'},geometry:c.network_geometry}]:[])])});
    }
    if(this.selectedReach&&!this.activeReach.some(c=>c.id===this.selectedReach)){this.selectedReach=null;document.querySelector('#details').hidden=true;}
    const band=bandSignature({package:state.technologyPackage,coverage:state.technologyCoverage+':'+(state.technologyCapability||'all')+':'+(state.technologyInspection||'')+':'+state.technologyMode,tick,revision:this.revision||0});
    if(this.rowsData===this.data&&this.band===band){if(this.selectedReach)this.showReachDetails(this.selectedReach);else if(this.selected)this.showDetails(this.selected);return;}
    this.rowsData=this.data;this.band=band;
    this.rows=coverageRows(this.data,this.technologies,state.year,state.technologyPackage,state.technologyCoverage,state.day,state.technologyCapability,state.technologyMode);
    const rowsChanged=!rowsEqual(this.pushedRows,this.rows);
    if(rowsChanged) {
      this.pushedRows=this.rows;
      this.map.getSource('technology-regions').setData({type:'FeatureCollection',features:this.rows.filter(r=>r.cell.geometry).map(r=>({...r.cell,properties:{...r.cell.properties,status:r.status}}))});
    }
    if(rowsChanged||reachChanged)this.renderList();
    if(this.selectedReach)this.showReachDetails(this.selectedReach);else if(this.selected)this.showDetails(this.selected);
  }
  renderList() {
    if(!this.rows)return;
    const query=document.querySelector('#technology-area').value.toLocaleLowerCase().trim();
    const filter=document.querySelector('#technology-research').value;
    const rows=this.rows.filter(r=>(!query||`${r.cell.properties.name} ${r.cell.properties.legacy_cell||''}`.toLocaleLowerCase().includes(query))
      &&(filter==='all'||(filter==='direct'?['direct','window'].includes(r.status):r.status===filter)))
      .sort((a,b)=>({direct:0,window:0,regional:1,inferred:2,unknown:3}[a.status]-{direct:0,window:0,regional:1,inferred:2,unknown:3}[b.status])
        ||(a.first?.date_from??a.model?.year??Infinity)-(b.first?.date_from??b.model?.year??Infinity)
        ||a.cell.properties.name.localeCompare(b.cell.properties.name));
    const list=document.querySelector('#technology-region-list');list.replaceChildren();
    document.querySelector('#technology-cell-research').hidden=!!this.state.technologyInspection;
    const counts={direct:0,window:0,regional:0,inferred:0,unknown:0};this.rows.forEach(r=>counts[r.status]++);
    this.status.setCount(`${counts.direct+counts.window} evidence map cells · ${counts.regional} regional coverage · ${counts.inferred} inferred only · ${counts.unknown} without coverage in this selection · ${this.activeReach?.length||0} possible-reach footprints`);
    if(this.state.technologyInspection)this.status.setCount('Local contact view · overview chunks hidden. The selected footprint is a hypothesis; click for its evidence and limits.');
    const reaches=document.querySelector('#technology-reach-list');reaches.replaceChildren();
    for(const c of this.activeReach||[]){const a=this.technologies.attestations.find(a=>a.id===c.evidence),button=element('button',`${c.trade_route?'Trade network':c.basis==='catchment contact scenario'?'Catchment contact':c.basis==='local reach scenario'?'Nearby reach':'Possible corridor'} · ${a.name}`,'technology-region-stop');button.dataset.reach=c.id;button.onclick=()=>{this.onSelect();this.showReachDetails(c.id);};reaches.append(button);}
    for(const row of rows.slice(0,this.limit)) {
      const button=element('button',undefined,'technology-region-stop');button.dataset.cell=row.cell.id;
      const label=row.first?`Earliest selected evidence: ${row.first.date_label}`:row.regions.length?row.regions[0].record.date_label:row.model?`Modelled from ${formatYear(this.technologies.attestations.find(a=>a.id===row.model.attestation).date_to)}`:row.diffusion.length?`Modelled access · source evidence and assumptions available`:'No evidence entered by this date';
      button.append(element('span',row.cell.properties.name),element('small',label));
      button.onclick=()=>{
        this.onSelect();this.showDetails(row.cell.id);
        const [w,s,e,n]=row.cell.properties.bounds;
        this.camera.fitBounds([[w,s],[e,n]],{padding:mapPadding('cell'),maxZoom:5,duration:0});
      };
      list.append(button);
    }
    if(!rows.length)list.append(element('p','No map cells match this filter.'));
    const more=document.querySelector('#technology-more');more.hidden=rows.length<=this.limit;
    more.textContent=`Show more map cells (${Math.min(this.limit,rows.length)} of ${rows.length})`;
  }
  clear() {this.selected=null;this.selectedReach=null;}
  showDetails(id) {
    const row=this.rows.find(r=>r.cell.id===id);if(!row)return;
    this.selected=id;
    this.selectedReach=null;
    const p=this.technologies.packages.find(p=>p.id===this.state.technologyPackage);
    const panel=openPanel({eyebrow:'REGIONAL TECHNOLOGY COVERAGE',title:row.cell.properties.name,onClose:()=>{this.selected=null;},closeLabel:'Close regional technology details'});
    panel.append(element('p',p.name));
    if(!row.regions.length)panel.append(element('p',`Hierarchical S2 map cell, clipped to present-day land for display (${this.data.grid?.version||'legacy grid'}). A cell containing evidence is not a claim of uniform use. Earliest means earliest in this researched selection. Source points and polity geometry are preserved; map outlines are approximate.`));
    for(const c of row.regions) {
      const r=c.record;
      if(r.activity)panel.append(element('p',activityDescription(r,this.state)));
      panel.append(element('h3',r.name),element('span',c.basis==='regional assumption'?'Regional availability assumption':'Sourced regional coverage','badge'),element('p',r.date_label),element('p',r.meaning),element('p',r.summary),element('p',r.assumption));
      panel.append(element('h4','Components covered'),element('p',r.components.join(', ')),element('h4','Sources and scope'));
      for(const sid of r.sources){const s=this.technologies.sources[sid];panel.append(link(s.title,s.url),element('p',s.locator));}
    }
    if(row.first) {
      panel.append(element('h3','Earliest selected evidence in this chunk'),element('p',row.first.date_label));
      if(uncertain(row.first,queryDay(this.state)))panel.append(element('p','The selected date is inside this evidence date window. Polity inference waits until its latest possible day.'));
      for(const a of row.evidence) {
        const button=element('button',`${a.name} · ${a.date_label} ↗`);
        button.onclick=()=>{this.clear();this.onEvidence(a);};panel.append(button);
        for(const sid of a.sources){const source=this.technologies.sources[sid];panel.append(link(source.title,source.url));}
      }
    } else panel.append(element('h3','No direct evidence entered by this year'),element('p','This is a gap in our selection, not evidence that people lacked this technology.'));
    if(row.assumptions.length) {
      panel.append(element('h3','Optional polity assumption'),element('p','The model assigns all land chunks overlapping a polity that contains an evidence anchor at the latest endpoint of its date window. Any overlap can mark a whole chunk, including land outside that polity. Coverage is retained going forward as a hypothesis; it does not prove continued use. Later conquests and inferred chunks do not seed further spread. Overlapping polity candidates are retained, not silently resolved.'));
      for(const model of row.assumptions) {
        const a=this.technologies.attestations.find(a=>a.id===model.attestation);
        panel.append(element('h4',`${model.polity.name} · ${formatYear(a.date_to)}`),element('p',`Seed: ${a.name} · ${a.date_label}. Polity record: ${model.polity.id}. Method: ${model.method||'legacy'}.`));
        const button=element('button','Read the seed evidence & sources ↗');button.onclick=()=>{this.clear();this.onEvidence(a);};panel.append(button);
      }
      panel.append(link('Polity geometry · Cliopatria / Seshat · CC BY 4.0',`https://github.com/Seshat-Global-History-Databank/cliopatria/tree/${this.data.polity_revision}`));
    }
    if(row.diffusion?.length){
      panel.append(element('h3','Evolving inferred access'),element('p','This area is reached by a time-dependent scenario from dated evidence. It is not a new observation, proof of local manufacture, cultivated acreage or production at this date. Only connected land is followed; inferred cells do not become new independent sources.'));
      for(const claim of row.diffusion.slice(0,3)){
        const a=this.technologies.attestations.find(a=>a.id===claim.evidence);
        const profile=this.data.diffusion_rules.profiles[claim.profile];
        panel.append(element('h4',a.name),element('p',`Evidence: ${a.date_label}. Scenario reaches this cell around ${formatYear(dateParts(claim.arrival_day).year)}; this is a model date, not archaeological dating precision.`),element('p',profile.meaning),element('p',`Selected scenario assumptions: ${profile.km_per_year} km/year${profile.after_1500_km_per_year?`, changing to ${profile.after_1500_km_per_year} km/year after 1500 CE`:''}; maximum land-path reach ${profile.max_km} km from this evidence. These are uncalibrated assumptions, not measured historical speeds or probabilities.`));
        panel.append(element('p',`Components: ${claim.capabilities.map(id=>this.technologies.capability_definitions[a.package].find(c=>c.id===id)?.name||id).join(', ')}.`));
        const button=element('button','Read the source evidence & citations ↗');button.onclick=()=>{this.clear();this.onEvidence(a);};panel.append(button);
        for(const sid of claim.sources){const s=this.technologies.sources[sid];panel.append(link(s.title,s.url));}
      }
      if(row.diffusion.length>3)panel.append(element('p',`${row.diffusion.length-3} additional source scenarios overlap this cell. The three earliest model arrivals are shown.`));
      panel.append(element('p',this.data.diffusion_rules.geography.limits));
    }
    panel.append(element('h3','Research this chunk'),element('p','Search results are research leads. Check dates, object provenance and whether the claim concerns use, manufacture or invention before adding evidence. A modelled chunk can still benefit from direct research.'));
    const terms=`${p.name} earliest evidence ${row.cell.properties.region}`;
    panel.append(link('Search Wikipedia',`https://en.wikipedia.org/w/index.php?search=${encodeURIComponent(terms)}`),link('Search the web',`https://www.google.com/search?q=${encodeURIComponent(terms)}`));
  }
  showReachDetails(id) {
    const claim=this.activeReach?.find(c=>c.id===id);if(!claim)return;
    this.selectedReach=id;this.selected=null;
    const panel=openPanel({eyebrow:'MODELLED TECHNOLOGY REACH',title:claim.trade_route?'Possible reach through a trade network':claim.basis==='catchment contact scenario'?'Catchment contact · terrain pilot':claim.basis==='local reach scenario'?'Possible nearby reach':'Possible transmission corridor',onClose:()=>this.clear(),closeLabel:'Close spread hypothesis'});
    panel.append(element('span','Exploratory hypothesis · not a new find','badge'),element('p',claim.mechanism||claim.basis));
    if(claim.basis==='catchment contact scenario'){
      const inspect=element('button',this.state.technologyInspection?'Fit this contact area ↗':'Inspect this contact area ↗');
      inspect.onclick=()=>this.onInspect(claim);panel.append(inspect);
    }
    panel.append(element('h3','Evidence behind this area'));
    for(const evidenceID of [claim.origin_evidence,claim.evidence].filter(Boolean)) {
      const record=this.technologies.attestations.find(r=>r.id===evidenceID);
      panel.append(element('p',`${record.name} · ${record.place} · ${record.date_label}`));
      const button=element('button',`Read evidence: ${record.name} ↗`);button.onclick=()=>{this.clear();this.onEvidence(record);};panel.append(button);
    }
    if(claim.transmission){const edge=this.technologies.transmissions.find(t=>t.id===claim.transmission);panel.append(element('p',edge.summary));}
    if(claim.trade_route){const button=element('button','Explore this trade route’s history ↗');button.onclick=()=>this.onRoute(claim.trade_route);panel.append(button);}
    panel.append(element('h3','How this area was modelled'),element('p',claim.assumption));
    if(claim.network_geometry)panel.append(element('p','Dashed river linework is present-day geographic context, not a historical itinerary or proof of navigability.'));
    if(claim.attribution)panel.append(element('p',claim.attribution));
    panel.append(element('p',`Model: ${claim.method}${claim.radius_km?`; distance parameter: ${claim.radius_km} km`:''}. Shown only after the seed’s latest date (or the destination’s latest date for a corridor). No inferred area seeds further spread. These models are not calibrated probabilities. An open end date retains the historical hypothesis; it does not prove continuous adoption.`));
    const definitions=this.technologies.capability_definitions?.[claim.technology]||[];
    panel.append(element('p',`Components: ${(claim.capabilities||[]).map(id=>definitions.find(d=>d.id===id)?.name||id).join(', ')}.`));
    panel.append(element('h3','Original references'));
    for(const sid of claim.sources){const source=this.technologies.sources[sid];panel.append(link(source.title,source.url),element('p',source.author),element('p',source.locator));}
    for(const source of claim.source_refs||[])panel.append(link(source.title,source.url),element('p',source.author),element('p',source.locator));
  }
}
