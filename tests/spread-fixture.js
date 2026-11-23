import {readFileSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import {materialize} from '../atlas/spread-store.js';
const root=new URL('../atlas/',import.meta.url);
export function spreadFixture(){
  const index=JSON.parse(readFileSync(new URL('data/technology-regions.json',root)));
  const unzip=part=>JSON.parse(gunzipSync(readFileSync(new URL(part.url,root))));
  const packs=index.packages.map(unzip);
  return materialize(index,unzip(index.grid.index),[],{claims:packs.flatMap(p=>p.claims),cell_sets:unzip(index.cell_sets)});
}
