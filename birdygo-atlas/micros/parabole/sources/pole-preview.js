const bracketGroup=new T.Group(),poleGroup=new T.Group(),strapGroup=new T.Group();scene.add(bracketGroup,poleGroup,strapGroup);
const bracket=geom(BRACKET);bracket.translate(34.3,-40.1991409315,3);bracket.rotateX(-Math.PI/2);mesh(bracket,mat(0x44655c),bracketGroup);
mesh(new T.BoxGeometry(40,347,40),mat(0x829396,.45),poleGroup).position.set(60,-1.5,-52);
function band(y){
  const path=[[40,-22.5],[80,-22.5],[80.5,-32],[80.5,-71.8],[79.8,-72.5],[40.2,-72.5],[39.5,-71.8],[39.5,-32]];
  path.push(path[0]);let pos=[],indices=[];
  for(let i=0;i<path.length;i++){let [x,z]=path[i];pos.push(x,y-4,z,x,y+4,z);if(i){let j=2*i;indices.push(j-2,j-1,j,j,j-1,j+1)}}
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setIndex(indices);g.computeVertexNormals();
  let m=mat(0xa6b1b2,.6);m.side=T.DoubleSide;mesh(g,m,strapGroup);
  mesh(new T.BoxGeometry(6,10,12),metal,strapGroup).position.set(82,y,-44);
}
band(16);band(39);
function parts(explode){group.position.z=explode?62:0;bracketGroup.position.z=0;bracketGroup.position.y=explode?18:0;poleGroup.position.z=explode?-64:0;strapGroup.position.z=explode?-64:0;}
