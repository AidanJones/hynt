import {element, link} from './panel.js';
import {formatYear} from './timeline.js';
import {SpreadStore} from './spread-store.js';
import {queryDay,possible,uncertain,temporal} from './temporal.js';

// Chunk membership is an index of evidence/model provenance, never a literacy rate.
export function coverageRows(data, technologies, year, packageID, mode='evidence',day=null) {
  const tick=queryDay({year,day});
  const records=new Map(technologies.attestations.filter(a=>a.package===packageID).map(a=>[a.id,a]));
  const direct=new Map(), inferred=new Map(), regional=new Map();
  for(const claim of data.regional||[]) {
    if(mode==='off')continue;
    if(claim.technology!==packageID||tick<claim.effective_from||tick>=claim.valid_to)continue;
    if(claim.basis==='regional assumption'&&mode!=='model')continue;
    const record=technologies.coverage?.find(c=>c.id===claim.coverage_id);if(!record)continue;
    for(const id of claim.cells){if(!regional.has(id))regional.set(id,[]);regional.get(id).push({...claim,record});}
  }
  for(const item of data.direct) {
    if(item.claim?.valid_to!==null&&item.claim?.valid_to!==undefined&&tick>=item.claim.valid_to)continue;
    const a=records.get(item.attestation);
    if(a&&possible(a,tick)) {
      if(!direct.has(item.cell))direct.set(item.cell,[]);
      direct.get(item.cell).push(a);
    }
  }
  if(['polity','model'].includes(mode))for(const item of data.inferred) {
    if(item.valid_to!==null&&item.valid_to!==undefined&&tick>=item.valid_to)continue;
    if(!records.has(item.attestation)||(item.effective_from!==undefined?item.effective_from>tick:item.year>year))continue;
    for(const id of item.cells) {
      if(!inferred.has(id))inferred.set(id,[]);
      inferred.get(id).push(item);
    }
  }
  return data.cells.features.map(cell=>{
    const evidence=(direct.get(cell.id)||[]).sort((a,b)=>temporal(a).earliest-temporal(b).earliest||temporal(a).latest_exclusive-temporal(b).latest_exclusive||a.id.localeCompare(b.id));
    const assumptions=(inferred.get(cell.id)||[]).sort((a,b)=>(a.effective_from??queryDay({year:a.year}))-(b.effective_from??queryDay({year:b.year}))||a.attestation.localeCompare(b.attestation)||a.polity.id.localeCompare(b.polity.id));
    const first=evidence[0], model=assumptions[0];
    const regions=regional.get(cell.id)||[];
    return {cell,evidence,assumptions,first,model,regions,
      status:first?(uncertain(first,tick)?'window':'direct'):regions.length?'regional':model?'inferred':'unknown'};
  });
}

export class TechnologyRegions {
  constructor(map,data,technologies,onEvidence,onSelect,onRoute=()=>{}) {
    this.map=map;this.data=data;this.technologies=technologies;this.onEvidence=onEvidence;this.onSelect=onSelect;
    this.onRoute=onRoute;
    this.limit=24;this.selected=null;
    this.selectedReach=null;
    if(data.schema_version===2){this.store=new SpreadStore(data);map.on('moveend',()=>{if(this.state)this.update(this.state);});}
    map.addSource('technology-regions',{type:'geojson',data:{type:'FeatureCollection',features:[]}});
    map.addSource('technology-reach',{type:'geojson',data:{type:'FeatureCollection',features:[]}});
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
    const enabled=state.technology&&state.technologyCoverage!=='off'&&state.technologyPackage!=='all';
    document.querySelector('#technology-regional-controls').hidden=!enabled;
    document.querySelector('#technology-regional-hint').hidden=!state.technology||state.technologyCoverage==='off'||state.technologyPackage!=='all';
    if(!enabled) {
      if(this.selectedReach)document.querySelector('#details').hidden=true;
      this.map.getSource('technology-reach').setData({type:'FeatureCollection',features:[]});this.reachKey=null;this.selectedReach=null;
      if(this.key!==null){this.map.getSource('technology-regions').setData({type:'FeatureCollection',features:[]});this.key=null;}
      if(this.selected||this.selectedReach)document.querySelector('#details').hidden=true;
      this.selected=null;this.rowsData=null;return;
    }
    const scope=JSON.stringify([state.technologyPackage,state.technologyCoverage]);
    if(this.scope!==scope){
      this.scope=scope;this.key=null;this.rowsData=null;
      this.map.getSource('technology-regions').setData({type:'FeatureCollection',features:[]});
      this.map.getSource('technology-reach').setData({type:'FeatureCollection',features:[]});this.reachKey=null;
      document.querySelector('#technology-region-count').textContent='Loading map-cell evidence…';
      if(this.selected||this.selectedReach)document.querySelector('#details').hidden=true;
    }
    if(this.store) {
      try {
        const b=this.map.getBounds();
        const data=await this.store.frame(state.technologyPackage,[b.getWest(),b.getSouth(),b.getEast(),b.getNorth()]);
        if(request!==this.request)return;
        this.data=data;document.querySelector('#technology-regional-retry').hidden=true;
      } catch(error) {
        if(request!==this.request)return;
        this.map.getSource('technology-regions').setData({type:'FeatureCollection',features:[]});this.key=null;
        this.rowsData=null;
        this.map.getSource('technology-reach').setData({type:'FeatureCollection',features:[]});this.reachKey=null;
        document.querySelector('#technology-region-count').textContent='Map cells could not load. Retry regional evidence.';
        document.querySelector('#technology-regional-retry').hidden=false;return;
      }
    }
    // Most day ticks do not cross an evidence boundary. Reuse the 8k-cell result.
    const tick=queryDay(state);
    this.activeReach=state.technologyCoverage==='model'?(this.data.reach||[]).filter(c=>c.effective_from<=tick&&(c.valid_to===null||tick<c.valid_to)):[];
    const reachKey=JSON.stringify(this.activeReach.map(c=>c.id));
    if(reachKey!==this.reachKey){
      this.reachKey=reachKey;
      this.map.getSource('technology-reach').setData({type:'FeatureCollection',features:this.activeReach.map(c=>({type:'Feature',id:c.id,properties:{id:c.id,basis:c.basis},geometry:c.display_geometry}))});
    }
    if(this.selectedReach&&!this.activeReach.some(c=>c.id===this.selectedReach)){this.selectedReach=null;document.querySelector('#details').hidden=true;}
    const band=JSON.stringify([state.technologyPackage,state.technologyCoverage,reachKey,
      this.technologies.attestations.filter(a=>a.package===state.technologyPackage).map(a=>[possible(a,tick),uncertain(a,tick)]),
      this.data.direct.map(c=>c.claim?.valid_to===null||c.claim?.valid_to===undefined||tick<c.claim.valid_to),
      this.data.inferred.map(c=>[(c.effective_from??0)<=tick,c.valid_to===null||c.valid_to===undefined||tick<c.valid_to]),
      (this.data.regional||[]).map(c=>[c.effective_from<=tick,tick<c.valid_to])]);
    if(this.rowsData===this.data&&this.band===band){if(this.selectedReach)this.showReachDetails(this.selectedReach);else if(this.selected)this.showDetails(this.selected);return;}
    this.rowsData=this.data;this.band=band;
    this.rows=coverageRows(this.data,this.technologies,state.year,state.technologyPackage,state.technologyCoverage,state.day);
    const key=JSON.stringify([state.technologyPackage,state.technologyCoverage,this.rows.map(r=>[!!r.cell.geometry,r.status,r.first?.id,r.model?.attestation,r.evidence.length,r.assumptions.length,r.regions.map(c=>c.id)])]);
    if(key!==this.key) {
      this.key=key;
      this.map.getSource('technology-regions').setData({type:'FeatureCollection',features:this.rows.filter(r=>r.cell.geometry).map(r=>({...r.cell,properties:{...r.cell.properties,status:r.status}}))});
      this.renderList();
    }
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
    const counts={direct:0,window:0,regional:0,inferred:0,unknown:0};this.rows.forEach(r=>counts[r.status]++);
    document.querySelector('#technology-region-count').textContent=`${counts.direct+counts.window} evidence map cells · ${counts.regional} regional coverage · ${counts.inferred} inferred only · ${counts.unknown} without coverage in this selection${this.activeReach?.length?` · ${this.activeReach.length} possible-reach footprints`:''}`;
    const reaches=document.querySelector('#technology-reach-list');reaches.replaceChildren();
    for(const c of this.activeReach||[]){const a=this.technologies.attestations.find(a=>a.id===c.evidence),button=element('button',`${c.trade_route?'Trade network':c.basis==='local reach scenario'?'Nearby reach':'Possible corridor'} · ${a.name}`,'technology-region-stop');button.dataset.reach=c.id;button.onclick=()=>{this.onSelect();this.showReachDetails(c.id);};reaches.append(button);}
    for(const row of rows.slice(0,this.limit)) {
      const button=element('button',undefined,'technology-region-stop');button.dataset.cell=row.cell.id;
      const label=row.first?`Earliest selected evidence: ${row.first.date_label}`:row.regions.length?row.regions[0].record.date_label:row.model?`Modelled from ${formatYear(this.technologies.attestations.find(a=>a.id===row.model.attestation).date_to)}`:'No evidence entered by this date';
      button.append(element('span',row.cell.properties.name),element('small',label));
      button.onclick=()=>{
        this.onSelect();this.showDetails(row.cell.id);
        const [w,s,e,n]=row.cell.properties.bounds;
        this.map.fitBounds([[w,s],[e,n]],{padding:innerWidth>650?{left:330,right:350,top:120,bottom:250}:45,maxZoom:5,duration:0});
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
    const panel=document.querySelector('#details');panel.replaceChildren();panel.hidden=false;
    const close=element('button','×','close');close.setAttribute('aria-label','Close regional technology details');
    close.onclick=()=>{this.selected=null;panel.hidden=true;};
    const p=this.technologies.packages.find(p=>p.id===this.state.technologyPackage);
    panel.append(close,element('div','REGIONAL TECHNOLOGY COVERAGE','eyebrow'),element('h2',row.cell.properties.name),element('p',p.name));
    if(!row.regions.length)panel.append(element('p',`Hierarchical S2 map cell, clipped to present-day land for display (${this.data.grid?.version||'legacy grid'}). A cell containing evidence is not a claim of uniform use. Earliest means earliest in this researched selection. Source points and polity geometry are preserved; map outlines are approximate.`));
    for(const c of row.regions) {
      const r=c.record;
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
    panel.append(element('h3','Research this chunk'),element('p','Search results are research leads. Check dates, object provenance and whether the claim concerns use, manufacture or invention before adding evidence. A modelled chunk can still benefit from direct research.'));
    const terms=`${p.name} earliest evidence ${row.cell.properties.region}`;
    panel.append(link('Search Wikipedia',`https://en.wikipedia.org/w/index.php?search=${encodeURIComponent(terms)}`),link('Search the web',`https://www.google.com/search?q=${encodeURIComponent(terms)}`));
  }
  showReachDetails(id) {
    const claim=this.activeReach?.find(c=>c.id===id);if(!claim)return;
    this.selectedReach=id;this.selected=null;
    const a=this.technologies.attestations.find(a=>a.id===claim.evidence),panel=document.querySelector('#details');
    panel.replaceChildren();panel.hidden=false;
    const close=element('button','×','close');close.setAttribute('aria-label','Close spread hypothesis');close.onclick=()=>{this.clear();panel.hidden=true;};
    panel.append(close,element('div','MODELLED TECHNOLOGY REACH','eyebrow'),element('h2',claim.trade_route?'Possible reach through a trade network':claim.basis==='local reach scenario'?'Possible nearby reach':'Possible transmission corridor'),element('span','Exploratory hypothesis · not a new find','badge'),element('p',claim.trade_route?'A cited trade network provides a possible channel. Intermediate technology presence and arrival dates remain hypotheses.':claim.basis==='local reach scenario'?'Illustrative 100 km reach around a source. This is not a terrain-aware boundary.':'A hypothetical corridor between relocation endpoints. Possible exposure does not establish local adoption.'));
    panel.append(element('h3','Evidence behind this area'));
    for(const evidenceID of [claim.origin_evidence,claim.evidence].filter(Boolean)) {
      const record=this.technologies.attestations.find(r=>r.id===evidenceID);
      panel.append(element('p',`${record.name} · ${record.place} · ${record.date_label}`));
      const button=element('button',`Read evidence: ${record.name} ↗`);button.onclick=()=>{this.clear();this.onEvidence(record);};panel.append(button);
    }
    if(claim.transmission){const edge=this.technologies.transmissions.find(t=>t.id===claim.transmission);panel.append(element('p',edge.summary));}
    if(claim.trade_route){const button=element('button','Explore this trade route’s history ↗');button.onclick=()=>this.onRoute(claim.trade_route);panel.append(button);}
    panel.append(element('h3','How this area was modelled'),element('p',claim.assumption));
    panel.append(element('p',`Model: ${claim.method}; distance parameter: ${claim.radius_km} km. Shown only after the seed’s latest date (or the destination’s latest date for a corridor). No inferred area seeds further spread. These models are not calibrated probabilities and do not account for valley connectivity.`));
    panel.append(element('h3','Original references'));
    for(const sid of claim.sources){const source=this.technologies.sources[sid];panel.append(link(source.title,source.url),element('p',source.author),element('p',source.locator));}
    for(const source of claim.source_refs||[])panel.append(link(source.title,source.url),element('p',source.author),element('p',source.locator));
  }
}
