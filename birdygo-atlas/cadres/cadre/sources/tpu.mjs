import init from 'manifold-3d';
import fs from 'node:fs';
const api=await init();api.setup();
const M=api.Manifold;
const read=file=>fs.readFileSync(new URL(file,import.meta.url),'utf8');
function rounded(x,y,X,Y,z,Z,r){
 return M.hull([x+r,X-r].flatMap(a=>[y+r,Y-r].map(b=>M.cylinder(Z-z,r,r,32).translate(a,b,z))))
}
function corner(h){
 const w=45.25;
 const blank=rounded(.15,.15,74,h+29,0,1.55,3)
  .subtract(rounded(w,h,80,h+35,-1,3,1))
  .subtract(rounded(w-3,h-3,w+3,h+3,-1,3,2))
  .subtract(rounded(8,8,36,h+19,-1,3,6))
  .subtract(rounded(29,8,65,h-10,-1,3,6));
 const side=rounded(w-3,h+8,w+1.85,h+23,1.05,1.55,1.2);
 const end=rounded(w+8,h-3,w+23,h+1.85,1.05,1.55,1.2);
 const solid=blank.add(side).add(end);
 if(solid.status()!=='NoError'||solid.decompose().length!==1)throw Error('Invalid corner');
 const {vertProperties,triVerts}=solid.getMesh();

 const marks=side.add(end).getMesh();
 return [[...vertProperties],[...triVerts],[...marks.vertProperties],[...marks.triVerts]]
}
const corners=JSON.stringify([corner(53.35),corner(61.45)]);
if(process.argv.includes('--json')){
 process.stdout.write(corners)
}else{
const html=read('tpu.html').replace('__THREE__',()=>read('../../../sources/three.min.js'))
 .replace('__LICENSE__',()=>read('../../../sources/LICENSE-three.txt'))
 .replace('__CORNERS__',()=>corners);
fs.writeFileSync(new URL('../vues/Cales-TPU-Apercu.html',import.meta.url),html);
}
