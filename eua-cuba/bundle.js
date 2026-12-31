import * as g from 'd3-geo';import * as T from 'topojson-client';
import w50 from 'world-atlas/countries-50m.json';import w10 from 'world-atlas/countries-10m.json';
const F=w=>T.feature(w,w.objects.countries).features;
const f50=F(w50),box=[-101,7,-57,42];
// recorte 10m so do Caribe e arredores
const near=F(w10).map(f=>{const ps=f.geometry.type==='Polygon'?[f.geometry.coordinates]:f.geometry.coordinates;
 const k=ps.filter(p=>{let a=1e9,b=1e9,c=-1e9,d=-1e9;for(const[x,y]of p[0]){a=Math.min(a,x);c=Math.max(c,x);b=Math.min(b,y);d=Math.max(d,y)}return c>box[0]&&a<box[2]&&d>box[1]&&b<box[3]});
 return k.length?{type:'Feature',id:f.id,properties:f.properties,geometry:{type:'MultiPolygon',coordinates:k}}:null}).filter(Boolean);
window.GEO={g,f50,near};
