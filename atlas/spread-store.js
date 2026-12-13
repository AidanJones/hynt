// Static lazy shards: shared geometry, metadata index and sparse package claims.
export async function loadCompressed(part) {
  const response=await fetch(`${part.url}?v=${part.sha256.slice(0,12)}`);
  if(!response.ok)throw Error(`Could not load ${part.url}`);
  const bytes=await response.arrayBuffer();
  if(bytes.byteLength!==part.bytes)throw Error('Incomplete map-cell download');
  const digest=[...new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))].map(x=>x.toString(16).padStart(2,'0')).join('');
  if(digest!==part.sha256)throw Error('Map-cell checksum mismatch');
  return JSON.parse(await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).text());
}
export function intersects(a,b) {return a[0]<=b[2]&&b[0]<=a[2]&&a[1]<=b[3]&&b[1]<=a[3];}
export function materialize(index,metadata,geometry,packageData) {
  const geometries=new Map(geometry.map(f=>[f.id,f.geometry]));
  const direct=[],inferred=[],reach=[],regional=[],diffusion=[];
  const cellIDs=metadata.map(c=>c.id).sort();
  for(const c of packageData.claims) {
    const ids=c.target?packageData.cell_sets[c.target]:[];
    if(c.basis==='direct')for(const id of ids)direct.push({cell:id,attestation:c.evidence,claim:c});
    else if(c.basis==='polity assumption')inferred.push({...c,attestation:c.evidence,cells:ids,year:c.index_year??c.source_year});
    else if(c.coverage_id)regional.push({...c,cells:ids});
    else if(c.basis==='connected spread scenario')diffusion.push({...c,arrivals:c.arrivals.map(([i,offset])=>[cellIDs[i],c.effective_from+offset])});
    else reach.push(c);
  }
  return {schema_version:2,grid:index.grid,polity_revision:index.polity_revision,diffusion_rules:index.diffusion,direct,inferred,reach,regional,diffusion,
    cells:{type:'FeatureCollection',features:metadata.map(p=>({type:'Feature',id:p.id,properties:p,geometry:geometries.get(p.id)||null}))}};
}
export class SpreadStore {
  constructor(index){this.index=index;this.cache=new Map();}
  load(part) {
    if(!this.cache.has(part.url))this.cache.set(part.url,loadCompressed(part).catch(error=>{this.cache.delete(part.url);throw error;}));
    return this.cache.get(part.url);
  }
  async frame(packageID,bounds) {
    const pack=this.index.packages.find(p=>p.id===packageID);if(!pack)throw Error('Unknown technology package');
    // Wrapped/panned worlds may have bounds outside [-180,180]: loading all is safe.
    const visible=bounds[0]<-180||bounds[2]>180||bounds[0]>bounds[2]?this.index.grid.partitions:this.index.grid.partitions.filter(p=>intersects(p.bounds,bounds));
    const key=JSON.stringify([packageID,visible.map(p=>p.id)]);
    if(this.frameKey===key&&this.frameValue)return this.frameValue;
    const [metadata,data,parts,targets]=await Promise.all([this.load(this.index.grid.index),this.load(pack),Promise.all(visible.map(p=>this.load(p))),this.load(this.index.cell_sets)]);
    const result=materialize(this.index,metadata,parts.flatMap(p=>p.features),{...data,cell_sets:targets});
    this.frameKey=key;this.frameValue=result;return result;
  }
}
