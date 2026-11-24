"""Validate browser reports without mistaking desktop emulation for a phone."""
import argparse,json,math
from pathlib import Path
from pipeline.validate import require
def validate(report):
    require(report['schema_version']==1 and report['complete'] is True,'Unsupported or incomplete device report')
    require(report['tab_remained_visible'] is True,'The report tab was not kept visible')
    device=report['device']
    require(isinstance(device['declared_physical_phone'],bool),'declared_physical_phone must be a boolean')
    require(isinstance(device['label'],str) and device['user_agent'] and device['connection'],
            'Device label, user agent and connection type are required')
    require([r['year'] for r in report['cases']]==[117,1920],'Cases must cover the years 117 and 1920')
    def positive(value):
        require(type(value) in (int,float) and math.isfinite(value) and value>0,'Measurement must be a positive finite number')
    for r in report['cases']:
        positive(r['first_rendered_polity_ms']);positive(r['rendered_fragments'])
        require(r['renderer'] and r['viewport']['width']>0 and r['viewport']['height']>0,'Renderer and viewport size are required')
        scrub=r['scrub']
        require(scrub['updates']==120 and scrub['frame_intervals']==119,'Scrub must record 120 updates and 119 frame intervals')
        for key in ['mean_frame_ms','p95_frame_ms','observed_fps']:positive(scrub[key])
    require([r['year'] for r in report['cross_era']]==[1550,1700,1920],'Cross-era cases must cover 1550, 1700 and 1920')
    for r in report['cross_era']:positive(r['rendered_polity_ms']);positive(r['rendered_fragments'])
    return {'device':device['label'],'physical_device_status':'self-reported phone/tablet' if device['declared_physical_phone'] else 'desktop or unverified device',
        'independently_verified_physical_device':False,'frames_valid':True,
        'fps':{str(r['year']):round(r['scrub']['observed_fps'],2) for r in report['cases']}}
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('report',type=Path)
    args=parser.parse_args();print(json.dumps(validate(json.loads(args.report.read_text(encoding='utf-8'))),indent=2))
if __name__=='__main__':main()
