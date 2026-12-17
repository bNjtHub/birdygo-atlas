import init from 'manifold-3d';import fs from 'node:fs';
const m=await init();m.setup();const M=m.Manifold;
const box=(x,y,z,X,Y,Z)=>M.cube([X-x,Y-y,Z-z]).translate(x,y,z);
function rr(x,y,X,Y,z,Z,r){return M.hull([x+r,X-r].flatMap(a=>[y+r,Y-r].map(b=>M.cylinder(Z-z,r,r,32).translate(a,b,z))))}

function dump(n,a){const {vertProperties:v,triVerts:f}=a.getMesh();console.log(n,a.status(),a.boundingBox(),a.volume(),a.decompose().length);fs.writeFileSync(n+'.json',JSON.stringify([[...v],[...f]]))}
function profile(z,Z,d=0){return rr(-6+d,-44+d,96-d,44-d,z,Z,6-d).add(rr(-73+d,-44+d,30-d,-12-d,z,Z,6-d))}
let floor=profile(0,3)

// Flat edge guides, with relief around each glass corner. No lip over the display.
const guide = rr(0,0,30,30,0,1,2)
  .subtract(box(14,14,-1,31,31,2))
  .subtract(rr(11,11,17,17,-1,2,1))
dump('guide',guide)

// Board interface, in mm. Three blind pilot holes for M2 plastic screws.
let B=floor
const mounts=[[11.95,-5.30],[11.95,30.90],[86.85,30.90]]
for(const [x,y] of mounts){
 const post=M.cylinder(2.7,3.8,2.65,48).translate(x,y,2.8)
 const pilot=M.cylinder(5,.8,.8,44).translate(x,y,1.05)
 const entry=M.cylinder(.45,.8,1.15,44).translate(x,y,5.2)
 const rib=rr(x-1,y<0?y:y-9,x+1,y<0?y+9:y,2.8,3.8,.85)
 B=B.add(post).add(rib).subtract(pilot).subtract(entry)
}
let slot=rr(-68,-41,84, -23.5,-1,8,2.4)
let tab=rr(-20,-53,20,-32,-1,20,3)
B=B.subtract(slot).subtract(tab)

let walls=profile(2.6,14.4).subtract(profile(1,16,2.2)).subtract(box(-21,-47,0,21,-40,17)).subtract(box(5,40,2,86,46,16))
B=B.add(walls)
let C=profile(14.4,16.6).subtract(tab).subtract(rr(66,34,84,49,12,18,1.5))
const screw=(x,y,r,a,b)=>M.cylinder(b-a,r,r,40).translate(x,y,a)
for (let [x,y] of [[-.5,38.8],[-67,-17.5],[90.8,38.8],[90.8,-17.5]]){
 B=B.add(screw(x,y,3.8,2.5,14.4)).subtract(screw(x,y,1.05,5.4,16))
 C=C.subtract(screw(x,y,1.48,12,19)).subtract(screw(x,y,3,15.6,18))
}
let svg=fs.readFileSync(new URL('../../../logos/BirdyGo-Atlas-signature.svg', import.meta.url),'utf8')
const paths=svg.split(' d="')[1].split('"')[0].split('M').slice(1).map(a=>a.split('Z')[0].trim().split('L').map(p=>p.trim().split(' ').map(Number)).map(([x,y])=>[(x-25.5047)*1.65,(3.4088-y)*1.65+3]))
let cs=new m.CrossSection([])
for(let pts of paths){
 let area=pts.reduce((a,[x,y],i)=>{let b=pts[(i+1)%pts.length];return a+x*b[1]-y*b[0]},0)
 if(area<0)pts.reverse()
 let shape=new m.CrossSection([pts])
 cs=cs.subtract(shape).add(shape.subtract(cs))
}

C=C.subtract(cs.simplify(.009).extrude(2).translate(45,0,15.8))

dump('back',B);dump('lid',C)
for(let [n,a,b] of [['joint',B,C],['pcb',B.add(C),box(9,-9,5.5,89.8,34.7,13.4)],['usb',B.add(C),box(67,35,3.2,83,60,18)],['flex',B.add(C),box(-64,-38,-2,80,-25,12)]])console.log(n,a.intersect(b).volume())

{
let tray=rr(-77,-40,77,40,0,1.2,5)
for(let x of [-59,-21,21,59])tray=tray.subtract(rr(x-6,-24,x+6,24,-1,3,5))
for(let s of [-1,1]){
 const side=(x,y,X,Y,z,Z,r)=>s>0?rr(x,y,X,Y,z,Z,r):rr(x,-Y,X,-y,z,Z,r)
 tray=tray.add(side(-77,6,-74.7,30,.6,9,1)).add(side(74.7,26,77,32,.6,8,1))
 for(let [a,b] of [[-71,-25],[-18,18],[25,71]])tray=tray.add(side(a,37,b,39.6,.6,s>0?6:10,1))
 for(let x of [-40,40]){
 tray=tray.add(side(x-11,37.4,x+11,41.2,3,5.2,.6))
 for(let p of [-9,9])tray=tray.add(side(x+p-1.6,37.5,x+p+1.6,41.2,0,5,.5))
 }
}
let p=[[0,16.6],[39,16.6],[41.45,14.15],[41.45,2.7],[40.25,2.7],[40.25,2],[41.55,.45],[42.65,.45],[42.65,15.8],[40.65,17.8],[0,17.8]]
let clip=new m.CrossSection([p.concat(p.slice(1,-1).reverse().map(([a,b])=>[-a,b]))]).extrude(13).rotate([90,0,90]).translate(-6.5,0,0)
dump('catch',clip);dump('cradle',tray)
let bat=box(-74.2,-36.5,1.201,74.2,36.5,16.2)
for(let x of [-40,40]){let c=clip.translate(x,0,0);console.log('intersections',c.intersect(tray).volume(),c.intersect(bat).volume(),tray.intersect(bat).volume())}
}

{
function read(n){let [v,f]=JSON.parse(fs.readFileSync(n+'.json'));return new M(new m.Mesh({numProp:3,vertProperties:new Float32Array(v),triVerts:new Uint32Array(f)}))}
let body=read('back'),tray=read('cradle').rotate([0,0,90]).translate(-55,75,0)
let link=rr(-68,-14,-24,-.6,0,2.4,3).add(rr(-16.5,4,-4.5,25,0,2.4,2))
link=link.subtract(rr(-55,-10,-37,-4,-1,4,2.8))
let base=body.add(link).add(tray).simplify(.0001)
dump('base',base)
let clip=read('catch'),c=clip.rotate([0,90,0]).translate(-9.125,0,6.5)
dump('pair',c.translate(-14,0,0).add(c.translate(14,0,0)))
for(let [n,a] of [['cap',read('lid')],['battery',box(-91.5,.801,1.201,-18.5,149.2,16.2)],['pcb',box(9,-9,5.5,89.8,34.7,13.4)],['usb',box(67,35,3.2,83,60,18)],['flex',box(-64,-38,-2,80,-25,12)],...[-40,40].map(x=>['clip',clip.rotate([0,0,90]).translate(-55,75+x,0)])])console.log(n,base.intersect(a).volume())
}
