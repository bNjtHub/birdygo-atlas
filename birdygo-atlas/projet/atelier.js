// The loader is inline in the page. Drop it when the workshop is ready, or when a script fails.
const hideLoader = () => document.querySelector('#loader')?.remove();
addEventListener('error', hideLoader);
addEventListener('unhandledrejection', hideLoader);

// The same navigation wraps both offline editors. Their own controls drive the 3D scene.
function startWorkshop(parts) {
  hideLoader();
  const panel = document.querySelector('aside');
  const steps = [...panel.querySelectorAll('.tabs button')];
  const stepNames = steps.map(step => step.dataset.originalLabel || step.textContent);
  const paging = document.querySelector('.paging');
  const preview = document.querySelector('#expandPanel');
  const views = document.querySelectorAll('nav button');
  const hashes = steps.map(step => step.dataset.hash);
  const parentOf = step => steps.findIndex(other => other.getAttribute('aria-controls') === step.dataset.parent);
  const mainSteps = steps.filter(step => !step.dataset.parent).length;
  let current = 0;
  let expandedFiles = false;
  const frame = !!parts().sheets;
  document.addEventListener('atlas-language', () => {
    if (frame) document.querySelectorAll('#patterns .leaves img').forEach((img,index) => {
      const {doc,i,png} = parts().sheets[index];
      img.src = sheetImage(doc,i,png);
    });
    if (hashes[current] === 'gabarits') refreshGuide(true);
  });
  const refreshGuide = frame ? cuttingGuide(parts) : stationGuide(parts);
  if(frame){
    document.getElementById('fitExports').closest('details').hidden=true;
    document.getElementById('directView').onclick=()=>change(hashes.indexOf('mon-cadre'));
    document.getElementById('directView').textContent='Modifier les dimensions';
  }

  steps.forEach((step, index) => {
    if (index < mainSteps) return;
    const row = document.createElement('button');
    row.className = 'row';
    row.textContent = stepNames[index];
    row.onclick = () => step.click();
    const parent = document.getElementById(step.dataset.parent);
    const views = parent.querySelector('hr:has(+ small + nav)');
    if (views) views.before(row);
    else parent.append(row);
  });
  const viewsRow = panel.querySelector('.views');
  viewsRow.onclick = () => viewsRow.setAttribute('aria-expanded', String(viewsRow.getAttribute('aria-expanded') !== 'true'));

  function sync(index) {
    current = index;
    const parent = parentOf(steps[index]);
    if (parent >= 0) steps[parent].classList.add('active');
    const hash = hashes[index];
    if(hash==='gabarits')refreshGuide();
    if(hash==='impression'&&!frame){
      const state=parts();
      document.getElementById('layers').textContent=(state.tpuSeal?'Joints et passe-câbles':'Passe-câbles')+' · TPU 95A sur bobine externe, hors AMS. Plateau séparé, remplissage 100 %.';
      document.querySelectorAll('#tips [data-ams]').forEach(el=>el.hidden=!state.ams);
    }
    if(hash!=='montage')panel.querySelectorAll('[data-view].active').forEach(el=>el.classList.remove('active'));
    if (hash === 'fichiers' && matchMedia('(max-width:750px),(max-height:520px)').matches) {
      if (preview.getAttribute('aria-pressed') !== 'true') {
        preview.click();
        expandedFiles = true;
      }
    } else if (expandedFiles) {
      if (preview.getAttribute('aria-pressed') === 'true') preview.click();
      expandedFiles = false;
    }
    const url = new URL(location.href);
    url.hash = hash;
    if (location.href !== url.href) history.replaceState(null, '', url);
    for (const link of panel.querySelectorAll('.models a')) link.hash = hash;
    const back = paging.querySelector('.back');
    const next = paging.querySelector('.next');
    back.hidden = !index;
    next.hidden = index === mainSteps - 1;
    paging.querySelector('a').hidden = !next.hidden;
    next.textContent = parent >= 0 ? 'Terminé' : next.hidden ? '' : stepNames[index + 1] + ' →';
    panel.scrollTop = 0;
  }
  function change(index) {
    steps[index].click();
    steps[index].focus({preventScroll:true});
  }
  steps.forEach((step, index) => step.addEventListener('click', () => sync(index)));
  const upward = () => parentOf(steps[current]);
  paging.querySelector('.back').onclick = () => change(upward() >= 0 ? upward() : current - 1);
  paging.querySelector('.next').onclick = () => change(upward() >= 0 ? upward() : current + 1);
  for (const button of panel.querySelectorAll('[data-view]')) {
    button.onclick = () => {
      if (preview.getAttribute('aria-pressed') === 'true') preview.click();
      views[Number(button.dataset.view)].click();
      if(button.hasAttribute('data-groove'))document.querySelector('#seatControls button').click();
      for (const other of panel.querySelectorAll('[data-view]')) other.classList.toggle('active', other === button);
    };
  }
  function followHash() {
    const index = hashes.indexOf(location.hash.slice(1));
    if (index >= 0) steps[index].click();
  }
  window.addEventListener('hashchange', followHash);
  followHash();

  downloadGallery(parts);
}

function englishSheets() {
  return document.documentElement.lang === 'en';
}

function englishSheet(doc) {
  const names = {
    'Guide-cadre-A4.pdf':'Frame-guide-A4',
    'Passe-partout-A4.pdf':'Window-mount-A4',
    'Gabarit-USB-C-A4.pdf':'USB-C-template-A4',
    'Joint-EPDM-A4.pdf':'EPDM-gasket-A4'
  };
  return '/atlas/print-en/' + names[doc.name];
}

function sheetImage(doc,i,png) {
  return englishSheets() ? englishSheet(doc)+'-'+(i+1)+'.png' : 'data:image/png;base64,'+png;
}

// Both the canvas and the PDF use this text before drawing at the original coordinates.
function englishDrawing(text) {
  const labels = {
    'BIRDYGO ATLAS     /     USB-C DIRECT     /     VUE ARRIÈRE':'BIRDYGO ATLAS     /     DIRECT USB-C     /     REAR VIEW',
    'A4 paysage à 100 % sans ajustement. Vérifier le témoin de 100 mm.':'A4 landscape at 100%, no scaling. Check the 100 mm scale bar.',
    'Fente · 145 × 10 mm':'Slot · 145 × 10 mm',
    'Socle standard':'Standard base',
    'Contrôler les obstacles sur le fond.':'Check the board for obstacles.',
    'Aucune fixation modélisée.':'No fasteners modelled.',
    'Positionnement':'Alignment',
    'Socle · ne pas découper':'Base · do not cut',
    'Appui sous le socle':'Support under base',
    'Milieu du fond':'Board centre',
    'Ouvrir uniquement la fente orange dans le papier. Tester à blanc, hors tension, avant de découper le fond.':'Cut only the orange slot in the paper. Test the fit with power off before cutting the board.',
    'Reporter les distances depuis les bords du fond. Le bas du fond est hors du gabarit.':'Measure from the board edges. The bottom edge is outside the template.',
    'PASSAGE DE NAPPE     145 × 10 mm':'RIBBON SLOT     145 × 10 mm',
    'BAS DU FOND':'BOARD BOTTOM',
    'BANDE À RETIRER SUR LE PAPIER':'REMOVE THIS PAPER STRIP'
  };
  return labels[text] ?? text.replace(/(\d),(?=\d)/g,'$1.')
    .replace('Fond ','Board ').replace('Socle ','Base ')
    .replace('Gauche ','Left ').replace('Droite ','Right ')
    .replace('Bas ','Bottom ').replace('Haut à ','Top at ')
    .replace('Crochet ','Hook ').replace('Disque ','Disc ')
    .replace('Marge latérale','Side clearance').replace(' de gauche',' from left')
    .replace('Bord à ','Edge at ').replace('Laisser dépasser ','Overhang ').replace(' de chaque côté.',' each side.');
}

// The original sheet selector still synchronizes the preview, instructions and PDF.
function cuttingGuide(parts) {
  const sheets=parts().sheets;
  const panel = document.getElementById('patterns');
  const select = document.getElementById('sheetPage');
  const link = document.getElementById('sheetLink');
  const note = document.getElementById('sheetNote');
  const paper = document.getElementById('paper');
  const names = ['Nappe USB-C directe', 'Passe-partout', 'Nappe avec batterie', 'Socle avec batterie',
    'Haut gauche', 'Haut droite', 'Bas gauche', 'Bas droite'];
  const start = sheets.findIndex(sheet => sheet.doc.pages.length === 4);
  if (start !== 4 || sheets.length !== names.length) return ()=>{};
  panel.classList.add('cutting');
  panel.querySelector('label[for=sheetPage]').hidden = select.hidden = true;
  panel.querySelector('p:last-child').remove();
  const picker = document.createElement('div');
  picker.innerHTML = `
    <div class="formats" role="group" aria-label="Document A4">
      <button>Fond du cadre</button><button>Passe-partout</button>
    </div>
    <div class="leaves" role="group" aria-label="Feuille à afficher"></div>`;
  note.before(picker);
  note.setAttribute('aria-live','polite');
  const tabs = picker.querySelectorAll('.formats button');
  const list = picker.querySelector('.leaves');
  const pages = sheets.map(({doc,png,i},index) => {
    const button = document.createElement('button');
    const scale = (index===1 || index===2) ? 'Plan réduit' : 'Taille réelle';
    button.innerHTML = `<img alt=""><span>${names[index]}<span>Feuille ${i+1} · ${scale}</span></span>`;
    button.firstChild.src = sheetImage(doc,i,png);
    button.onclick = () => choose(index);
    list.append(button);
    return button;
  });
  const pager = document.createElement('div');
  pager.className = 'paperNav';
  pager.innerHTML = '<button aria-label="Feuille précédente">‹</button><span></span><button aria-label="Feuille suivante">›</button>';
  paper.after(pager);
  const [prev,count,next] = pager.children;
  let visible=[];
  prev.onclick = () => choose(visible[visible.indexOf(select.selectedIndex)-1]);
  next.onclick = () => choose(visible[visible.indexOf(select.selectedIndex)+1]);
  const last = [0,1];
  tabs.forEach((tab,i) => tab.onclick = () => choose(last[i]));
  function choose(index) {
    const tiled = index >= start;
    const mount = tiled||index===1;
    visible=mount?[1,4,5,6,7]:parts().battery?[2,3]:[0];
    const {doc,i} = sheets[index];
    last[Number(mount)] = index;
    select.selectedIndex = index;
    select.dispatchEvent(new Event('change'));
    tabs.forEach((tab,k) => tab.setAttribute('aria-pressed',k===Number(mount)));
    list.classList.toggle('tiled',mount);
    pages.forEach((button,k) => {
      button.hidden = !visible.includes(k);
      button.setAttribute('aria-pressed',index===k);
    });
    const n=visible.indexOf(index);
    count.textContent=names[index]+' · '+(n+1)+' / '+visible.length;
    prev.disabled=n===0;
    next.disabled=n===visible.length-1;
    pager.hidden=list.hidden=visible.length===1;
    if(index===0)return;
    if (tiled) note.textContent = 'Imprime les 4 feuilles A4 à 100 %, sans ajustement. Vérifie les barres de 100 mm, puis aligne les croix avec 20 mm de recouvrement. Fenêtre de 201 × 268 mm.';
    else if (index===1) note.textContent = 'Reporte les cotes sur le carton. Pour découper à taille réelle, utilise le patron en 4 feuilles A4.';
    else if (index===3) note.textContent = 'Imprime à 100 %, sans ajustement. Vérifie la barre de 100 mm. Les croix servent à aligner le socle, sans perçage.';
    link.textContent = tiled?'Ouvrir le patron PDF · 4 pages':'Ouvrir le guide PDF · 3 pages';
  }
  return (keepPage=false)=>{
    if (keepPage) return choose(select.selectedIndex);
    document.getElementById('directView').hidden=parts().battery;
    last[0]=parts().battery?2:0;
    last[1]=1;
    choose(last[0]);
  };
}

function stationGuide(parts){
  const panel=document.getElementById('patterns');
  const tests=document.createElement('div');
  tests.innerHTML='<h2>Vérifier les ajustements</h2><p>Teste la pince, les rails et les passe-câbles à taille réelle avant d’imprimer le boîtier.</p>';
  tests.append(document.getElementById('clipTest'),document.getElementById('plate'));
  const extras=document.createElement('details');
  extras.innerHTML='<summary>Essais individuels</summary>';
  for(const [name,title] of [['Gabarits-PETG.3mf','Plateau PETG · 3MF'],['Test-pince.stl','Pince · STL'],['Test-ESP32.stl','Carte · STL'],['Test-PETG-passe-cables.stl','Passe-câbles · STL']]){
    const button=document.createElement('button');
    button.textContent=title;
    button.onclick=()=>parts().save(name,'test');
    extras.append(button);
  }
  tests.append(extras);
  const joint=document.createElement('div');
  joint.innerHTML='<h3>Joint de façade</h3><p>Imprime les deux profils à plat. Essaie-les un par un dans la rainure.</p>';
  joint.append(document.getElementById('patternTpu'));
  const paper=document.getElementById('paper');
  const foam=document.createElement('div');
  foam.innerHTML='<h3>Joint en mousse EPDM</h3>';
  for(const id of ['sheetPage','sheetNote','sheetLink','sheetZoom'])foam.append(document.getElementById(id));
  foam.querySelector('select').hidden=true;
  panel.replaceChildren(tests,joint,foam);
  document.getElementById('tips').querySelector('ol').remove();
  return ()=>{
    const state=parts();
    joint.hidden=!state.tpuSeal;
    foam.hidden=paper.hidden=state.tpuSeal;
    if(state.tpuSeal)state.previewPart(8);
    else document.getElementById('sheetPage').dispatchEvent(new Event('change'));
  };
}

// Keep the editors' export handlers and use their current selection as the catalogue.
function downloadGallery(parts) {
  const panel = document.querySelector('#downloads');
  const files = panel.querySelector('#files');
  const station = panel.querySelector('#x1c');
  const extra = station || panel.querySelector('#combos');
  const gallery = document.createElement('div');
  gallery.className = 'catalogue';

  panel.querySelector('h2').after(gallery);
  let selected = 'all';
  let renderer;
  const row = (title, detail, ...images) => ({title, detail, images});

  function update() {
    if (panel.hidden) return;
    const source = parts();
    const groups = {all:[], family:[], test:[], STL:[], Plateaux:[], Guides:[]};
    const invalidSpacers = !station && document.getElementById('warning').textContent;
    const kit = station ? source.items() : invalidSpacers ? {} : source.kit();
    const labels = station ? stationLabels(source) : invalidSpacers ? {} : frameLabels(source,kit.selection);
    const buttons = [...files.querySelectorAll('button')];
    if (!extra.hidden) buttons.unshift(...extra.querySelectorAll('button:not([hidden])'));
    const seen = new Set();
    for (const button of buttons) {
      const name = button.id || button.dataset.file || button.textContent;
      const key = name.replace(/\.stl$/, '').replace(/\.3mf$/, '');
      const item = labels[key] || labels[key.split('-')[0]] || row(key.replaceAll('-', ' '), '');
      if (seen.has(item)) continue;
      seen.add(item);
      const group = name.endsWith('.stl') ? 'STL' : /\.(txt|svg)$/.test(name) ? 'Guides' : 'Plateaux';
      groups[group].push({button, item, key});
    }

    gallery.replaceChildren();
    if (invalidSpacers || frameBlocked()) {
      panel.classList.add('illustrated','guided');
      const repair=document.createElement('button');
      const step=invalidSpacers?'groupSize':'fitPanel';
      repair.textContent=invalidSpacers?'Vérifier mes cales →':'Vérifier mon cadre →';
      repair.onclick=()=>document.querySelector('.tabs [aria-controls='+step+']').click();
      gallery.append(repair);
      return;
    }
    function frameBlocked(){return !station && (!buttons.length || (kit.selection&&!kit.selection.ready))}
    if (!buttons.length) {
      gallery.textContent = 'Vérifie les dimensions dans Choisir pour préparer les fichiers.';
      return;
    }
    const cache = new Map();
    const frame = kit.objects;
    const plates = groups.Plateaux;
    const find = key => plates.find(entry => entry.key === key);
    function family(title, detail, keys, images, filename) {
      const members = keys.map(find).filter(Boolean);
      if (!members.length) return;
      const single = members.length === 1;
      const button = single ? members[0].button : document.createElement('button');
      if (station && !single) button.onclick = () => {
        const bundle = {};
        for (const {key,button} of members) {
          const name = button.id === 'jointProject' ? 'Joint-TPU-X1C.3mf' : button.textContent;
          bundle[name] = source.makeFile(name,kit);
        }
        source.download(filename+'.zip',source.zipSync(bundle));
      };
      const format = single ? '3MF' : 'ZIP · '+members.length+' projets 3MF';
      groups.family.push({button,item:row(title,detail+' · '+format,...images)});
    }
    if (station) {
      const inserts = plates.find(entry => entry.key.startsWith('Inserts-'));
      family('Boîtier complet',source.ams?'PETG · 2 plateaux AMS':'PETG · 2 plateaux une couleur',
          ['amsProject','BirdyGo-Atlas-AMS','01-Facade-PETG','02-Cuve-accessoires-PETG'],
          ['face','01-Cuve.stl'],'Boitier-station-PETG');

      const joints = find('jointProject') || find('Joint-TPU-X1C');
      if (inserts && inserts.key.includes('V2-USB-C-Masse')) {
        family('Micro et USB-C + masse','TPU 95A · V2 sans fente',[inserts.key],['04','05']);
        if(joints) groups.family.push(joints);
      } else if (inserts) family(joints?'Passe-câbles et joints':'Passe-câbles','TPU 95A · bobine externe',
          [inserts.key,joints?.key],['04',joints?'09-Joint-TPU.stl':'05'],'Station-TPU');
    } else {
      const foot = source.twin ? 'Pied-lateral' : 'Pied-central';
      const addition = find('05-Rallonge') ? 'Rallonge' : find('Logo-BirdyGo-AMS') ? 'logo' : null;
      family(source.twin?'Deux pieds latéraux':'Pied central',
        addition==='logo'?'PETG · pied et plaque AMS · supports dans les ovales':addition?'PETG · pied et rallonge':source.twin?'PETG · sur le flanc':'PETG · sans logo · supports dans les ovales',
        find('Pied-Logo-X1C')?['Pied-Logo-X1C']:['04-Pied','05-Rallonge','Logo-BirdyGo-AMS'],
        [foot,addition].filter(Boolean),'Pied-central');
      family('Boîtier complet','PETG · '+(source.battery?'Socle batterie et clips':'Socle USB-C direct et gabarit A4')+(!source.battery&&source.colorCover?', capot AMS 4 couleurs':', capot gravé')+', commandes',
        ['01-Socle','02-Capot','06-Commandes-AMS'],[source.battery?'Socle-Xiaomi':'Socle-USB-C',!source.battery&&source.colorCover?'CapotAMS':'Capot'],'Boitier-cadre');
      family('Quatre cales',source.spacer,['03-Cales'],['Cale-bas-droite','Cale-haut-gauche']);
    }
    const pack = document.getElementById('pack');
    const custom = station && (!find('stationProject') || !source.ams);
    if(station) groups.all.push({
      button:pack, key:'kit',
      item:row('Station audio · kit ZIP','PETG et TPU · selon tes réglages','01-Cuve.stl',source.ams?'face':'02-Facade.stl')
    });
    const direct = (action,item) => {
      const button = document.createElement('button');
      button.onclick = action;
      return {button,item};
    };
    if (station) {
      if (!custom) groups.all.push(find('stationProject'));
      groups.STL.push(...groups.Guides.filter(entry=>!source.tpuSeal||!entry.key.endsWith('.svg')));
      groups.Plateaux.push({key:'Casquette-X1C',button:document.getElementById('hoodOnly'),item:labels['Casquette-X1C']});
    } else {
      groups.test.push(direct(()=>document.getElementById('single').click(),
        row('Essayer une cale','PETG · 1 coin inférieur droit · STL','Cale-bas-droite')));
    }
    if(kit.objects){
      panel.classList.add('illustrated','guided');
      frameDownloads(gallery,kit,groups,picture);
      return;
    }
    const separate = plates.filter(({key,button})=>!groups.family.some(entry=>entry.button===button) && !['stationProject','completeProject','Test-pince-X1C','Pied-Logo-X1C'].includes(key));
    if (separate.length) groups.family.push({heading:'Plateaux individuels · 3MF'},...separate);
    const titles = {all:'Tout imprimer',family:'Par ensemble',STL:'STL et notice'};
    const tabs = document.createElement('div');
    tabs.className = 'formats';
    tabs.setAttribute('role','group');
    tabs.setAttribute('aria-label','Format du téléchargement');
    const note = document.createElement('p');
    const cards = document.createElement('div');
    cards.className = 'pieces';
    gallery.prepend(tabs, note, cards);
    const legacy=find('completeProject');
    if(legacy){
      const archive=document.createElement('details');
      archive.innerHTML='<summary>Projet combiné</summary><p>Cadre fixe avec cales PETG. Ce projet ne reprend pas tes mesures.</p>';
      archive.append(legacy.button.cloneNode(true));
      archive.lastChild.removeAttribute('id');
      archive.lastChild.onclick=()=>legacy.button.click();
      gallery.append(archive);
    }
    const hints = {
      all:'Le ZIP suit tes réglages. Ouvre ses 3MF dans Bambu Studio ou utilise les STL séparément.',
      family:'Choisis un ensemble ou retrouve un plateau individuel plus bas.',
      STL:'Un fichier par pièce. Règle la matière et les supports dans ton trancheur.'
    };
    function printInfo(item,key) {
      const id = item.images[0] || '';
      if (!id || key==='kit' || item.detail.includes('papier') || item.detail.includes('SVG')) return '';
      if (key==='stationProject') return 'PETG et TPU · supports sur la casquette';
      if (key==='Casquette-X1C') return '1 pièce · sans supports';
      if ((id==='face'||id==='02-Facade.stl') && item.images.length>1) return '6 pièces · vérifier les supports de la casquette';
      if (id==='01-Cuve.stl' && item.images.includes('03-Casquette.stl')) return '5 pièces · vérifier la casquette';
      if (id==='roof'||id.startsWith('03-')) {
        return 'Vérifier la butée après tranchage';
      }
      if (id==='04' && item.images.length===2) return item.images[1]==='05'?'2 pièces · sans supports':'4 pièces · sans supports';
      if (id.startsWith('09-')) return item.images.length===2?'2 joints · sans supports':'1 joint · sans supports';
      if (id==='Test-pince.stl') return 'Sans supports';
      if (id==='Test-ESP32.stl' && item.images.length>1) return item.title.includes('ZIP')?'7 pièces':'5 pièces';
      if (id==='06-Rail-ESP32-x2.stl') return '2 exemplaires';
      return (item.detail.includes('1 pièce')||item.images.length>1?'':'1 pièce · ')+'Vérifier les supports après tranchage';
    }


    function picture(name) {
      if (name === 'Capot' && source.battery) name = 'CapotBatterie';
      if (!cache.has(name)) {
        const layers = name === 'CapotAMS'
          ? source.amsLid.children.map(m => [m.material.color.getHex(),m.geometry])
          : frame ? (name === 'logo' ? source.badgeParts : [[({Reset:0x19a7b3,'Glissiere-Fourche-V7':0xf4c542,'Glissiere-Capuchon-V9B-3-stries':0xf4c542,CapotBatterie:0xb78c5f,Capot:0x13233a})[name]??(name.startsWith('Touche-')?0xf5f2e7:0x284463),frame[name === 'CapotBatterie'?'Capot':name]]]) : stationLayers(source,name);
        if (!renderer) renderer = new THREE.WebGLRenderer({antialias:true,alpha:true});
        cache.set(name, thumbnail(renderer,layers,name));
      }
      const img = new Image();
      img.src = cache.get(name);
      img.alt = '';
      return img;
    }
    function display(format) {
      selected = format;
      for (const tab of tabs.children) tab.setAttribute('aria-pressed',tab.dataset.format === format);
      note.textContent = hints[format];
      cards.replaceChildren();
      for (const {button,item,key,heading} of groups[format]) {
        if (heading) {
          const label = document.createElement('h3');
          label.textContent = heading;
          cards.append(label);
          continue;
        }
        const detail = [item.detail,printInfo(item,key)].filter(Boolean).join(' · ');
        const card = document.createElement('button');
        card.className = item.detail.includes('papier') ? 'piece paper' : 'piece';
        card.setAttribute('aria-label',item.title+' · '+detail);
        card.title = button.id || !button.textContent ? item.title : button.textContent;
        card.onclick = () => button.click();
        card.disabled = button.disabled;
        const art = document.createElement('span');
        art.className = 'miniature';
        art.textContent = key==='kit'?'ZIP':key?.endsWith('.txt')?'TXT':format==='STL'?'STL':'3MF';
        if (item.images.length && renderer !== false) {
          try {
            art.replaceChildren(...item.images.map(picture));
          }
          catch (error) {
            // Downloads also work on phones without WebGL.
            if (!renderer) renderer = false;
            else console.warn(error);
          }
        }
        const label = document.createElement('span');
        label.textContent = item.title;
        const sub = document.createElement('span');
        sub.textContent = detail;
        label.append(sub);
        card.append(art,label);
        if (!item.images.length || renderer===false) {
          cards.append(card);
          continue;
        }
        const line = document.createElement('div');
        line.className='stationFile';
        const save = document.createElement('button');
        save.textContent='↓';
        save.setAttribute('aria-label','Télécharger · '+item.title);
        save.onclick=card.onclick;
        save.disabled=card.disabled;
        card.setAttribute('aria-label','Voir en 3D · '+item.title);
        card.title='Voir en 3D';
        card.onclick=()=>{
          const [name]=item.images;
          if(item.images.length===1)source.inspectPart(stationLayers(source,name),name);
          else source.previewPart(name==='04'?6:name.startsWith('09-')?8:key==='kit'||key==='stationProject'?0:2);
          for(const other of cards.querySelectorAll('.piece'))other.classList.toggle('showing',other===card);
          requestAnimationFrame(()=>card.scrollIntoView({block:'nearest'}));
        };
        line.append(card,save);
        cards.append(line);
      }
    }
    for (const format of Object.keys(titles)) {
      if (!groups[format].length) continue;
      const tab = document.createElement('button');
      tab.dataset.format = format;
      tab.textContent = titles[format];
      tab.onclick = () => display(format);
      tabs.append(tab);
    }
    display(groups[selected].length ? selected : 'all');
    panel.classList.add('illustrated');
  }
  const changes = new MutationObserver(update);
  changes.observe(files,{childList:true});
  changes.observe(panel,{attributes:true,attributeFilter:['hidden']});
  update();

  function frameLabels({twin,battery,spacer,colorCover},selection) {
    const baseTitle=battery?'Socle batterie':selection?.custom?'Socle personnalisé':'Socle standard';
    const baseDetail=selection?.label||'PETG';
    const foot = twin ? 'Pied-lateral' : 'Pied-central';
    const base = battery ? 'Socle-Xiaomi' : 'Socle-USB-C';
    const labels = {
      'Socle-Pied-X1C':row('Socle et pied','Ensemble en bleu marine · logo à part',base,foot),
      'Pied-Logo-X1C':row('Pied et logo','IEMAI marine · plaque AMS · supports localisés',foot,'logo'),
      'Atlas-Socle-Standard-et-Capot-AMS':row('Socle standard + capot AMS','Sans encoche',base,'CapotAMS'),
      'Atlas-Socle-Encoche-rivet-droit-290x390-et-Capot-AMS':row('Socle avec encoche + capot AMS','Rivet droit · 290 × 390 mm',base,'CapotAMS'),
      '01-Socle':row(baseTitle,baseDetail,base),
      '02-Capot':row(battery?'Capot et deux clips':colorCover?'Capot · logo 4 couleurs':'Capot gravé',battery?'PETG · face gravée dessous':colorCover?'AMS · marine, blanc, turquoise et jaune':'PETG bleu marine',!battery&&colorCover?'CapotAMS':'Capot'),
      '06-Commandes-AMS':row('Commandes EE02','4 poussoirs et glissière · AMS','Reset','Touche-1','Glissiere-Fourche-V7','Glissiere-Capuchon-V9B-3-stries'),
      Reset:row('Reset','PETG turquoise','Reset'),
      'Glissiere-ON-OFF-V7-V9B':row('Glissière ON/OFF','PETG jaune','Glissiere-Fourche-V7','Glissiere-Capuchon-V9B-3-stries'),
      'Glissiere-Fourche-V7':row('Fourche V7','PETG jaune','Glissiere-Fourche-V7'),
      'Glissiere-Capuchon-V9B-3-stries':row('Capuchon V9 B · 3 stries','PETG jaune','Glissiere-Capuchon-V9B-3-stries'),
      '03-Cales':row('Quatre cales',spacer,'Cale-bas-droite','Cale-haut-gauche'),
      '04-Pied':row(twin?'Deux pieds latéraux':'Pied central',twin||battery?'PETG · sur le flanc':'PETG IEMAI · supports dans les ovales',foot),
      '05-Rallonge':row('Rallonge du pied','PETG · version avec batterie','Rallonge'),
      'Logo-BirdyGo-AMS':row('Plaque BirdyGo Atlas','4 couleurs AMS · décor dessous','logo'),
      [base]:row(baseTitle,baseDetail,base),
      [foot]:row(twin?'Pied latéral':'Pied central',twin?'PETG':'PETG',foot),
      Capot:row('Capot gravé','PETG','Capot'), Clip:row('Clip','PETG','Clip'),
      Rallonge:row('Rallonge','PETG','Rallonge')
    };
    for (const k of [1,2,3]) labels['Touche-'+k]=row('Poussoir '+k,'PETG blanc','Touche-'+k);
    for (const y of ['haut','bas']) for (const x of ['gauche','droite']) {
      const name = 'Cale-'+y+'-'+x;
      labels[name] = row('Cale · '+y+' '+x,spacer+' · vue de dos',name);
    }
    return labels;
  }

  function stationLabels({inlays,visorParts,settings}) {
    const diameter = i => ['2,3 mm','3,6 mm + 2,5 mm'][i];
    const seal = row('Joints A et B','TPU 95A · choisir un joint au montage','09-Joint-TPU.stl','09-Joint-TPU-B.stl');
    const shell = row('Boîtier et accessoires','PETG · 2 plateaux AMS','face','roof');
    const labels = {
      stationProject:row('Station complète','4 plateaux · joints A et B inclus','face','01-Cuve.stl'),
      completeProject:row('Cadre et station · version fixe','7 plateaux · joints A et B inclus','face'),
      'Casquette-X1C':row('Casquette seule','PETG une couleur · 1 plateau','03-Casquette.stl'),
      'Test-pince-X1C':row('Gabarit de fixation du micro','PETG · 1 pièce · 3MF X1C','Test-pince.stl'),
      caseProject:row('Boîtier arrière seul','PETG · 1 plateau','01-Cuve.stl'),
      jointProject:seal, 'Joint-TPU-X1C':seal, amsProject:shell, 'BirdyGo-Atlas-AMS':shell,
      '01-Facade-PETG':row('Façade une couleur','PETG','02-Facade.stl'),
      '02-Cuve-accessoires-PETG':row('Boîtier arrière et accessoires','PETG','01-Cuve.stl','03-Casquette.stl'),
      'Gabarits-PETG':row('Essais d’ajustement','PETG · carte, micro et câbles','Test-ESP32.stl'),
      Inserts:row('Passe-câbles','TPU 95A · '+diameter(0)+' et '+diameter(1),'04','05'),
      'Montage.txt':row('Notice de montage','Texte · TXT'),
      'Gabarit-joints.svg':row('Patron du joint','Découpe · SVG','09-Joint-TPU.stl'),
      '04':row('Passe-câble micro','TPU 95A · '+diameter(0),'04'), '05':row('USB-C + masse','TPU 95A · '+diameter(1),'05')
    };
    for (const [key,label] of Object.entries({
      '01-Cuve':'Boîtier arrière','02-Facade':'Façade','03-Casquette':'Casquette','06-Rail-ESP32-x2':'Rail ESP32',
      '08-Plateau-cable':'Plateau du câble','09-Joint-TPU':'Joint A','09-Joint-TPU-B':'Joint B',
      'Test-ESP32':'Essai de la carte','Test-pince':'Gabarit de fixation du micro','Test-PETG-passe-cables':'Essai des câbles'
    })) labels[key] = row(label,key.startsWith('09')?'TPU 95A':key.startsWith('06')?'PETG':'PETG',key+'.stl');
    for (const name of [...inlays,...visorParts]) {
      const [part,,color] = name.slice(0,-4).split('-');
      labels[name.slice(0,-4)] = row(part==='02'?'Façade':'Casquette','PETG · '+color,name);
    }
    return labels;
  }
}

function stationLayers(source,name) {
  const {fromSTL,inlays,visorParts,settings,insertMesh} = source;
  const colors = [document.querySelector("#caseColor input").value,0xf5f2e7,0x149eac,0xf4bc39];
  const insert = settings.find(k=>k.part===name);
  if (insert) return [[0x228982,insertMesh(insert)]];
  const meshes = name==='face'?inlays:name==='roof'?visorParts:[name];
  return meshes.map(file=>[colors[Number(file.split('-')[1])-1] || colors[0],fromSTL(file)]);
}

function thumbnail(renderer,layers,name) {
  const scene = new THREE.Scene();
  const group = new THREE.Group();
  scene.add(group,new THREE.HemisphereLight(0xffffff,0xd1dbee,1.9));
  const light = new THREE.DirectionalLight(0xfffaf0,2.4);
  light.position.set(-4,6,5);
  scene.add(light);
  for (const [color,g] of layers) {
    const geometry = g.clone();
    geometry.computeVertexNormals();
    const mesh = new THREE.Mesh(geometry,new THREE.MeshStandardMaterial({color,side:THREE.DoubleSide}));
    group.add(mesh);
  }
  const front = /^(logo|face|02-)/.test(name) || name === 'CapotBatterie';
  group.rotation.set(front?Math.PI-.28:-.65,.18,-.21);
  const box = new THREE.Box3().setFromObject(group);
  group.position.sub(box.getCenter(new THREE.Vector3()));
  const size = box.getSize(new THREE.Vector3());
  const r = Math.max(size.x/1.35,size.y)*.55;
  const camera = new THREE.OrthographicCamera(-1.35*r,1.35*r,r,-r,.1,1500);
  camera.position.z = 600;
  renderer.setSize(243,180);
  renderer.render(scene,camera);
  const image = renderer.domElement.toDataURL();
  for (const mesh of group.children) {
    mesh.geometry.dispose();
    mesh.material.dispose();
  }
  return image;
}

// The selected frame provides a single source for the kit, grouped plates and loose parts.
function frameDownloads(gallery,kit,groups,picture){
  const selection=kit.selection;
  const make=(tag,cls,text)=>{
    const el=document.createElement(tag);
    el.className=cls;
    if(text)el.textContent=text;
    return el;
  };
  function button(cls,text,action){
    const el=make('button',cls,text);
    el.onclick=action;
    return el;
  }
  function art(images){
    const box=make('span','miniature');
    try{box.append(...images.slice(0,2).map(picture))}
    catch{box.textContent='3D'}
    return box;
  }
  const summary=make('div','frameSummary');
  const current=make('div','');
  current.append(make('strong','',selection?(selection.custom?'Personnalisé':'Standard')+' · '+selection.size:'Avec batterie'),
    make('span','',selection?'USB-C · 4 plots · '+selection.label:'Socle et clips'));
  summary.append(current,button('editFrame','Modifier',()=>{
    document.querySelector('.tabs [aria-controls='+(selection?'fitPanel':'settings')+']').click();
  }));
  const main=make('h3','','Choisis les pièces à imprimer');
  const area=make('div','partArea');
  gallery.replaceChildren(summary,main,area);
  const plate=key=>groups.Plateaux.find(p=>p.key===key);
  const [foot,box,corners]=groups.family;
  const views=document.querySelectorAll('#viewButtons button');
  const choices=[
    ['Boîtier',6,box,[plate('Atlas-Socle-Standard-et-Capot-AMS'),plate('Atlas-Socle-Encoche-rivet-droit-290x390-et-Capot-AMS'),plate('01-Socle'),plate('02-Capot'),plate('06-Commandes-AMS'),plate('Glissiere-ON-OFF-V7-V9B')],/^(Socle|Capot|Reset|Touche|Glissiere|Guide|Clip)/],
    ['Pied',5,foot,[plate('04-Pied'),plate('05-Rallonge'),plate('Logo-BirdyGo-AMS')],/^(Pied|Rallonge)/],
    ['Cales',3,corners,[corners],/^Cale-/]
  ];
  function home(){
    main.hidden=false;
    area.replaceChildren();
    const grid=make('div','frameFamilies');
    for(const choice of choices){
      const el=button('','',()=>open(choice));
      el.append(art(choice[2].item.images),make('span','',choice[0]));
      grid.append(el);
    }
    area.append(grid);
  }
  function open([name,view,group,options,match]){
    views[view].click();
    main.hidden=true;
    const back=button('backParts','‹  Toutes les pièces',()=>{views[0].click();home()});
    area.replaceChildren(back,make('h3','',name));
    const list=make('div','pieces');
    const seen=new Set();
    function add(entry,format,parent){
      if(!entry||seen.has(entry.button))return;
      seen.add(entry.button);
      const {item,button:original,key}=entry;
      const link=button('piece','',()=>original.click());
      const label=make('span','',item.title);
      const detail=key?.startsWith('Atlas-Socle-')?item.detail:key==='01-Socle'||key?.startsWith('Socle-')?selection?.label:
        key==='02-Capot'&&format==='3MF'?'':entry===group&&name==='Pied'&&plate('Pied-Logo-X1C')?'Pied et logo':'';
      label.append(make('span','',[format,detail].filter(Boolean).join(' · ')));
      link.append(art(item.images),label);
      parent.append(link);
    }
    for(const entry of options){
      add(entry,'3MF',list);
      if(selection && entry?.key==='06-Commandes-AMS'){
        const trial=button('piece','',()=>{
          const a=document.createElement('a');
          a.download='BirdyGo-Atlas-EE02-V3-4-poussoirs-captifs-RESET-turquoise-PETG-X1C-AMS.3mf';
          a.href='/atlas/essais/'+a.download;
          a.click();
        });
        const label=make('span','','Poussoirs captifs V3 · à tester');
        label.append(make('span','','3MF · 4 poussoirs et 6 clips · RESET et son clip turquoise'));
        trial.append(make('span','miniature','V3'),label);
        list.append(trial);
      }
    }
    area.append(list);
    const stls=make('details','loose');
    const parts=make('div','pieces');
    stls.append(make('summary','','Pièces individuelles · STL'),parts);
    for(const entry of groups.STL)if(match.test(entry.key))add(entry,'STL',parts);
    if(parts.childElementCount)area.append(stls);
    back.focus({preventScroll:true});
  }
  home();
}
