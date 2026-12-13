import test from 'node:test';
import assert from 'node:assert/strict';
import {cameraControls, renderWorldCopies, wrapLongitude} from '../atlas/camera.js';

test('local date-line views wrap while a wide overview stays single-world', () => {
  assert.equal(renderWorldCopies(4, 1440), true);
  assert.equal(renderWorldCopies(.5, 1440), false);
  assert.equal(renderWorldCopies(.5, 390), true);
});

test('panning through either date line produces shareable longitudes', () => {
  for (const [input, expected] of [[181,-179],[-181,179],[540,-180],[176.45,176.45]]) {
    assert.ok(Math.abs(wrapLongitude(input)-expected)<1e-10);
  }
});

test('enable wrapping before applying target cameras, including fitted bounds', () => {
  const calls=[], listeners={};
  const map={getContainer:()=>({clientWidth:1440}),getZoom:()=>.5,
    setRenderWorldCopies:value=>calls.push(value), on:(name,handler)=>{listeners[name]=handler;},
    cameraForBounds:()=>({zoom:4})};
  for(const method of ['jumpTo','flyTo','fitBounds'])map[method]=()=>calls.push(method);
  const controls=cameraControls(map);
  assert.equal(cameraControls(map),controls);
  controls.flyTo({center:[176.45,-37.76],zoom:4});
  controls.jumpTo({center:[0,0],zoom:.5});
  controls.fitBounds([[174,-40],[178,-35]],{maxZoom:4});
  listeners.resize();listeners.zoomend();
  assert.deepEqual(calls,[true,'flyTo',false,'jumpTo',true,'fitBounds',false,false]);
});
