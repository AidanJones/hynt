import {activeAt, ceasedAt, activityDates, activityDescription} from './activity.js';
import {element, link, openPanel} from './panel.js';
import {formatYear} from './timeline.js';
import {queryDay,possible,uncertain,temporal,formatDate,yearBounds} from './temporal.js';

export const matchesCapability = (record, capability='all') => !capability || capability==='all' || (record.capabilities||[]).includes(capability);

// A shared specimen is context, never a transmission or an inherited capability.
export function relatedObjectEvidence(data, record) {
  const object=(data.objects||[]).find(o=>o.id===record.object_id);
  return object?{object,records:data.attestations.filter(a=>a.id!==record.id&&a.object_id===object.id)}:null;
}
export const evidenceReviews = (data, packageID) => (data.evidence_reviews||[]).filter(r=>r.package===packageID);

// Navigate evidence arrivals, rather than pretending sparse sources form a continuous diffusion model.
export function evidenceNavigation(data, year, packageID,day=null,capability='all') {
  const daily=Number.isSafeInteger(day);if(daily)year=day;
  const years = [...new Set(data.attestations.filter(a => a.package === packageID && matchesCapability(a,capability)).map(a => daily?temporal(a).earliest:a.date_from))].sort((a,b) => a-b);
  return {first:years[0] ?? null, previous:years.filter(y => y < year).at(-1) ?? null,
    next:years.find(y => y > year) ?? null, total:years.length,
    reached:years.filter(y => y <= year).length,unit:daily?'day':'year'};
}

export function journeyNavigation(data,state) {
  if(state.technologyMode==='active'){
    const records=[...data.attestations,...(state.technologyCoverage==='off'?[]:data.coverage||[])].filter(a=>a.package===state.technologyPackage&&matchesCapability(a,state.technologyCapability));
    const dates=activityDates(records,state),current=Number.isSafeInteger(state.day)?state.day:state.year;
    return {first:dates[0]??null,previous:dates.filter(y=>y<current).at(-1)??null,next:dates.find(y=>y>current)??null,total:dates.length,reached:dates.filter(y=>y<=current).length,unit:Number.isSafeInteger(state.day)?'day':'year'};
  }
  if(state.technologyJourney==='evidence')return evidenceNavigation(data,state.year,state.technologyPackage,state.day,state.technologyCapability);
  const daily=Number.isSafeInteger(state.day),current=daily?state.day:state.year;
  const dates=data.attestations.filter(a=>a.package===state.technologyPackage&&matchesCapability(a,state.technologyCapability)).map(a=>daily?temporal(a).earliest:a.date_from);
  for(const c of data.coverage||[])if(c.package===state.technologyPackage&&matchesCapability(c,state.technologyCapability)&&state.technologyCoverage!=='off'&&(c.basis!=='regional assumption'||state.technologyCoverage==='model'))dates.push(daily?(c.effective_from??yearBounds(c.from_year)[0]):c.from_year);
  const years=[...new Set(dates)].sort((a,b)=>a-b);
  return {first:years[0]??null,previous:years.filter(y=>y<current).at(-1)??null,next:years.find(y=>y>current)??null,total:years.length,reached:years.filter(y=>y<=current).length,unit:daily?'day':'year'};
}

// Evidence accumulates as a historical record; it is never an adoption/ownership map.
export function visibleAttestations(data, year, packageID = 'all', mode = 'cumulative',day=null,capability='all') {
  const tick=queryDay({year,day});
  return data.attestations.filter(a => (packageID === 'all' || a.package === packageID)
    && matchesCapability(a,capability) && (mode!=='active'||activeAt(a,tick)) && possible(a,tick) && (mode !== 'window' || tick < temporal(a).latest_exclusive));
}
export function visibleTransmissions(data, attestations, year,day=null) {
  const ids = new Set(attestations.map(a => a.id));
  const byID = new Map(data.attestations.map(a => [a.id, a]));
  return data.transmissions.filter(t => ids.has(t.origin) && ids.has(t.destination)
    && !uncertain(byID.get(t.destination),queryDay({year,day})));
}
const drawings = {
  mathematics: '<path d="M5 5h14M5 19h14M7 5l7 7-7 7m10-9h4m-2-2v4"/>',
  farming: '<path d="M12 21V5m0 6C5 11 5 6 5 6s7 0 7 5Zm0 5c7 0 7-5 7-5s-7 0-7 5Zm0-10c5 0 5-4 5-4s-5 0-5 4Z"/>',
  iron: '<path d="m5 21 9-12m-4-5 4-2 7 6-4 4-7-6Z"/>',
  algebra: '<path d="m4 9 8 10m0-10L4 19m12-13c0-4 6-4 6 0 0 2-6 5-6 7h6"/>',
  printing: '<path d="M5 3h14v5H5Zm0 13h14v6H5ZM5 18H2V9h20v9h-3M6 12h1m2 7h6"/>',
  writing: '<path d="m4 18 1-5L16 2l5 5-11 11-6 1Zm2-5 4 4M3 22h18"/>',
  paper: '<path d="M5 2h10l5 5v15H5Zm10 0v6h5M8 12h9M8 16h9"/>',
};
export function icon(packageID) {
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  svg.setAttribute('viewBox', '0 0 24 24'); svg.setAttribute('aria-hidden', 'true');
  svg.innerHTML = drawings[packageID] || drawings.printing;
  return svg;
}

export class TechnologyLayer {
  constructor(map, data, onSelect, onHide, onReview=()=>{}) {
    this.map = map; this.data = data; this.onSelect = onSelect; this.onHide = onHide; this.markers = [];
    this.onReview=onReview;
    this.packages = new Map(data.packages.map(p => [p.id, p]));
    map.addSource('technology-links', {type:'geojson', data:{type:'FeatureCollection', features:[]}});
    map.addLayer({id:'technology-links', type:'line', source:'technology-links', paint:{'line-color':['get','colour'], 'line-width':2.5, 'line-dasharray':[3,2], 'line-opacity':0.85}});
    for (const p of data.packages) {
      const option = element('option', p.name); option.value = p.id;
      document.querySelector('#technology-package').append(option);
    }
  }
  update(state) {
    this.state = state;
    const definitions=this.data.capability_definitions?.[state.technologyPackage]||[];
    const select=document.querySelector('#technology-capability');
    if(select.dataset.package!==state.technologyPackage){select.replaceChildren(element('option','All components'));select.options[0].value='all';const groups=new Map();for(const c of definitions){const o=element('option',c.name);o.value=c.id;if(c.group){if(!groups.has(c.group)){const g=element('optgroup');g.label=c.group;groups.set(c.group,g);select.append(g);}groups.get(c.group).append(o);}else select.append(o);}select.dataset.package=state.technologyPackage;}
    if(state.technologyCapability!=='all'&&!definitions.some(c=>c.id===state.technologyCapability))state.technologyCapability='all';
    select.value=state.technologyCapability||'all';
    document.querySelector('#technology-journey').value=state.technologyJourney||'milestones';
    const navigation = journeyNavigation(this.data,state);
    const dateKind=state.technologyMode==='active'?'activity':state.technologyJourney==='evidence'?'evidence':'milestone';
    document.querySelector('#technology-navigation').setAttribute('aria-label',`Technology ${dateKind} dates`);
    for(const id of ['first','previous','next'])document.querySelector(`#technology-${id}`).textContent=`${id[0].toUpperCase()+id.slice(1)} ${dateKind} date`;
    document.querySelector('#technology-navigation').hidden = !state.technology || !navigation.total;
    for (const [id,target] of [['first',navigation.first],['previous',navigation.previous],['next',navigation.next]]) {
      document.querySelector(`#technology-${id}`).disabled = target === null || target === (navigation.unit==='day'?state.day:state.year);
    }
    const packageName = this.packages.get(state.technologyPackage)?.name || '';
    const coverage=(this.data.coverage||[]).filter(c=>c.package===state.technologyPackage&&matchesCapability(c,state.technologyCapability));
    const latestActivity=Math.max(...coverage.filter(c=>c.activity).map(c=>c.activity.through_year),...this.data.attestations.filter(a=>a.package===state.technologyPackage&&matchesCapability(a,state.technologyCapability)&&a.activity).map(a=>a.activity.through_year));
    const hasModern=coverage.some(c=>c.scope.kind==='world-land')||Number.isFinite(latestActivity);
    document.querySelector('#technology-navigation').hidden=!state.technology||(!navigation.total&&!hasModern);
    document.querySelector('#technology-modern').textContent=Number.isFinite(latestActivity)?`Latest documented activity · ${latestActivity}`:'Modern coverage · 2026';
    document.querySelector('#technology-modern').dataset.activityYear=Number.isFinite(latestActivity)?String(latestActivity):'';
    document.querySelector('#technology-modern').hidden=!hasModern;
    const regionalButton=document.querySelector('#technology-coverage-next');
    regionalButton.hidden=state.technologyJourney!=='evidence'||!coverage.some(c=>c.scope.kind==='geometry');
    regionalButton.disabled=!coverage.some(c=>c.from_year>state.year);
    const modernActive=hasModern&&state.technologyMode!=='active'&&state.technologyCoverage==='model'&&coverage.some(c=>c.scope.kind==='world-land'&&state.year>=c.from_year&&state.year<=c.through_year);
    document.querySelector('#technology-progress').textContent = `${packageName} · ${navigation.reached}/${navigation.total} selected ${dateKind} dates${navigation.next === null ? ' · latest selected date reached; this does not mark completed spread' : ` · next ${navigation.unit==='day'?formatDate(navigation.next,state.calendar):formatYear(navigation.next)}`}${hasModern?Number.isFinite(latestActivity)?` · Latest documented activity: ${latestActivity}`:modernActive?' · Modern availability assumption shown in blue':' · Modern coverage available separately':''}`;
    if(state.technologyMode==='active'&&!navigation.total)document.querySelector('#technology-progress').textContent=`${packageName} · No source-bounded activity in this selection. Modern availability, where offered, is a separate view.`;
    const active = state.technology ? visibleAttestations(this.data, state.year, state.technologyPackage, state.technologyMode,state.day,state.technologyCapability) : [];
    const former=state.technology&&state.technologyMode==='active'?this.data.attestations.filter(a=>(state.technologyPackage==='all'||a.package===state.technologyPackage)&&matchesCapability(a,state.technologyCapability)&&ceasedAt(a,queryDay(state))):[];
    const key = JSON.stringify([former.map(a=>a.id),state.technology,state.technologyPackage,state.technologyMode,state.technologyCapability,
      active.map(a=>[a.id,uncertain(a,queryDay(state))]),this.data.attestations.filter(a=>!possible(a,queryDay(state))).map(a=>a.id)]);
    if (key === this.renderKey) return;
    this.renderKey = key;
    this.markers.forEach(m => m.remove()); this.markers = [];
    for (const a of [...active,...former]) {
      const p = this.packages.get(a.package), button = element('button', undefined, 'technology-marker');
      button.style.setProperty('--tech-colour', former.includes(a)?'#66736b':p.colour);
      button.classList.toggle('former-activity',former.includes(a));
      button.dataset.attestation = a.id;
      button.classList.toggle('uncertain', uncertain(a,queryDay(state)));
      const title = `${former.includes(a)?'Documented activity ceased: ':''}${p.name}: ${a.name} · ${a.date_label}${uncertain(a,queryDay(state)) ? ' · within date window' : ''}`;
      button.title = title; button.setAttribute('aria-label', title); button.append(icon(a.package));
      if(former.includes(a)){const ended=element('span','×','ceased-mark');ended.setAttribute('aria-hidden','true');button.append(ended);}
      button.onclick = event => {event.stopPropagation(); this.onSelect(a);};
      const marker = new maplibregl.Marker({element:button}).setLngLat(a.coordinates).addTo(this.map);
      this.markers.push(marker);
    }
    const records = new Map(this.data.attestations.map(a => [a.id,a]));
    const edges = visibleTransmissions(this.data, active, state.year,state.day);
    this.map.getSource('technology-links').setData({type:'FeatureCollection', features:edges.map(t => ({
      type:'Feature', properties:{id:t.id, colour:this.packages.get(t.package).colour},
      geometry:{type:'LineString', coordinates:[records.get(t.origin).coordinates, records.get(t.destination).coordinates]},
    }))});
    this.renderTrail(active, state);
  }
  renderTrail(active, state) {
    const list = document.querySelector('#technology-trail'); list.replaceChildren();
    document.querySelector('#technology-explorer').hidden = !state.technology;
    const p = this.packages.get(state.technologyPackage);
    document.querySelector('#technology-summary').textContent = p ? p.description : 'Choose a package to follow its evidence through time. Icons mark selected attestations; lines show cited connections.';
    const components = document.querySelector('#technology-components'); components.replaceChildren();
    const research=(this.data.spread_reference_cases||[]).filter(c=>c.technology===state.technologyPackage);
    const reviews=evidenceReviews(this.data,state.technologyPackage),reviewList=document.querySelector('#technology-evidence-reviews');
    reviewList.hidden=!reviews.length;reviewList.replaceChildren();
    if(reviews.length){reviewList.append(element('summary','Dating and provenance reviews'));for(const r of reviews){const button=element('button',r.title,'technology-stop');button.dataset.review=r.id;button.onclick=()=>this.showReview(r);reviewList.append(button);}}
    document.querySelector('#technology-mechanism-research').hidden=!research.length;
    const researchBody=document.querySelector('#technology-mechanism-cases');researchBody.replaceChildren();
    for(const c of research){researchBody.append(element('p',c.scope),element('p',c.status));for(const r of c.comparisons)researchBody.append(element('p',`${r.mechanism}: ${r.min_km_per_year}–${r.max_km_per_year} km/year`));researchBody.append(element('p',c.limitation),link(c.source.title,c.source.url));}
    const selected=(this.data.capability_definitions?.[p?.id]||[]).find(c=>c.id===state.technologyCapability);
    if(selected)components.append(element('span',selected.name));
    else if (p) for (const component of p.components) components.append(element('span', component));
    const count = document.querySelector('#technology-count');
    count.textContent = `${active.length} records ${state.technologyMode === 'active' ? 'with documented activity at this date; other activity is unknown' : state.technologyMode === 'window' ? 'dated to this year' : 'recorded by this year'}`;
    const all = this.data.attestations.filter(a => (state.technologyPackage === 'all' || a.package === state.technologyPackage)&&matchesCapability(a,state.technologyCapability)).sort((a,b) => a.date_from - b.date_from);
    for (const a of all) {
      const button = element('button', undefined, 'technology-stop');
      button.classList.toggle('future-stop', !possible(a,queryDay(state)));
      button.classList.toggle('current-stop', active.some(record => record.id === a.id));
      button.append(icon(a.package), element('span', a.name), element('small', a.date_label));
      button.onclick = () => this.onSelect(a, true);
      list.append(button);
    }
  }
  showDetails(a, year,day=null) {
    const p = this.packages.get(a.package);
    const panel = openPanel({eyebrow: 'TECHNOLOGY & KNOWLEDGE', title: a.name, onClose: () => this.onHide(), closeLabel: 'Close technology details'});
    const badge = element('div',p.name,'technology-heading'); badge.prepend(icon(a.package)); panel.append(badge);
    panel.append(element('p',`${a.place} · ${a.date_label}`));
    panel.append(element('p',`Source date precision: ${temporal(a).precision}. Calendar/indexing: ${temporal(a).calendar||'Gregorian year envelope'}. Selecting a day does not sharpen this evidence.`));
    panel.append(element('span', !possible(a,queryDay({year,day})) ? 'Not yet within this evidence date' : uncertain(a,queryDay({year,day})) ? 'Within the cited date window' : a.approximate ? 'Evidence at an approximate date' : 'Dated attestation', 'badge'));
    panel.append(element('p',activityDescription(a,{year,day})));
    if(a.activity){
      panel.append(element('h3','Documented activity'),element('p',`${a.activity.from_year}–${a.activity.through_year} · ${a.activity.kind}. ${a.activity.note}`));
    }
    if(a.dating){
      const d=a.dating,section=element('section');section.dataset.evidenceDating=a.id;
      section.append(element('h3','How this evidence was dated'),element('p',`${d.material} · sample ${d.sample} · ${d.lab_id}`),
        element('p',`${d.method}: ${d.uncalibrated_bp} ± ${d.uncalibrated_sd} radiocarbon years BP (uncalibrated).`),
        element('p',`Reported calendar range: ${formatYear(d.calibrated_from_year)}–${formatYear(d.calibrated_to_year)} · ${d.interval_label}.`),element('p',d.calibration_note));
      for(const result of d.comparisons||[]){
        const details=element('details');details.dataset.calibrationComparison=result.id;
        details.append(element('summary','Compare IntCal20 material dates'),element('p',result.label),
          element('p',`Separate ranges below together retain ${(100*result.achieved_probability).toFixed(2)}% of this model's probability. Gaps are not included in that set; their probability is not zero.`));
        const table=element('table',undefined,'technology-review-dates'),head=element('thead'),row=element('tr'),body=element('tbody');
        for(const label of ['Modelled material dates','Probability share']){const th=element('th',label);th.setAttribute('scope','col');row.append(th);}
        head.append(row);
        for(const range of result.ranges){const tr=element('tr');tr.append(element('td',`${formatYear(range.from_year)}–${formatYear(range.to_year)}`),element('td',`${(100*range.probability).toFixed(2)}%`));body.append(tr);}
        table.append(head,body);details.append(table,element('p',result.note));section.append(details);
      }
      panel.append(section);
    }
    panel.append(element('p',a.summary), element('h3','What is evidenced here'));
    const components = element('div',undefined,'technology-components');
    for (const component of a.components) components.append(element('span',component));
    panel.append(components,element('p',a.evidence),element('h3','Reading this marker'),element('p',a.location_note));
    panel.append(element('p','Markers persist as a record of past evidence. They do not establish continuous use, general literacy, or adoption by everyone nearby. No marker means no entry in this small selection.'));
    const related=relatedObjectEvidence(this.data,a);
    if(related){
      panel.append(element('h3','The same object in other technology packages'),element('p',related.object.name),element('p',related.object.summary));
      for(const record of related.records){const jump=element('button',`View ${this.packages.get(record.package).name}: ${record.name} ↗`);jump.dataset.relatedEvidence=record.id;jump.onclick=()=>this.onSelect(record,true);panel.append(jump);}
    }
    for (const t of this.data.transmissions.filter(t => t.origin === a.id || t.destination === a.id)) {
      const other = this.data.attestations.find(record => record.id === (t.origin === a.id ? t.destination : t.origin));
      panel.append(element('h3', t.kind), element('p',t.summary));
      const jump = element('button',`Explore ${other.place} · ${other.date_label} ↗`);
      jump.onclick = () => this.onSelect(other, true); panel.append(jump);
    }
    panel.append(element('h3','Sources & evidence'));
    const sourceIDs = new Set([...a.sources,...(a.activity?.sources||[]), ...this.data.transmissions.filter(t => t.origin === a.id || t.destination === a.id).flatMap(t => t.sources)]);
    for (const id of sourceIDs) {
      const source = this.data.sources[id];
      panel.append(link(source.title,source.url),element('p',source.author),element('p',source.locator));
    }
  }
  showReview(review,notify=true) {
    if(notify)this.onReview(review);
    const panel=openPanel({eyebrow:'EVIDENCE DATING REVIEW',title:review.title,onClose:()=>this.onHide(),closeLabel:'Close evidence review'});
    panel.append(element('span','Research context · excluded from spread map','badge'),element('p','Material ages are not writing dates.'));
    const table=element('table',undefined,'technology-review-dates'),head=element('thead'),heading=element('tr'),body=element('tbody');
    for(const label of ['Assessment','Date range']){const th=element('th',label);th.setAttribute('scope','col');heading.append(th);}
    head.append(heading);
    const roles={material:'bark formation','superseded-material':'superseded bark estimate','modelled-material-phase':'bark-phase model','textual-assessment':'historical text assessment'};
    for(const finding of review.findings){const row=element('tr');row.append(element('td',`${finding.label} · ${roles[finding.role]}`),element('td',`${formatYear(finding.from_year)}–${formatYear(finding.to_year)}`));body.append(row);}
    table.append(head,body);panel.append(table,element('p',review.context),element('p',review.conclusion),element('h3','Sources & evidence'));
    for(const id of review.sources){const source=this.data.sources[id];panel.append(link(source.title,source.url),element('p',source.author),element('p',source.locator));}
  }
}
