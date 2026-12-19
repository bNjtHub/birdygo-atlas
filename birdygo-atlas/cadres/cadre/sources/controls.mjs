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
// The EE02 switch tips sit 7 mm inside the wall. Leave 0.2 mm before contact.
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
 part('key'+i,pin(x,35,42,axis,1.45).add(pin(x,41,41.25,axis,3.2).add(shoulder(x,41.25,2.35,3.2)))
  .add(pin(x,42,45.5,axis,2.35)));
}
for(const key of ['back','base']){
 const [v,f]=JSON.parse(fs.readFileSync(new URL(key+'.json',import.meta.url)));
 const base=new M(new api.Mesh({numProp:3,vertProperties:new Float32Array(v),triVerts:new Uint32Array(f)}));
 part(key,base.add(wall).add(small).simplify(.0001))
}
part('lens',pin(63.3,34.4,44.3,axis,.875));
// V7 fork and V9 B cap. Opposing shoulders at 41.6 and 44.15 leave
// 2.55 mm for the wall. The four ribs grip the original stem by interference.
let slider=box(19.8,40.8,8.5,9.6,1.6,4.9)
 .add(rail(19.8,41.45,47.4,axis,1.65,1.5).intersect(box(19.8,44,9.3,10,8,3.1)))
 .add(box(19.8,36.7,axis,4.7,8,3.3))
 .subtract(box(19.8,33.45,axis,1.9,4,5))
 .subtract(box(19.8,33.25,7.55,6,2.1,1.1));
const entry=rail(19.8,44,44.15,axis,1.91,1.5).intersect(box(19.8,44.1,axis,9,1,3.6));
const end=rail(19.8,44.7,47.4,axis,1.76,1.5).intersect(box(19.8,46.05,axis,9,3,3.32));
const gap=2.80;
let grip=rail(19.8,44.15,48.8,axis,3.45,2.1).subtract(M.hull([entry,end]));
for(const dx of [-2,0,2])grip=grip.subtract(box(19.8+dx,48.8,axis,.62,.7,8));
for(const side of [-1,1])for(const x of [18.85,20.75]){
 const rib=M.hull([box(x,45.85,axis+side*1.78,1.22,3.3,.18),
  box(x,46.14,axis+side*(gap/2+.03),.36,2.76,.06),
  box(x,44.33,axis+side*1.74,.34,.1,.06)]);
 grip=grip.add(rib);
}
part('grip',grip);
slider=slider.intersect(box(19.8,40,5.85,20,20,10));
part('slider',slider);
process.stdout.write(JSON.stringify(shapes));
