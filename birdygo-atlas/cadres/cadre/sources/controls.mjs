import fs from 'node:fs';
import init from 'manifold-3d';
const api=await init();api.setup();
const M=api.Manifold;
// Parts in the base's axes. Switch and LED centres estimated from Seeed's EE02 overview.
const box=(x,y,z,w,h,d)=>M.cube([w,h,d],true).translate(x,y,z);
const pin=(x,y,Y,z,r)=>M.cylinder(Y-y,r,r,48).rotate([-90,0,0]).translate(x,y,z);
// Taper from the outer face to the retaining shoulder for face-down printing.
const shoulder=(x,y,r,R)=>M.cylinder(R-r,R,r,48).rotate([-90,0,0]).translate(x,y,axis);
const rail=(x,y,Y,z,r,travel)=>M.hull([-travel,travel].map(dx=>pin(x+dx,y,Y,z,r)));
const shapes={};
function part(name,solid){
 if(solid.status()!=='NoError'||solid.decompose().length!==1)throw Error(name);
 const {vertProperties,triVerts}=solid.getMesh();
 shapes[name]=[[...vertProperties],[...triVerts]]
}
const keys=[29.9,39.3,48.5,57.9];
const axis=9.3;
let wall=box(45.5,42.9,8.7,81,2.2,11.4)
 .subtract(box(75,43,9,18,4,14))
 .subtract(rail(19.8,41,45,axis,2.15,2.65))
 .subtract(pin(63.3,41,45,axis,1.3));
// The USB opening splits the edge into two solids.
const [small,large]=wall.decompose().sort((a,b)=>a.volume()-b.volume());

wall=large;
for(const [i,x] of keys.entries()){
 wall=wall.subtract(pin(x,41,45,axis,2.65));
 // Inner flange traps the button. The switch spring provides return travel.
 part('key'+i,pin(x,35.8,41.5,axis,1.45).add(pin(x,40.5,40.75,axis,3.2).add(shoulder(x,40.75,2.35,3.2)))
  .add(pin(x,41.5,44.95,axis,2.35)));
}
for(const key of ['back','base']){
 const [v,f]=JSON.parse(fs.readFileSync(new URL(key+'.json',import.meta.url)));
 const base=new M(new api.Mesh({numProp:3,vertProperties:new Float32Array(v),triVerts:new Uint32Array(f)}));
 part(key,base.add(wall).add(small).simplify(.0001))
}
part('lens',pin(63.3,34.4,44.3,axis,1).add(pin(63.3,40.75,41.05,axis,1.65)).add(shoulder(63.3,41.05,1,1.65)));
let slider=rail(20.7,40.5,40.75,axis,2.6,1.65)
 .add(M.hull([rail(20.7,40.7,40.75,axis,2.6,1.65),rail(20.7,41.5,41.55,axis,1.75,1.35)]))
 .add(rail(20.7,41.5,44.9,axis,1.75,1.35))
 .add(box(20.7,38.1,axis,4.7,5.2,3.3))
 .subtract(box(20.7,36.5,axis,2.5,3.5,5));
for(const dx of [-1.25,0,1.25])slider=slider.subtract(box(20.7+dx,44.85,axis,.55,.5,2.1));
part('slider',slider);
process.stdout.write(JSON.stringify(shapes));
