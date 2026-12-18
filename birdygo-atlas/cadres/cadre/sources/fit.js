function fitSimulator(){
 const ui=$('fitPanel'),view=document.createElement('div'),key='atlas.fit.usbc.v1';
 view.id='fitView';view.hidden=true;
 view.innerHTML='<canvas aria-label="Simulation 3D des rivets"></canvas><div class="switches"><button>Origine</button><button>Adapté</button></div><div id="fitKey"></div><div class="modes"><button>Fond</button><button>Socle</button><button>Rivet</button><button>Dessous</button><button aria-label="Dézoomer">−</button><button aria-label="Zoomer">+</button></div>';
 document.querySelector('section').append(view);
 const canvas=view.querySelector('canvas'),modes=[...view.querySelectorAll('.modes button')],choices=[...view.querySelectorAll('.switches button')];
 const defaults={W:300,H:400,X:73,Y:45,Gap:2,rivets:[],selected:0};
 let profile;
 const rightRivet={W:290,H:390,X:68,Y:45,Gap:2,rivets:[{A:38,B:118,C:12,D:2.37,edge:0}],selected:0};
 const preset=window.atlasFitPreset;
 let saved=preset;
 try{saved=JSON.parse(localStorage.getItem(key))||preset}catch{}
 const local=['localhost','127.0.0.1'].includes(location.hostname)||location.protocol==='file:';
 profile=preset?1:0;
 try{
  const choice=localStorage.getItem(key+'.choice');
  if(['0','1','2'].includes(choice)&&(choice!=='1'||saved))profile=Number(choice)
 }catch{}
 const selectedState=()=>structuredClone(profile===2?rightRivet:profile&&saved?saved:defaults);
 let state=selectedState();
 let autoCenter=state.X===state.W/2-77;
 $('fitStandard').onclick=()=>selectProfile(0);
 $('fitCustom').onclick=()=>{if(!profile)selectProfile(local&&!preset?2:1)};
 $('fitPreset').onclick=()=>selectProfile(2);
 $('fitDraft').onclick=()=>selectProfile(1);
 function selectProfile(index){
  profile=index;
  $('fitMeasures').querySelectorAll('details').forEach(el=>el.open=true);
  state=selectedState();
  autoCenter=state.X===state.W/2-77;
  sync();focus(0);compare(true)
 };
 function personalize(){profile=1}
 // Existing profiles store untyped riveted tabs in the same list.
 const tab=r=>!r.kind||r.kind==='rivet';
 const rectangular=r=>r?.kind==='hook'||r?.kind==='rect';
 const label=(r,j)=>({hook:'Crochet',rect:'Rectangle',round:'Disque'}[r.kind]||'Rivet')+' '+(j+1);
 const current=()=>state.rivets[state.selected];
 const fields=['W','H','X','Y','Gap','A','B','C','D','E'];
 const owner=k=>'ABCDE'.includes(k)?current():state;
 let locked=null,mode=1,adapt=true,angle=0,elevation=.28,factor=1,drag=null,render3d,model,targets=[],valid=false;
 const world=new T.Scene(),camera=new T.OrthographicCamera(-1,1,1,-1,.1,5000);
 const coverView=group(world);
 function previewCover(on){
  if(on){
   coverSelection(colorCover);
   coverView.clear();
   coverView.add((colorCover?amsLid:usbLid).clone());
  }
  coverView.visible=on;
  if(on)modes[1].setAttribute('aria-pressed',false);
  $('coverPreview').textContent=on?'Revenir au socle':'Voir le capot en 3D';
  $('coverPreview').setAttribute('aria-pressed',on);
 }
 previewCover(false);
 function openCover(){
  focus(1);previewCover(true);compare(true)
 }
 $('coverPreview').onclick=()=>{if(coverView.visible){focus(1);update()}else openCover()};
 ui.querySelectorAll('.coverSelect button').forEach((button,k)=>button.onclick=()=>{
  coverSelection(!!k);configure();openCover()
 });
 const sun=new T.DirectionalLight(0xfffaf3,2.1);
 world.add(new T.HemisphereLight(0xffffff,0xb7c9df,1.8),sun);
 const tx=()=>state.X+77,ty=()=>state.Y+155;
 const pos=r=>[state.W-r.A-tx(),r.B-ty()];
 const ruler=document.createElementNS('http://www.w3.org/2000/svg','svg');
 ruler.style.cssText='position:absolute;inset:0;width:100%;height:100%;pointer-events:none';
 canvas.after(ruler);
 let active=null,framing=null;
 const all=document.createElement('button');
 all.textContent='Toutes les cotes';
 all.setAttribute('aria-pressed',false);
 view.querySelector('.switches').append(all);
 function overview(on){
  all.setAttribute('aria-pressed',on);
  $('fitKey').hidden=on
 }
 all.onclick=()=>{
  const on=active!=='all';
  focus(0);
  if(on){active='all';elevation=.22}
  overview(on);update()
 };
 function dimension(r,x,y,k=active){
  const left=-tx(),bottom=-ty(),right=left+state.W;
  switch(k){
   case 'W':return [[left,bottom,0],[right,bottom,0],'Largeur'];
   case 'H':return [[left,bottom,0],[left,bottom+state.H,0],'Hauteur'];
   case 'X':return [[left,-150,0],[-77,-150,0],'Fente · gauche'];
   case 'Y':return [[-4.5,bottom,0],[-4.5,-155,0],'Fente · bas'];
  }
  if(!r)return;
  const d=r.C/2,z=r.D;
  const side=s=>tab(r)&&r.edge<2?[x,y+s,z]:[x+s,y,z];
  switch(k){
   case 'A':return [[x,y,z],[right,y,z],'A · Droite'];
   case 'B':return [[x,bottom,z],[x,y,z],'B · Bas'];
   case 'C':return [side(-d),side(d),r.kind==='round'?'C · Diamètre':'C · Largeur'];
   case 'E':return [[x,y-r.E/2,z],[x,y+r.E/2,z],'E · Hauteur'];
   case 'D':{const front=y-(rectangular(r)?r.E/2:d);return [[x,front,0],[x,front,z],'D · Épaisseur']}
   case 'Gap':return [side(d),side(d+state.Gap),'Marge'];
  }
 }
 function project(p,w,h){
   const v=new T.Vector3(...p).project(camera);
   return [(1+v.x)*w/2,(1-v.y)*h/2]
 }
 function dimensions(r,w,h){
  const small=w<620||h<420;
  const margin=small?5:15,width=small?100:156;
  const lines=[],labels=[];
  const [x,y]=r?pos(r):[0,0];
  for(const [side,keys] of [['left',['H','X','Y','W']],['right',r?['Gap','A','C','D','B',...(rectangular(r)?['E']:[])]:[]]]){
   const left=side==='left',edge=left?margin+width:w-margin-width;
   const items=keys.map(k=>{
    const [p,q,name]=dimension(r,x,y,k);
    const [a,b]=project(p,w,h),[c,d]=project(q,w,h);
    return {k,name,a,b,c,d,mx:(a+c)/2,my:(b+d)/2}
   }).sort((a,b)=>a.my-b.my);
   const inset=h<520?44:108;
   const step=Math.min(small?30:46,(h-2*inset)/keys.length);
   let next=inset+step/2;
   items.forEach(({k,name,a,b,c,d,mx,my},i)=>{
    const cy=Math.min(h-inset-(items.length-i-.5)*step,Math.max(next,my));
    next=cy+step;
    const cx=edge+(left?-1:1)*width/2;
    const color=left?'#ffbf27':'#47e3d1';
    const path='M'+a+' '+b+' L'+c+' '+d;
    const title=small?({W:'Larg.',H:'Haut.',X:'Fente X',Y:'Fente Y',Gap:'Marge'}[k]||k):name;
    const label=title+' '+String(owner(k)[k]).replace('.',',')+' mm';
    lines.push(`<path d="M${edge} ${cy} L${mx} ${my}" stroke="#15304a" stroke-dasharray="4 3" fill="none"/>
     <path d="${path}" stroke="#132942" stroke-width="4"/><path d="${path}" stroke="${color}" stroke-width="2"/>
     <g fill="${color}" stroke="#132942"><circle cx="${a}" cy="${b}" r="3"/><circle cx="${c}" cy="${d}" r="3"/></g>`);
    const height=Math.min(step-2,small?22:30);
    labels.push(`<rect x="${cx-width/2}" y="${cy-height/2}" width="${width}" height="${height}" rx="7" fill="#132942" stroke="${color}"/>
     <text x="${cx}" y="${cy}" dominant-baseline="central" text-anchor="middle" fill="white" style="font:bold ${small?11:14}px Segoe UI,sans-serif">${label}</text>`)
   })
  }
  ruler.innerHTML=lines.join('')+labels.join('')
 }
 function annotate([start,end,name],w,h){
  const [x,y]=project(start,w,h),[u,v]=project(end,w,h);
  const angle=Math.atan2(v-y,u-x)*180/Math.PI;
  const value=String(owner(active)[active]).replace('.',',');
  const label=name+'  '+value+' mm',width=label.length*7.5+20;
  const vertical=Math.abs(v-y)>Math.abs(u-x);
  const cx=Math.max(width/2+5,Math.min(w-width/2-5,(x+u)/2+(vertical?width/2+15:0)));
  const cy=Math.max(20,Math.min(h-20,(y+v)/2-(vertical?0:26)));
  const path='M'+x+' '+y+' L'+u+' '+v;
  const arrow=(a,b,deg)=>'<path transform="translate('+a+' '+b+') rotate('+deg+')" d="M0 -8V8 M-9 -4L0 0L-9 4" fill="none" stroke="#ffb519" stroke-width="3"/>';
  ruler.innerHTML='<path d="'+path+'" stroke="#132942" stroke-width="5"/><path d="'+path+'" stroke="#ffbf27" stroke-width="2.5"/>'+
   arrow(x,y,angle)+arrow(u,v,angle+180)+
   '<rect x="'+(cx-width/2)+'" y="'+(cy-15)+'" width="'+width+'" height="30" rx="9" fill="#132942" stroke="#ffbf27"/>'+
   '<text x="'+cx+'" y="'+(cy+5)+'" text-anchor="middle" fill="white" style="font:bold 14px Segoe UI,sans-serif">'+label+'</text>';
 }
 function draw(){
  if(!render3d||view.hidden||!valid||!view.clientWidth||!view.clientHeight)return;
  const r=current(),[x,y]=locked||(r?pos(r):[12,-129]);
  const w=view.clientWidth,h=view.clientHeight,a=w/h;
  const target=mode===0?[state.W/2-tx(),state.H/2-ty(),0]:mode===1?[12,-130,4]:[x,y-4,2];
  const span=mode===0?Math.max(state.H*(h<400?1.55:1.35),state.W*1.13/a):mode===1?Math.max(165,230/a):Math.max(44,55/a);
  const dim=dimension(r,...(r?pos(r):[x,y]));
  let hh=span/factor/2;
  if(active==='all'){
   const available=Math.max(w*.32,w-(w<620||h<420?228:370));
   hh=Math.max(state.W*h/available,state.H*h/Math.max(h*.4,h-(h<520?126:230)))/factor/2
  }
  if(dim){
   const [p,q]=dim;
   const length=Math.hypot(...p.map((n,i)=>n-q[i]));
   const detail=['C','D','E','Gap'].includes(active);
   const scale=Math.max(detail?Math.max(32,r.C*1.6,(r.E||0)*1.6):75,length*1.35);
   hh=Math.max(scale/a,scale*h/Math.max(h*.4,h-(h<520?135:245)))/factor/2;
   if(active==='W'||active==='H')hh=Math.max(state.W*1.2/a,state.H*h/Math.max(h*.4,h-(h<520?135:245)))/factor/2;
   else target.splice(0,3,...p.map((n,i)=>(n+q[i])/2));
   // Keep the projection fixed while the pointer moves a rivet.
   if(locked&&framing){
    target.splice(0,3,...framing.target);hh=framing.hh
   }else framing={target,hh}
  }
  Object.assign(camera,{left:-hh*a,right:hh*a,top:hh,bottom:-hh});
  const center=new T.Vector3(...target);
  camera.position.set(Math.sin(angle)*Math.cos(elevation),-Math.sin(elevation),Math.cos(angle)*Math.cos(elevation)).multiplyScalar(1800).add(center);
  camera.lookAt(center);camera.updateProjectionMatrix();sun.position.copy(camera.position).add(new T.Vector3(-650,950,0));
  model.visible=!coverView.visible;
  render3d.setSize(w,h,false);render3d.render(world,camera);
  if(active==='all')dimensions(r,w,h);
  else if(dim)annotate(dim,w,h);else ruler.replaceChildren()
 }
 function focus(n){
  overview(false);
  previewCover(false);active=null;
  mode=n;factor=1;angle=n===3?Math.PI+.62:0;elevation=[0,.25,.49,-.55][n];
  modes.forEach((b,j)=>b.setAttribute('aria-pressed',j===n));draw()
 }
 function sync(){
  const r=current();
  $('fitInputs').hidden=!r;$('fitDel').disabled=!r;
  $('fitPick').replaceChildren(...state.rivets.map((item,j)=>new Option(label(item,j),j)));
  if(!r)$('fitPick').add(new Option('Aucune fixation'));
  $('fitPick').selectedIndex=state.selected;
  modes[2].textContent=r&&!tab(r)?'Obstacle':'Rivet';
  if(r){
   $('fitEdge').selectedIndex=r.edge;
   $('fitDirection').hidden=!tab(r);
   $('fitLength').hidden=!rectangular(r);
   $('fitWidth').textContent=r.kind==='round'?'C · Diamètre':'C · Largeur';
   $('fitHelp').textContent='Mesure A et B au centre '+(tab(r)?'du rivet.':rectangular(r)?'du rectangle qui englobe toute la pièce.':'du disque.')+
    ' D est la saillie maximale au-dessus du fond.'+(r.kind==='hook'?' Inclus les vis et le débattement du crochet dans les dimensions.':'')+' Glisse le repère sur le fond pour le déplacer.'
  }
  for(const k of fields)$('fit'+k).value=owner(k)?.[k]??'';
  modes[2].disabled=modes[3].disabled=!r
 }
 function report(status,title,detail){
  const el=$('fitReport');el.dataset.state=status;
  const head=document.createElement('strong');head.textContent=title;
  el.replaceChildren(head,document.createTextNode(status==='ok'?'':detail))
 }
 function clear(){
  if(model){model.traverse(m=>{if(m.geometry){m.geometry.dispose();m.material.dispose()}});world.remove(model)}
  model=group(world);targets=[]
 }
 let prepared=null;
 const buttons=[...ui.querySelectorAll('[data-fit]')];
 function setExport(data,message){
  prepared=data;
  for(const button of buttons)button.disabled=!data;
  $('fitDownload').textContent=message
 }
 function exportFit(kind,asFile=false,preview){
  if(!prepared||!valid||!adapt)return;
  const personal=profile===2;
  const [v,t]=parts.base290;
  const {base,depths,settings}=personal?{
   base:{vertProperties:new Float32Array(v),triVerts:new Uint32Array(t)},depths:[2.27],settings:rightRivet
  }:prepared;
  const {W,H,X,Y,Gap,rivets}=settings;
  const prefix='Atlas-EE02-'+W+'x'+H+'-4plots-'+(personal?'Encoche-Rivet-Droit':depths.length?'Adapte-'+depths.length+'-encoches':'Sans-encoche')+'-';
  const tag=personal?prefix+'Boitier'+(colorCover?'-AMS':'-Grave'):'Atlas-USB-C-'+W+'x'+H+(colorCover?'-AMS':'-Grave');
  function template(){
   const solid=new solids.Manifold(new solids.Mesh({numProp:3,vertProperties:base.vertProperties,triVerts:base.triVerts}));
   const outline=solid.project(),footprint=solid.slice(.51);
   try{return fitTemplate(settings,outline.toPolygons(),footprint.toPolygons(),preview)}
   finally{footprint.delete();outline.delete();solid.delete()}
  }
  const baseName=personal?prefix+'Socle':'Socle-USB-C';
  const objects={[baseName]:printable(indexed(base.vertProperties,Array.from(base.triVerts))),Capot:printable(original('directCover'))};
  const pushers=['Reset','Touche-1','Touche-2','Touche-3'];
  [...pushers,'Guide-LED'].forEach((name,k)=>{
   objects[name]=printable(controlParts[k===4?'lens':'key'+k].geometry.clone().rotateX(-Math.PI/2))
  });
  const baseItems=[[baseName,128,128],...pushers.map((name,k)=>[name,87.5+27*k,60])];
  // Paint only the horizontal underside of a relief, never the outer walls.
  function pocket(p,k){
   const z=p.getZ(k);
   if(!depths.some(d=>Math.abs(d-z)<.0001)||p.getZ(k+1)!==z||p.getZ(k+2)!==z)return false;
   return (p.getX(k+1)-p.getX(k))*(p.getY(k+2)-p.getY(k))<(p.getY(k+1)-p.getY(k))*(p.getX(k+2)-p.getX(k))
  }
  const lines=['BirdyGo Atlas · montage USB-C direct',
   '4 plots de carte EE02. Utiliser 4 vis pour plastique Ø 2 mm. Pénétration inférieure à 4,45 mm.',
   ...(personal?['Encoche à droite de profondeur 2,27 mm. Tracé de référence à 68 mm de gauche. Le dégagement couvre les tracés de 68 à 72 mm. Ne pas déplacer une fente existante sans essai de la nappe.']:[]),'Fond '+W+' × '+H+' mm, vue arrière.',
   'Fente 145 × 10 mm à '+X+' mm de gauche et '+Y+' mm du bas. Marge latérale '+Gap+' mm.',
   ...rivets.map((r,j)=>label(r,j)+' · depuis la droite '+r.A+' mm, depuis le bas '+r.B+' mm, largeur '+r.C+' mm, saillie '+r.D+' mm'+(rectangular(r)?', hauteur '+r.E+' mm':tab(r)?', vers '+['la droite','la gauche','le bas','le haut'][r.edge]:'')+'.'),
   'Socle et quatre poussoirs. Guide LED en PETG transparent.',
   colorCover?'Capot AMS et glissière. PETG marine, blanc, turquoise et jaune dans cet ordre. Le STL seul est gravé.':'Capot gravé et glissière en PETG bleu marine.',
   'Imprimer le PDF en A4 paysage à 100 %. Vérifier le témoin et tester sur carton avant toute découpe.',
   'Ouvrir les 3MF comme projets X1C. PETG, buse 0,4 mm. Les STL contiennent seulement la géométrie.',
   depths.length?'Retirer les supports sous les évidements. Vérifier le jeu avant collage.':'Aucun évidement requis.',
   'Adhésif prévu de 0,5 mm hors des évidements. Tester la rotation des pattes et le passage de la nappe hors tension.'];
  const files={
   solo:['Socle-seul.3mf',()=>plate([[baseName,128,128]],objects,'01-Socle',depths.length?pocket:null)],
   base3:['01-Socle-et-4-poussoirs.3mf',()=>plate(baseItems,objects,'01-Socle',depths.length?pocket:null)],
   lid3:[colorCover?'02-Capot-AMS-et-glissiere.3mf':'02-Capot-grave-et-glissiere.3mf',coverProject],
   led:['03-Guide-LED-transparent.3mf',()=>plate([['Guide-LED',128,128]],objects,'07-Guide-LED-transparent')],
   base:['Socle.stl',()=>stl(objects[baseName])],lid:['Capot.stl',()=>stl(objects.Capot)],
   pdf:['Gabarit-A4.pdf',template],notes:['Mesures.txt',()=>strToU8(lines.join('\r\n'))]
  };
  for(const k of ['base','base3','solo'])files[k][0]=prefix+files[k][0];
  try{
   if(asFile)return [files[kind][0],files[kind][1]()];
   if(kind==='zip')download(tag+'.zip',zipSync(Object.fromEntries(Object.values(files).map(([name,make])=>[name,make()]))));
   else download((files[kind][0].startsWith(prefix)?'':tag+'-')+files[kind][0],files[kind][1]());
   $('fitDownload').textContent='Fichier préparé pour le fond de '+W+' × '+H+' mm.'
  }finally{Object.values(objects).forEach(g=>g.dispose())}
 }
 for(const button of buttons)button.onclick=()=>exportFit(button.dataset.fit);
 function update(){
  $('fitStandard').setAttribute('aria-pressed',!profile);
  $('fitCustom').setAttribute('aria-pressed',!!profile);
  $('fitMeasures').hidden=!profile;
  ui.classList.toggle('standard',!profile);
  $('fixCount').textContent=state.rivets.length?'· '+state.rivets.length:'';
  $('fitSaved').hidden=!local;
  $('fitPreset').setAttribute('aria-pressed',profile===2);
  $('fitDraft').setAttribute('aria-pressed',profile===1);
  $('fitDraft').textContent=saved||profile===1?'Mes mesures':'Autre cadre';
  $('fitSummary').textContent=profile?'Fond du cadre · vue arrière · mm':'Fond 300 × 400 mm · sans encoche. Choisissez Personnalisé si une fixation gêne ou si le fond est différent.';
  ruler.replaceChildren();
  const {W,H,X,Y,Gap,rivets}=state;
  const badge=document.querySelector('.brand span');
  if(badge&&!view.hidden)badge.textContent=Number.isFinite(W+H)?W+' × '+H+' mm':'mm';
  setExport(null,'Vérifie les mesures et les conflits avant de télécharger.');valid=false;clear();render3d?.clear();$('fitNote').hidden=true;$('fitKey').textContent='';
  $('fitPick').hidden=$('fitDel').hidden=!rivets.length;
  $('fitAdd').disabled=rivets.some(r=>['A','B','C','D'].some(k=>!Number.isFinite(r[k]))||rectangular(r)&&!Number.isFinite(r.E));
  if($('fitAdd').disabled){
   return report('warn','Fixation à compléter','Renseigne tous les champs de l’obstacle ou retire-le.')
  }
  const range=(v,lo,hi)=>Number.isFinite(v)&&v>=lo&&v<=hi;
  if(!range(W,150,1000)||!range(H,150,1000)||!range(X,12,W-189.21)||!range(Y,19,H-70.2)||!range(Gap,0,10)||
   rivets.some(r=>!range(r.A,0,W)||!range(r.B,0,H)||!range(r.C,1,W)||!range(r.D,.01,100)||rectangular(r)&&!range(r.E,1,H))){
    return report('bad','Mesures à vérifier','Le socle doit tenir sur le fond. Vérifie les cotes, la position des rivets et la marge de 0 à 10 mm.')
  }
  try{localStorage.setItem(key+".choice",profile)}catch{}
  if(profile===1){
   saved=structuredClone(state);
   try{localStorage.setItem(key,JSON.stringify(state))}catch{}
  }
  choices.forEach(b=>b.hidden=!rivets.length||coverView.visible);
  ui.querySelector('[data-fit=lid3]').textContent=colorCover?'02 · Capot AMS + glissière':'02 · Capot gravé + glissière';
  ui.querySelector('[data-fit=zip]').textContent=profile?'Télécharger le kit personnalisé · ZIP':'Télécharger le kit standard · ZIP';
  ui.querySelector('[data-fit=pdf]').textContent=profile?'Gabarit personnalisé · PDF A4':'Gabarit standard · PDF A4';
  const M=solids.Manifold,refs=[],keep=o=>{refs.push(o);return o};
  function shape(k){
   const [v,t]=parts[k];return keep(new M(new solids.Mesh({numProp:3,vertProperties:new Float32Array(v),triVerts:new Uint32Array(t)})))
  }
  function cube(x,y,z,w,h,d){return keep(keep(M.cube([w,h,d])).translate([x,y,z]))}
  function cylinder(x,y,z,r,h){return keep(keep(M.cylinder(h,r,r,48)).translate([x,y,z]))}
  function metal(r,g,z,top){
   const [x,y]=pos(r),radius=r.C/2+g;
   if(rectangular(r))return cube(x-radius,y-r.E/2-g,z,2*radius,r.E+2*g,top-z);
   if(r.kind==='round')return cylinder(x,y,z,radius,top-z);
   const [u,v]=[[W-tx(),y],[-tx(),y],[x,-ty()],[x,H-ty()]][r.edge];
   const disk=cylinder(x,y,z,radius,top-z);
   const bar=cube(Math.min(x,u)-(x===u?radius:0),Math.min(y,v)-(y===v?radius:0),z,
    x===u?2*radius:Math.abs(u-x),y===v?2*radius:Math.abs(v-y),top-z);
   return keep(disk.add(bar))
  }
  function show(o,col,opacity=1){
   if(o.isEmpty())return;
   const {vertProperties,triVerts}=o.getMesh();
   const g=indexed(vertProperties,Array.from(triVerts));g.computeVertexNormals();
   const m=mesh(model,g,col);
   if(opacity<1)Object.assign(m.material,{opacity,transparent:true,depthWrite:false});
   return m
  }
  const hit=(a,b)=>keep(a.intersect(b)).volume()>.00001;
  try{
   const base=shape('directBase'),lid=shape('directCover'),wide=shape('flexWide'),tip=shape('flexTip'),antenna=shape('antenna');
   const board=cube(25.2,-137,6.45,80,43,6.2),floor=keep(base.intersect(cube(-100,-180,1,230,110,2.5)));
   const obstacles=[wide,tip,lid,antenna,board];
   const slot=cube(-77,-155,-1,145,10,20);
   const screws=[[-83.5,-143],[107.01,-143.3],[15.71,-90],[107.01,-90]].map(([x,y])=>cylinder(x,y,0,1.1,15));
   const panel=keep(cube(-tx(),-ty(),-3,W,H,3).subtract(cube(-77,-155,-4,145,10,5)));
   let result=base;
   const fixes=[],blocked=[],collisions=[],markers=[];
   for(const [j,r] of rivets.entries()){
    const real=metal(r,0,0,r.D),cut=metal(r,Gap,-.2,r.D+.4);
    const clash=hit(real,base),near=hit(cut,base);
    const protectedZone=obstacles.some(o=>hit(cut,o));
    if(clash||protectedZone)collisions.push(j);
    let issue='';
    if(hit(slot,cut))issue='Passage de nappe à dégager.';
    else if(screws.some(o=>hit(o,real)))issue='Obstacle dans l’axe d’une vis du capot.';
    else if(protectedZone)issue='Nappe, antenne, carte ou capot dans la zone de sécurité.';
    else if(near){
     if(r.D+.4>3.45)issue='Obstacle trop haut pour un évidement sous la semelle.';
     else{
      // Keep at least 1.2 mm above the pocket without covering openings in the floor.
      const rise=Math.max(0,r.D+.4+1.2-3.5);
      let candidate=result;
      if(rise>0){
       const pad=keep(keep(floor.intersect(metal(r,Gap+1,0,4))).translate([0,0,rise]));
       if(obstacles.some(o=>hit(pad,o)))issue='Renfort impossible à cet emplacement.';
       else candidate=keep(candidate.add(pad))
      }
      for(const j of fixes)candidate=keep(candidate.subtract(markers[j].cut));
      candidate=keep(candidate.subtract(cut));
      const bodies=candidate.decompose();refs.push(...bodies);
      if(!issue&&(bodies.length!==1||candidate.status()!=='NoError'||hit(candidate,cut)))issue='Évidement non validé.';
      if(!issue){result=candidate;fixes.push(j)}
     }
    }
    if(issue)blocked.push([j,issue]);
    markers.push({real,cut,issue,near,clash})
   }
   // The approved pocket also clears a backing slot shifted 4 mm to the right.
   if(profile===2&&fixes.length===1)result=shape('base290');
   const underside=mode===3;
   for(const m of markers){
    if(m.near&&!m.issue&&hit(result,m.cut))throw Error('Residual overlap');
   }
   if(!adapt)setExport(null,'Sélectionne Adapté pour télécharger le kit.');
   else if(!blocked.length){
    const base=result.getMesh();
    setExport({base:{vertProperties:base.vertProperties.slice(),triVerts:base.triVerts.slice()},depths:fixes.map(j=>rivets[j].D-.1),settings:structuredClone(state)},
     fixes.length?'X1C · PETG · supports localisés sous les évidements du 3MF.':'Aucun évidement nécessaire pour les cotes saisies.')
   }
   if(view.hidden){valid=!blocked.length;return}
   if(!underside){
    show(panel,0xcda879);
    show(wide,0xf09122);show(tip,0xf09122);show(antenna,0x1e2935);
    box(model,80,43,1.6,65.2,-115.5,7.25,0x233d47);
    box(model,35,5,2,48.91,-135.5,9,0xfff9df);
    box(model,19,24,2.9,91,-108,9.45,0x142331);
    box(model,10,9,4,91,-94.8,10,0xc8d3d8);
    for(const x of [37,49,61,73])box(model,7,7,4,x,-111,10,0x45535e);
    const wire=new T.CatmullRomCurve3(parts.route.map(a=>new T.Vector3(...a)));
    mesh(model,new T.TubeGeometry(wire,80,.59,12,false),0x111921);
    for(const a of [parts.route[0],parts.route.at(-1)])box(model,2.5,2.5,1.2,...a,0xe2af4c);
    box(model,16,19,1,91,-108,13,0xc3cdd0);
    for(const o of ['key0','key1','key2','key3','slider','lens']){
     const g=controlParts[o].geometry.clone();mesh(model,g,controlParts[o].material.color).position.set(16.21,-128.8,.5)
    }
   }
   const shell=show(adapt?result:base,0x183f61);
   if(adapt&&fixes.length){
    const g=shell.geometry,attr=g.attributes.position,colors=[];
    for(let i=0;i<attr.count;i+=3){
     const Z=[0,1,2].map(j=>attr.getZ(i+j));
     const cutSurface=fixes.some(j=>Math.abs(Math.max(...Z)-rivets[j].D-.4)<.001);
     const c=new T.Color(cutSurface?0x00b8a8:0x183f61);
     for(let j=0;j<3;j++)colors.push(c.r,c.g,c.b)
    }
    g.setAttribute('color',new T.Float32BufferAttribute(colors,3));shell.material.color.set(0xffffff);shell.material.vertexColors=true
   }
   markers.forEach(({real,cut,issue,near,clash},j)=>{
    const r=rivets[j],[x,y]=pos(r),color=issue||(!adapt&&clash)?0xe3432f:!adapt&&near?0xffac20:0x00a89a;
    const ring=keep(cut.intersect(base));
    if(!underside){
     const bar=show(real,0xa0adb4);
     const head=show(cylinder(x,y,r.D,Math.min(r.C*.35,4.5),.05),color);
     for(const m of [head,bar]){m.userData.rivet=j;targets.push(m)}
     if(rectangular(r)){
      const a=r.C/2+Gap,b=r.E/2+Gap;
      const edges=new T.BufferGeometry().setFromPoints([[-a,-b],[a,-b],[a,b],[-a,b]].map(([u,v])=>new T.Vector3(x+u,y+v,r.D+.12)));
      const border=new T.LineLoop(edges,new T.LineBasicMaterial({color,depthTest:false}));
      border.renderOrder=5;model.add(border);
     }else{
     const hoop=mesh(model,new T.TorusGeometry(r.C/2+Gap,.48,8,64),color);
     hoop.position.set(x,y,r.D+.12);hoop.material.depthTest=false;hoop.renderOrder=5;
     }
    }
    if(!ring.isEmpty()&&(!underside||!adapt||issue)){
     const marker=show(ring,color,.8);
     marker.material.depthTest=false;marker.renderOrder=4
    }
   });
   const idx=state.selected,r=current(),which=markers[idx];
   const status=blocked.length?'bad':!adapt&&collisions.length?'bad':!adapt&&fixes.length?'warn':'ok';
   const title=blocked.length?'Conflit à résoudre':!r?'Socle sans encoche':fixes.length?(adapt?fixes.length+' encoche'+(fixes.length>1?'s':'')+' en aperçu':collisions.length?'Collision détectée':'Marge insuffisante'):'Aucun contact détecté';
   const detail=blocked.length?label(rivets[blocked[0][0]],blocked[0][0])+' · '+blocked[0][1]:!r?'Aucune fixation renseignée. Contrôle le contour sur le fond avant de découper.':!which.near?label(r,idx)+' · hors du socle et de sa marge.':adapt?label(r,idx)+' · retrait de '+(Math.max(0,r.D-.1)).toFixed(2).replace('.',',')+' mm sous le socle. Jeu vertical de 0,4 mm.'+(r.D>1.9?' Renfort intérieur pour garder 1,2 mm de matière.':''):which.clash?'L’obstacle touche le socle. Compare avec la vue adaptée.':'L’obstacle empiète sur la marge latérale.';
   report(status,title,detail);
   $('fitKey').textContent=coverView.visible?(colorCover?'Logo 4 couleurs · AMS':'Logo gravé · PETG bleu marine'):underside?'Dessous · métal masqué':blocked.length?'Rouge · conflit':fixes.length?(adapt?'Turquoise · évidement':'Zone de recouvrement'):r?'Vue arrière · repères des obstacles':'Vue arrière · socle standard';
   $('fitNote').hidden=!(W!==300||H!==400);
   $('fitNote').textContent='Fente à '+String(X).replace('.',',')+' mm de gauche et '+String(Y).replace('.',',')+' mm du bas. Vérifie ton tracé avant de découper.';
   valid=true;draw();
  }catch(e){console.error(e);report('bad','Calcul interrompu','Vérifie les dimensions avant de poursuivre.')}
  finally{for(const o of refs.reverse())o.delete()}
 }
 function choose(j){if(active==='E'&&!rectangular(state.rivets[j]))active=null;state.selected=j;sync();update()}
 fields.forEach(k=>{
  const f=$('fit'+k);f.type='number';f.step='any';f.inputMode='decimal';f.min=0;
  f.onfocus=f.onclick=()=>{
   previewCover(false);
   if(active==='all')return;
   const underside=mode===3;
   active=k;mode=['W','H'].includes(k)?0:2;
   angle=0;elevation=k==='D'?1.12:0;factor=1;
   modes.slice(0,4).forEach(b=>b.setAttribute('aria-pressed',false));
   if(underside)update();else draw()
  };
  f.oninput=()=>{
   personalize();
   const centered=k==='W'&&autoCenter;
   if(k==='X')autoCenter=false;
   owner(k)[k]=f.valueAsNumber;
   if(centered&&Number.isFinite(state.W))$('fitX').value=state.X=state.W/2-77;
   update()
  }
 });
 $('fitPick').onchange=e=>choose(e.target.selectedIndex);
 $('fitEdge').onchange=e=>{personalize();current().edge=e.target.selectedIndex;update()};
 $('fitCenter').onclick=()=>{personalize();autoCenter=true;state.X=state.W/2-77;state.Y=45;sync();update()};
 $('fitAdd').onclick=()=>{
  personalize();
  state.rivets.push({kind:$('fitKind').value,A:null,B:null,C:null,D:null,E:null,edge:0});
  choose(state.rivets.length-1);focus(0);update();$('fitA').focus()
 };
 $('fitDel').onclick=()=>{personalize();state.rivets.splice(state.selected,1);focus(1);choose(0);compare(true)};
 function compare(on){adapt=on;choices.forEach((b,j)=>b.setAttribute('aria-pressed',j===Number(on)));update()}
 choices.forEach((b,j)=>b.onclick=()=>compare(!!j));
 modes.forEach((b,j)=>b.onclick=()=>{if(j<4){focus(j);update()}else{factor=Math.min(6,Math.max(.35,factor*(j===4?.8:1.25)));draw()}});
 const ray=new T.Raycaster(),plane=new T.Plane(new T.Vector3(0,0,1),0);
 function pointer(e){
  const rect=canvas.getBoundingClientRect();
  ray.setFromCamera(new T.Vector2((e.clientX-rect.left)*2/rect.width-1,1-(e.clientY-rect.top)*2/rect.height),camera);
  return ray.ray.intersectPlane(plane,new T.Vector3())
 }
 canvas.onpointerdown=e=>{
  if(!valid)return;
  canvas.setPointerCapture(e.pointerId);
  const start=pointer(e),j=ray.intersectObjects(targets,false)[0]?.object.userData.rivet;
  if(j!=null){locked=current()?pos(current()):null;choose(j)}
  drag={j,start,x:e.clientX,y:e.clientY,...current()}
 };
 canvas.onpointermove=e=>{
  if(!drag)return;
  if(drag.j==null){
   angle-=(e.clientX-drag.x)*.008;elevation=Math.max(-1.35,Math.min(1.35,elevation+(e.clientY-drag.y)*.008));
   drag.x=e.clientX;drag.y=e.clientY;draw();return
  }
  const pt=pointer(e);
  if(!pt||!drag.start)return;
  const r=current();
  personalize();
  r.A=Math.max(0,Math.min(state.W,Math.round((drag.A+drag.start.x-pt.x)*10)/10));
  r.B=Math.max(0,Math.min(state.H,Math.round((drag.B-drag.start.y+pt.y)*10)/10));
  $('fitA').value=r.A;$('fitB').value=r.B;update()
 };
 canvas.onlostpointercapture=canvas.onpointerup=canvas.onpointercancel=()=>{drag=locked=null;draw()};
 canvas.onwheel=e=>{e.preventDefault();factor=Math.min(6,Math.max(.35,factor*Math.exp(-e.deltaY*.001)));draw()};
 new ResizeObserver(draw).observe(view);
 function toggle(){
  ui.classList.toggle('batteryMode',battery);
  $('batteryInfo').hidden=!battery;
  view.hidden=ui.hidden||battery;
  if(!ui.hidden&&battery)select(11);
  const badge=document.querySelector('.brand span');
  if(badge)badge.textContent=view.hidden?'30 × 40 cm':state.W+' × '+state.H+' mm';
  if(view.hidden)return;
  if(!render3d){
   try{render3d=new T.WebGLRenderer({canvas,antialias:true,alpha:true});render3d.setPixelRatio(Math.min(2,devicePixelRatio))}
   catch{return report('bad','WebGL indisponible','Ouvre le simulateur dans un navigateur avec accélération graphique.')}
  }
  sync();focus(mode);compare(adapt)
 }
 new MutationObserver(toggle).observe(ui,{attributes:true,attributeFilter:['hidden']});
 toggle();
 if(view.hidden)update();
 return ()=>({
  ready:!!prepared&&valid&&adapt,
  custom:profile!==0,
  size:state.W+' × '+state.H+' mm',
  label:profile===2?'Encoche rivet droit':prepared?.depths.length?prepared.depths.length+' encoche'+(prepared.depths.length>1?'s':''):'Sans encoche',
  geometry:()=>indexed(prepared.base.vertProperties,Array.from(prepared.base.triVerts)),
  file:(kind,preview)=>exportFit(kind,true,preview)
 })
}
frameSelection=fitSimulator();
listFiles();
