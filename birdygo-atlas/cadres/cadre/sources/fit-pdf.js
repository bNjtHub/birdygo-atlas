// A4 landscape in millimetres. Keep the 1:1 slot on paper even for off-centre layouts.
function fitTemplate({W,H,X,Y,Gap,rivets,selected},outline,footprint,preview){
 const num=n=>String(+n.toFixed(4)),mm=n=>num(n).replace('.',',');
 const originX=Math.min(95-X,Math.max(25-X,148.5-W/2));
 const ox=originX+X,oy=Math.min(20,70-Y),bottom=oy+Y;
 const ink='0.07 0.16 0.25',blue='0.01 0.41 0.44',orange='0.76 0.24 0.07',grey='0.43 0.51 0.52';
 const commands=['2.83464567 0 0 2.83464567 0 0 cm'];
 // Draw the preview from the same millimetre coordinates as the PDF.
 const ctx=preview?.getContext('2d');
 if(ctx){
  preview.width=1782;preview.height=1260;
  ctx.fillStyle='white';ctx.fillRect(0,0,1782,1260);
  ctx.setTransform(6,0,0,-6,0,1260)
 }
 const rgb=col=>'rgb('+col.split(' ').map(v=>Math.round(v*255)).join(',')+')';
 function line(x,y,u,v,col=ink,w=.22){
  if(ctx){
   ctx.strokeStyle=rgb(col);ctx.lineWidth=w;
   ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(u,v);ctx.stroke()
  }
  commands.push(col+' RG '+num(w)+' w '+[x,y].map(num).join(' ')+' m '+[u,v].map(num).join(' ')+' l S')
 }
 function text(x,y,msg,size=3.7,col=ink,bold=false){
  if(ctx){
   ctx.save();ctx.scale(1,-1);ctx.font=(bold?'bold ':'')+size+'px Arial';
   ctx.fillStyle=rgb(col);ctx.fillText(msg,x,-y);ctx.restore()
  }
  const hex=Array.from(msg,c=>c.charCodeAt(0).toString(16).padStart(2,'0')).join('');
  commands.push(col+' rg BT /'+(bold?'B':'R')+' '+num(size)+' Tf '+num(x)+' '+num(y)+' Td <'+hex+'> Tj ET')
 }
 const centered=originX+W/2;
 const centerVisible=centered>13&&centered<284;
 const anchor=centerVisible?centered:ox+72.5;
 const r=rivets[selected];
 const name=(item,j)=>({hook:'Crochet',rect:'Rectangle',round:'Disque'}[item.kind]||'Rivet')+' '+(j+1);
 text(14,196,'BIRDYGO ATLAS     /     USB-C DIRECT     /     VUE ARRIÈRE',3.6,blue,true);
 text(14,186,'Fond '+mm(W)+' × '+mm(H)+' mm   ·   Socle 201,21 × 89,2 mm',5.4,ink,true);
 text(14,179,'A4 paysage à 100 % sans ajustement. Vérifier le témoin de 100 mm.',3.5);
 line(182,185,282,185,blue,.35);
 for(let i=0;i<=100;i+=10)line(182+i,185,182+i,185+(i%50?3:6),blue);
 text(221,192,'100 mm',4,blue,true);
 line(14,175,283,175,grey);
 text(14,169,'Fente · 145 × 10 mm',3.8,orange,true);
 text(14,163,'Gauche '+mm(X)+' mm   /   Droite '+mm(W-X-145)+' mm',3.4);
 text(14,157,'Bas '+mm(Y)+' mm   /   Haut à '+mm(Y+10)+' mm',3.4);
 text(98,169,r?name(r,selected)+' · centre':'Socle standard',3.8,blue,true);
 if(r){
  text(98,163,'A  Droite '+mm(r.A)+' mm    B  Bas '+mm(r.B)+' mm',3.4);
  text(98,157,'C  '+mm(r.C)+' mm    D  '+mm(r.D)+' mm'+(r.E?'    E  '+mm(r.E)+' mm':''),3.4)
 }
 if(!r){
  text(98,163,'Contrôler les obstacles sur le fond.',3.4);
  text(98,157,'Aucune fixation modélisée.',3.4)
 }
 text(200,169,r?'Marge latérale · '+mm(Gap)+' mm':'Positionnement',3.8,blue,true);
 line(200,164,211,164,ink,.5);text(214,163,'Socle · ne pas découper',3.4);
 ctx?.setLineDash([2,1]);commands.push('[2 1] 0 d');line(200,158,211,158,blue,.35);ctx?.setLineDash([]);commands.push('[] 0 d');
 text(214,157,r?'Appui sous le socle':'Milieu du fond',3.4);
 text(14,150,'Ouvrir uniquement la fente orange dans le papier. Tester à blanc, hors tension, avant de découper le fond.',3.5,orange,true);
 line(14,146,283,146,grey);
 // The direct base uses slot corner (-77, -155) and a 0.5 mm adhesive layer.
 function contour(paths,col,width){
  for(const loop of paths){
   if(ctx){
    ctx.strokeStyle=rgb(col);ctx.lineWidth=width;ctx.beginPath();
    for(const [x,y] of loop)ctx.lineTo(ox+77+x,bottom+155+y);
    ctx.closePath();ctx.stroke()
   }
   commands.push(col+' RG '+width+' w');
   loop.forEach(([x,y],i)=>commands.push(num(ox+77+x)+' '+num(bottom+155+y)+(i?' l':' m')));
   commands.push('h S')
  }
 }
 ctx?.setLineDash([1.5,1]);commands.push('q [1.5 1] 0 d');
 if(r)contour(footprint,blue,.32);
 commands.push('Q');
 ctx?.setLineDash([]);contour(outline,ink,.42);
 ctx?.setLineDash([2,1]);commands.push('[2 1] 0 d');
 line(anchor,Math.max(oy,12),anchor,bottom,blue,.17);
 ctx?.setLineDash([]);commands.push('[] 0 d');
 text(anchor>220?anchor-45:anchor+2,Math.max(oy,12)+3,centerVisible?'Milieu du fond':mm(X+72.5)+' mm de gauche',3.2,blue,true);
 if(oy<12)text(14,13,'Reporter les distances depuis les bords du fond. Le bas du fond est hors du gabarit.',3.3,blue,true);
 for(const [j,item] of rivets.entries()){
  const x=originX+W-item.A,y=oy+item.B;
  const radius=item.C/2;
  if(ctx){ctx.save();ctx.beginPath();ctx.rect(9,10,279,134);ctx.clip()}
  commands.push('q 9 10 279 134 re W n');
  if(item.E){
   if(ctx){ctx.lineWidth=.3;ctx.strokeStyle=rgb(blue);ctx.strokeRect(x-radius,y-item.E/2,item.C,item.E)}
   commands.push(blue+' RG .3 w '+[x-radius,y-item.E/2,item.C,item.E].map(num).join(' ')+' re S')
  }else{
  const [dx,dy]=[[1,0],[-1,0],[0,-1],[0,1]][item.edge];
  if(item.kind!=='round')for(const sign of [-1,1]){
   const a=x+sign*dy*radius,b=y+sign*dx*radius;
   line(a,b,a+dx*297,b+dy*210,grey,.25)
  }
  for(let i=0;i<48;i++){
   const a=i*Math.PI/24,b=a+Math.PI/24;
   line(x+radius*Math.cos(a),y+radius*Math.sin(a),x+radius*Math.cos(b),y+radius*Math.sin(b),blue,.23)
  }
  }
  ctx?.restore();commands.push('Q');
  if(x<10||x>287||y<10||y>142)continue;
  line(x-3,y,x+3,y,blue,.3);line(x,y-3,x,y+3,blue,.3);
  text(x>257?x-29:x+4,y-1,name(item,j),3.1,blue,true)
 }
 // Keep the rectangular paper cut distinct from the rounded slot in the base.
 if(ctx){
  ctx.strokeStyle='white';ctx.lineWidth=.85;ctx.strokeRect(ox,bottom,145,10);
  ctx.strokeStyle=rgb(orange);ctx.lineWidth=.4;ctx.strokeRect(ox,bottom,145,10)
 }
 const slot=num(ox)+' '+num(bottom)+' 145 10 re S';
 commands.push('1 1 1 RG .85 w '+slot,orange+' RG .4 w '+slot);
 text(ox+7,bottom+3.6,'PASSAGE DE NAPPE     145 × 10 mm',3.65,orange,true);
 if(oy>=12){
  if(Y>=38){
   const y=bottom-25,left=ox-12,right=ox+189.21;
   line(left,y,right,y,grey);
   for(const a of [left,right])line(a,y-2,a,y+2,grey);
   text(ox+71,y+1.4,'201,21 mm',3.3,ink,true);
   if(left>46)text(13,y-1,'Bord à '+mm(X-12)+' mm',3.1,ink,true);
   if(right<248)text(right+3,y-1,'Bord à '+mm(W-X-189.21)+' mm',3.1,ink,true)
  }
  const x=ox-18;
  line(x,oy,x,bottom,grey);line(x-3,bottom,x+3,bottom,grey);
  text(Math.max(10,x-8),oy+Y/2,mm(Y)+' mm',3.5,ink,true);
  ctx?.setLineDash([3,1.5]);commands.push('[3 1.5] 0 d');line(0,oy,297,oy,blue,.35);ctx?.setLineDash([]);commands.push('[] 0 d');
  text(26,oy+3,'BAS DU FOND',3.2,blue,true);
  if(W<297&&centered===148.5)text(182,oy+3,'Laisser dépasser '+mm((297-W)/2)+' mm de chaque côté.',3.2,blue,true);
  for(const sign of [-1,1]){
   const y=oy+sign*2;
   for(let i=0;i<24;i++){
    const a=i*Math.PI/12,b=a+Math.PI/12;
    line(15+1.5*Math.cos(a),y+1.5*Math.sin(a),15+1.5*Math.cos(b),y+1.5*Math.sin(b),blue,.4)
   }
   line(16.3,oy+sign*1.45,23,oy-sign*2,blue,.4)
  }
  for(let i=12;i<274;i+=4)if(i<94||i>188)line(i,6,i+oy-9,oy-3,'0.62 0.74 0.75',.2);
  text(108,Math.max(7,oy/2),'BANDE À RETIRER SUR LE PAPIER',4,blue,true)
 }
 const stream=commands.join('\n')+'\n';
 const objects=['<< /Type /Catalog /Pages 2 0 R /ViewerPreferences << /PrintScaling /None >> >>',
  '<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
  '<< /Type /Page /Parent 2 0 R /MediaBox [0 0 841.88976 595.27559] /Resources << /Font << /R 4 0 R /B 5 0 R >> >> /Contents 6 0 R >>',
  ...['Helvetica','Helvetica-Bold'].map(font=>'<< /Type /Font /Subtype /Type1 /BaseFont /'+font+' /Encoding /WinAnsiEncoding >>'),
  '<< /Length '+stream.length+' >>\nstream\n'+stream+'endstream'];
 let pdf='%PDF-1.5\n',xref='xref\n0 7\n0000000000 65535 f \n';
 objects.forEach((v,i)=>{xref+=String(pdf.length).padStart(10,'0')+' 00000 n \n';pdf+=(i+1)+' 0 obj\n'+v+'\nendobj\n'});
 return strToU8(pdf+xref+'trailer\n<< /Size 7 /Root 1 0 R >>\nstartxref\n'+pdf.length+'\n%%EOF\n')
}
