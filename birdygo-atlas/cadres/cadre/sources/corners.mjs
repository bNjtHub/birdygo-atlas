import init from 'manifold-3d';
const api=await init();api.setup();
const M=api.Manifold;
function rounded(x,y,X,Y,z,Z,r){
 return M.hull([x+r,X-r].flatMap(a=>[y+r,Y-r].map(b=>M.cylinder(Z-z,r,r,32).translate(a,b,z))))
}
// Single-stroke lettering, readable from the back after the corner is mirrored.
function engraving(label,sx,sy){
 const strokes={
  H:'0004 0222 2024', A:'0003142320 0222', U:'0401102124', T:'0424 1410',
  B:'000414231202 12211000', S:'240402222000', G:'240400202212',
  C:'240403010020', E:'24040020 0222', D:'00041423211000',
  R:'000414231202 1220', O:'0424200004', I:'0424 1410 0020'
 };
 const cuts=[];
 for(const [i,ch] of [...label].entries()){
  if(ch===' ')continue;
  for(const path of strokes[ch].split(' ')){
   let last;
   for(let j=0;j<path.length;j+=2){
    const x=37-sx*((i-(label.length-1)/2)*3.3+Number(path[j])-1);
    const y=4.7-sy*(Number(path[j+1])-2);
    const point=M.cylinder(.4,.36,.36,12).translate(x,y,.8);
    if(last)cuts.push(M.hull([last,point]));
    last=point
   }
  }
 }
 return M.union(cuts)
}
function corner(h,sx,sy){
 const w=46.5;
 const blank=rounded(0,0,74,h+29,0,1,3)
  .subtract(rounded(w,h,80,h+35,-1,3,1))
  .subtract(rounded(w-3,h-3,w+3,h+3,-1,3,2))
  .subtract(rounded(8,8,36,h+19,-1,3,6))
  .subtract(rounded(29,8,65,h-10,-1,3,6));
  const label=(sy>0?'HAUT':'BAS')+(sx>0?' DROITE':' GAUCHE');
  const solid=blank.subtract(engraving(label,sx,sy));
  if(solid.status()!=='NoError'||solid.decompose().length!==1)throw Error('Invalid PETG corner');
  const {vertProperties,triVerts}=solid.getMesh();
  return [[...vertProperties],[...triVerts]]
}
const corners=[54.4,62.7].map((h,i)=>[-1,1].map(sx=>corner(h,sx,i?1:-1)));
process.stdout.write(JSON.stringify(corners));
