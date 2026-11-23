import {element,link} from './panel.js';
import {formatYear} from './timeline.js';
import {queryDay,dayNumber} from './temporal.js';

export function routeStatus(route,state) {
  const day=queryDay(state),from=route.time?.from_day??dayNumber(route.from),to=route.time?.to_day??dayNumber(route.to);
  if(day<from)return 'future';if(day>=to)return 'past';
  if((route.closures||[]).some(c=>c.from<=state.year&&state.year<c.to))return 'closure';
  return 'active';
}
export function splitDateline(coordinates) {
  const lines=[[coordinates[0]]];
  for(let i=1;i<coordinates.length;i++){
    const a=coordinates[i-1],b=coordinates[i];
    if(Math.abs(b[0]-a[0])<=180){lines.at(-1).push(b);continue;}
    const adjusted=b[0]+(b[0]<a[0]?360:-360),edge=adjusted>180?180:-180;
    const lat=a[1]+(b[1]-a[1])*(edge-a[0])/(adjusted-a[0]);
    lines.at(-1).push([edge,lat]);lines.push([[-edge,lat],b]);
  }
  return lines.filter(l=>l.length>1);
}
export class TradeRoutes {
  constructor(map,data,onSelect){
    this.map=map;this.data=data;this.onSelect=onSelect;this.selected=null;
    map.addSource('trade-routes',{type:'geojson',data:{type:'FeatureCollection',features:[]}});
    map.addLayer({id:'trade-route-hit',type:'line',source:'trade-routes',paint:{'line-width':16,'line-opacity':0.01}});
    map.addLayer({id:'trade-route-lines',type:'line',source:'trade-routes',paint:{'line-color':['match',['get','kind'],'sea','#347aa0','canal','#356a65','#a55f35'],'line-width':2.5,'line-dasharray':[4,2],'line-opacity':['match',['get','status'],'active',0.9,0.3]}});
    map.on('click','trade-route-hit',e=>{const r=data.routes.find(r=>r.id===e.features[0]?.properties.route);if(r)this.select(r);});
    document.querySelector('#trade-search').oninput=()=>this.renderList();
  }
  update(state){
    this.state=state;const features=[];
    const routes=state.trade?this.data.routes.filter(r=>(state.tradeKind==='all'||r.kind===state.tradeKind)&&(state.tradeRoute==='all'||r.id===state.tradeRoute)):[];
    this.visibleCount=routes.filter(r=>state.tradeMode==='history'||routeStatus(r,state)==='active').length;
    for(const r of routes){const status=routeStatus(r,state);if(state.tradeMode!=='history'&&status!=='active')continue;
      for(const segment of r.segments)for(const line of splitDateline(segment.coordinates))features.push({type:'Feature',properties:{route:r.id,kind:r.kind,status,name:r.name},geometry:{type:'LineString',coordinates:line}});
    }
    const key=JSON.stringify([state.trade,state.tradeMode,state.tradeKind,state.tradeRoute,routes.map(r=>[r.id,routeStatus(r,state)])]);
    if(key!==this.key){this.key=key;this.map.getSource('trade-routes').setData({type:'FeatureCollection',features});this.renderList();}
    const active=this.data.routes.filter(r=>routeStatus(r,state)==='active').length;
    document.querySelector('#trade-count').textContent=`${active} catalogue phases in this date envelope · ${this.data.routes.length} phases researched. ${state.tradeMode==='history'?'All periods shown together; muted lines are not active now.':'Map shows the selected time window.'} Not an exhaustive world inventory.`;
    if(this.selected&&!state.trade){this.clear();document.querySelector('#details').hidden=true;}
    else if(this.selected)this.showDetails(this.selected);
  }
  renderList(){
    if(!this.state)return;const query=document.querySelector('#trade-search').value.trim().toLowerCase(),host=document.querySelector('#trade-list');host.replaceChildren();
    const rows=this.data.routes.filter(r=>(this.state.tradeKind==='all'||r.kind===this.state.tradeKind)&&`${r.name} ${r.goods.join(' ')} ${r.segments.flatMap(s=>s.places).join(' ')}`.toLowerCase().includes(query)).sort((a,b)=>a.from-b.from||a.name.localeCompare(b.name));
    for(const r of rows){const button=element('button',`${r.name} · ${r.date_label} · ${routeStatus(r,this.state)}`,'technology-region-stop');button.dataset.trade=r.id;button.onclick=()=>this.select(r,true);host.append(button);}
    if(!rows.length)host.append(element('p','No routes match this search.'));
  }
  select(route,jump=false){this.onSelect(route,jump);this.selected=route;this.showDetails(route);}
  clear(){this.selected=null;}
  showDetails(route){
    const panel=document.querySelector('#details');panel.replaceChildren();panel.hidden=false;
    const close=element('button','×','close');close.setAttribute('aria-label','Close trade route details');close.onclick=()=>{this.clear();panel.hidden=true;};
    panel.append(close,element('div','HISTORICAL TRADE NETWORK','eyebrow'),element('h2',route.name),element('p',route.date_label),element('span',`${routeStatus(route,this.state)} · ${route.kind} · schematic geography`,'badge'),element('p',route.summary));
    panel.append(element('h3','Period and changes'),element('p',route.period_note));
    for(const c of route.closures||[])panel.append(element('p',c.note));
    panel.append(element('h3','Goods and exchanges'),element('p',route.goods.join(' · ')),element('h3','Selected connections'));
    for(const s of route.segments)panel.append(element('p',`${s.name}: ${s.places.join(' → ')}`));
    panel.append(element('p','Lines connect selected places or sea control points schematically. They do not establish exact paths, simultaneous traffic, named stops at every vertex or the presence of every technology. Broad network envelopes are not day-by-day operating histories.'));
    panel.append(element('h3','Sources'));
    for(const id of route.sources){const s=this.data.sources[id];panel.append(link(s.title,s.url),element('p',s.author),element('p',s.locator));}
  }
}
