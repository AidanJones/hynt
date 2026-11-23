"""Compare real Wales coverage at S2 levels 6–9, not a global level-9 build."""
import gzip,json
from time import perf_counter
from shapely.geometry import shape,box
from shapely.ops import unary_union,transform
from pyproj import Transformer
from s2sphere import RegionCoverer,LatLng,LatLngRect
from pipeline.map_cells import grid,ROOT

def main():
    land=unary_union([shape(f['geometry']) for f in json.loads((ROOT/'atlas/data/land.geojson').read_text())['features']])
    bounds=(-5.5,51.3,-2.5,53.6);target=land.intersection(box(*bounds))
    project=Transformer.from_crs(4326,6933,always_xy=True).transform
    rows=[]
    for level in (6,7,8,9):
        cover=RegionCoverer();cover.min_level=level;cover.max_level=level;cover.max_cells=100000
        ids=cover.get_covering(LatLngRect.from_point_pair(LatLng.from_degrees(bounds[1],bounds[0]),LatLng.from_degrees(bounds[3],bounds[2])))
        start=perf_counter();features=grid(land,level,ids)
        selected=[f for f in features if shape(f['geometry']).intersection(target).area>1e-9]
        union=unary_union([shape(f['geometry']) for f in selected])
        rows.append({'level':level,'global_cells':6*4**level,'wales_intersecting_land_cells':len(selected),
                     'full_cell_overcoverage_km2':round(transform(project,union.difference(target)).area/1e6,2),
                     'sampled_missing_target_km2':round(transform(project,target.difference(union)).area/1e6,4),
                     'raw_geojson_gzip_bytes':len(gzip.compress(json.dumps(selected,separators=(',',':')).encode(),mtime=0)),
                     'build_seconds':round(perf_counter()-start,4)})
    result={'scope':'Wales bounding window only; geometric quantization pilot, not historical accuracy or phone performance.',
            'bounds':bounds,'projection':'EPSG:6933','rows':rows,
            'decision':'Use level 6 for current overview and retain source points/polygons. Finer cell coverings reduce coarse overcoverage but cost more geometry; no unsupported source precision is created. Grid contract records the level so finer indices can be introduced explicitly.'}
    (ROOT/'benchmarks/s2-cell-pilot.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
