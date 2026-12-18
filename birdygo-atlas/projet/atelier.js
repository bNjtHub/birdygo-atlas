// The loader is inline in the page. Drop it when the workshop is ready, or when a script fails.
const hideLoader = () => document.querySelector('#loader')?.remove();
addEventListener('error', hideLoader);
addEventListener('unhandledrejection', hideLoader);

// The same navigation wraps both offline editors. Their own controls drive the 3D scene.
function startWorkshop(parts) {
  hideLoader();
  const panel = document.querySelector('aside');
  const steps = [...panel.querySelectorAll('.tabs button')];
  const paging = document.querySelector('.paging');
  const preview = document.querySelector('#expandPanel');
  const views = document.querySelectorAll('nav button');
  const hashes = steps.map(step => step.dataset.hash);
  let current = 0;
  let expandedFiles = false;

  function sync(index) {
    current = index;
    const hash = hashes[index];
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
    next.hidden = index === steps.length - 1;
    paging.querySelector('a').hidden = !next.hidden;
    next.textContent = next.hidden ? '' : steps[index + 1].textContent + ' →';
    panel.scrollTop = 0;
  }
  function change(index) {
    steps[index].click();
    steps[index].focus({preventScroll:true});
  }
  steps.forEach((step, index) => step.addEventListener('click', () => sync(index)));
  paging.querySelector('.back').onclick = () => change(current - 1);
  paging.querySelector('.next').onclick = () => change(current + 1);
  for (const button of panel.querySelectorAll('[data-view]')) {
    button.onclick = () => {
      if (preview.getAttribute('aria-pressed') === 'true') preview.click();
      views[Number(button.dataset.view)].click();
      for (const other of panel.querySelectorAll('[data-view]')) other.classList.toggle('active', other === button);
    };
  }
  function followHash() {
    const index = hashes.indexOf(location.hash.slice(1));
    if (index >= 0) steps[index].click();
  }
  window.addEventListener('hashchange', followHash);
  followHash();
  if (parts().sheets) cuttingGuide(parts().sheets);
  downloadGallery(parts);
}

// The original sheet selector still synchronizes the preview, instructions and PDF.
function cuttingGuide(sheets) {
  const panel = document.getElementById('patterns');
  const select = document.getElementById('sheetPage');
  const link = document.getElementById('sheetLink');
  const note = document.getElementById('sheetNote');
  const paper = document.getElementById('paper');
  const names = ['Nappe USB-C directe', 'Passe-partout', 'Nappe avec batterie', 'Socle avec batterie',
    'Haut gauche', 'Haut droite', 'Bas gauche', 'Bas droite'];
  const start = sheets.findIndex(sheet => sheet.doc.pages.length === 4);
  if (start !== 4 || sheets.length !== names.length) return;
  panel.classList.add('cutting');
  panel.querySelector('label[for=sheetPage]').hidden = select.hidden = true;
  panel.querySelector('p:last-child').remove();
  const picker = document.createElement('div');
  picker.innerHTML = `
    <div class="formats" role="group" aria-label="Document A4">
      <button>Guide de pose</button><button>Patron à découper</button>
    </div>
    <div class="leaves" role="group" aria-label="Feuille à afficher"></div>`;
  note.before(picker);
  note.setAttribute('aria-live','polite');
  const tabs = picker.querySelectorAll('.formats button');
  const list = picker.querySelector('.leaves');
  const pages = sheets.map(({png,i},index) => {
    const button = document.createElement('button');
    const scale = (index===1 || index===2) ? 'Plan réduit' : 'Taille réelle';
    button.innerHTML = `<img alt=""><span>${names[index]}<span>Feuille ${i+1} · ${scale}</span></span>`;
    button.firstChild.src = 'data:image/png;base64,'+png;
    button.onclick = () => choose(index);
    list.append(button);
    return button;
  });
  const pager = document.createElement('div');
  pager.className = 'paperNav';
  pager.innerHTML = '<button aria-label="Feuille précédente">‹</button><span></span><button aria-label="Feuille suivante">›</button>';
  paper.after(pager);
  const [prev,count,next] = pager.children;
  prev.onclick = () => choose(select.selectedIndex-1);
  next.onclick = () => choose(select.selectedIndex+1);
  const last = [0,start];
  tabs.forEach((tab,i) => tab.onclick = () => choose(last[i]));
  function choose(index) {
    const tiled = index >= start;
    const {doc,i} = sheets[index];
    last[Number(tiled)] = index;
    select.selectedIndex = index;
    select.dispatchEvent(new Event('change'));
    tabs.forEach((tab,k) => tab.setAttribute('aria-pressed',k===Number(tiled)));
    list.classList.toggle('tiled',tiled);
    pages.forEach((button,k) => {
      button.hidden = (k>=start)!==tiled;
      button.setAttribute('aria-pressed',index===k);
    });
    count.textContent = (tiled?'Patron':'Guide')+' · '+(i+1)+' / '+doc.pages.length;
    prev.disabled = index===(tiled?start:0);
    next.disabled = index===(tiled?sheets.length:start)-1;
    if(index===0){ count.textContent='USB-C · taille réelle'; return }
    if (tiled) note.textContent = 'Imprimez les 4 feuilles A4 à 100 %, sans ajustement. Vérifiez les barres de 100 mm, puis alignez les croix avec 20 mm de recouvrement. Fenêtre de 201 × 268 mm.';
    else if (index===1) note.textContent = 'Reportez les cotes sur le carton. Pour découper à taille réelle, utilisez le patron en 4 feuilles A4.';
    else if (index===3) note.textContent = 'Imprimez à 100 %, sans ajustement. Vérifiez la barre de 100 mm. Les croix servent à aligner le socle, sans perçage.';
    link.textContent = tiled?'Ouvrir le patron PDF · 4 pages':'Ouvrir le guide PDF · 3 pages';
  }
  choose(0);
}

// Keep the editors' export handlers and use their current selection as the catalogue.
function downloadGallery(parts) {
  const panel = document.querySelector('#downloads');
  const files = panel.querySelector('#files');
  const station = panel.querySelector('#x1c');
  const extra = station || panel.querySelector('#combos');
  const gallery = document.createElement('div');
  gallery.className = 'catalogue';
  files.before(gallery);
  let selected = '3MF';
  let renderer;
  const row = (title, detail, ...images) => ({title, detail, images});

  function update() {
    if (panel.hidden) return;
    const source = parts();
    const groups = {'3MF':[], Plateaux:[], STL:[], Guides:[]};
    const labels = station ? stationLabels(source) : frameLabels(source);
    const buttons = [...files.querySelectorAll('button')];
    if (!extra.hidden) buttons.unshift(...extra.querySelectorAll('button:not([hidden])'));
    const seen = new Set();
    for (const button of buttons) {
      const name = button.id || button.textContent;
      const key = name.replace(/\.stl$/, '').replace(/\.3mf$/, '');
      const item = labels[key] || labels[key.split('-')[0]] || row(key.replaceAll('-', ' '), '');
      if (seen.has(item)) continue;
      seen.add(item);
      const group = name.endsWith('.stl') ? 'STL' : /\.(txt|svg)$/.test(name) ? 'Guides' : 'Plateaux';
      groups[group].push({button, item, key});
    }
    gallery.replaceChildren();
    if (!buttons.length) return;
    const kit = station ? source.items() : source.kit();
    const frame = kit.objects;
    const plates = groups.Plateaux;
    const find = key => plates.find(entry => entry.key === key);
    function family(title, detail, keys, images, filename) {
      const members = keys.map(find).filter(Boolean);
      if (!members.length) return;
      const single = members.length === 1;
      const button = single ? members[0].button : document.createElement('button');
      if (!single) button.onclick = () => {
        const bundle = {};
        for (const {key,button} of members) {
          const name = button.id === 'jointProject' ? 'Joint-TPU-X1C.3mf' : button.textContent;
          if (station) bundle[name] = source.makeFile(name,kit);
          else if (key === 'Logo-BirdyGo-AMS') bundle[name] = source.logoProject;
          else bundle[name] = source.plate(kit.plates[key],frame,key);
        }
        if(filename==='Boitier-cadre'&&!source.battery){
          const pdf=source.sheets[0].doc;
          bundle[pdf.name]=Uint8Array.from(atob(pdf.data),c=>c.charCodeAt(0));
        }
        source.download(filename+'.zip',source.zipSync(bundle));
      };
      const format = single ? '3MF' : 'ZIP · '+members.length+' projets 3MF';
      groups['3MF'].push({button,item:row(title,detail+' · '+format,...images)});
    }
    if (station) {
      const inserts = plates.find(entry => entry.key.startsWith('Inserts-'));
      if (kit.test) groups['3MF'].push(...plates);
      else {
        family('Boîtier complet',source.ams?'PETG · 2 plateaux AMS':'PETG · 2 plateaux monochromes',
          ['amsProject','BirdyGo-Atlas-AMS','01-Facade-PETG','02-Cuve-accessoires-PETG'],
          ['face','01-Cuve.stl'],'Boitier-station-PETG');
        groups['3MF'].push(...plates.filter(entry=>['Test-pince-X1C','Casquette-X1C'].includes(entry.key)));
        const joints = find('jointProject') || find('Joint-TPU-X1C');
        if (inserts) family(joints?'Passe-câbles et joints':'Passe-câbles','TPU 95A · bobine externe',
          [inserts.key,joints?.key],['04',joints?'09-Joint-TPU.stl':'05'],'Station-TPU');
      }
    } else {
      const foot = source.twin ? 'Pied-lateral' : 'Pied-central';
      const addition = find('05-Rallonge') ? 'Rallonge' : find('Logo-BirdyGo-AMS') ? 'logo' : null;
      family(source.twin?'Deux pieds latéraux':'Pied central',
        addition==='logo'?'Plaque AMS · supports dans les ovales':addition?'Avec rallonge · PETG':source.twin?'PETG':'Sans logo · supports dans les ovales',
        find('Pied-Logo-X1C')?['Pied-Logo-X1C']:['04-Pied','05-Rallonge','Logo-BirdyGo-AMS'],
        [foot,addition].filter(Boolean),'Pied-central');
      family('Boîtier du cadre',(source.battery?'Socle batterie et clips':'Socle USB-C direct et gabarit A4')+(!source.battery&&source.colorCover?', capot AMS 4 couleurs':', capot gravé')+', commandes et guide LED',
        ['01-Socle','02-Capot','06-Commandes-AMS','07-Guide-LED-transparent'],[source.battery?'Socle-Xiaomi':'Socle-USB-C',!source.battery&&source.colorCover?'CapotAMS':'Capot'],'Boitier-cadre');
      family('Commandes EE02','4 poussoirs et glissière · AMS',['06-Commandes-AMS'],['Reset','Touche-1','Glissiere']);
      family('Guide LED','PETG transparent · bobine séparée',['07-Guide-LED-transparent'],['Guide-LED']);
      family('Quatre cales',source.spacer,['03-Cales'],['Cale-bas-droite','Cale-haut-gauche']);
    }
    const mixed = new Set(['Socle-Pied-X1C','completeProject','stationProject']);
    groups.Plateaux = plates.filter(entry => !mixed.has(entry.key) && entry.key !== 'Pied-Logo-X1C')
      .concat(plates.filter(entry => mixed.has(entry.key)));
    if (kit.test || plates.length === 1) groups.Plateaux = [];
    const tabs = document.createElement('div');
    tabs.className = 'formats';
    tabs.setAttribute('role','group');
    tabs.setAttribute('aria-label','Format du téléchargement');
    const note = document.createElement('p');
    const cards = document.createElement('div');
    cards.className = 'pieces';
    const finish = document.getElementById('finishB');
    if (finish && !source.twin && !source.battery) {
      const label = document.createElement('small');
      label.textContent = 'FAÇADE DU PIED B';
      const options = document.createElement('div');
      options.className = 'formats';
      options.style.margin = '6px 0 16px';
      options.setAttribute('role','group');
      options.setAttribute('aria-label','Façade du pied B');
      for (const original of finish.children) {
        const option = original.cloneNode(true);
        option.onclick = () => {
          original.click();
          queueMicrotask(() => gallery.querySelector('[aria-pressed=true]')?.focus({preventScroll:true}));
        };
        options.append(option);
      }
      gallery.append(label, options);
    }
    gallery.append(tabs, note, cards);
    const hints = {
      '3MF':kit.test ? 'Contrôlez les ajustements avant de lancer les grandes pièces.' : 'Choisissez un ensemble à imprimer. Décompressez les ZIP avant d’ouvrir les projets dans Bambu Studio.',
      Plateaux:station ? 'Utilisez les bobines PETG marine, blanc, turquoise et jaune pour l’AMS. Imprimez le TPU sur bobine externe.' : 'Ouvrez le projet dans Bambu Studio pour conserver les réglages X1C.',
      STL:'Pour réimprimer une pièce. Choisissez le matériau et les réglages dans votre trancheur.',
      Guides:'Pour le montage et la découpe du joint.'
    };
    const cache = new Map();

    function picture(name) {
      if (name === 'Capot' && source.battery) name = 'CapotBatterie';
      if (!cache.has(name)) {
        const layers = name === 'CapotAMS'
          ? source.amsLid.children.map(m => [m.material.color.getHex(),m.geometry])
          : frame ? (name === 'logo' ? source.badgeParts : [[({Reset:0x19a7b3,Glissiere:0xf4c542,'Guide-LED':0xbaf8ed,CapotBatterie:0xb78c5f,Capot:0x13233a})[name]??(name.startsWith('Touche-')?0xf5f2e7:0x284463),frame[name === 'CapotBatterie'?'Capot':name]]]) : stationLayers(source,name);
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
      let combined = false;
      for (const {button,item,key} of groups[format]) {
        if (format==='Plateaux' && mixed.has(key) && !combined) {
          combined = true;
          const heading = document.createElement('small');
          heading.textContent = 'AUTRES COMBINAISONS · HORS ZIP';
          cards.append(heading);
        }
        const card = document.createElement('button');
        card.className = 'piece';
        card.setAttribute('aria-label','Télécharger · '+item.title+' · '+item.detail);
        card.title = button.id || !button.textContent ? item.title : button.textContent;
        card.onclick = () => button.click();
        const art = document.createElement('span');
        art.className = 'miniature';
        art.textContent = format === 'Guides' ? button.textContent.split('.').pop().toUpperCase() : format;
        if (item.images.length && renderer !== false) {
          try {
            art.replaceChildren(...item.images.map(picture));
            if (button.id === 'completeProject') {
              const photo = new Image();
              photo.alt = '';
              photo.src = '/atlas/cadre.png';
              art.prepend(photo);
            }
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
        sub.textContent = item.detail;
        label.append(sub);
        card.append(art,label);
        cards.append(card);
      }
    }
    for (const format of Object.keys(groups)) {
      if (!groups[format].length) continue;
      const tab = document.createElement('button');
      tab.dataset.format = format;
      tab.textContent = ({'3MF':'Ensembles',Plateaux:'3MF',STL:'STL',Guides:'Guides'})[format];
      tab.onclick = () => display(format);
      tabs.append(tab);
    }
    display(groups[selected].length ? selected : '3MF');
    panel.classList.add('illustrated');
  }
  const changes = new MutationObserver(update);
  changes.observe(files,{childList:true});
  changes.observe(panel,{attributes:true,attributeFilter:['hidden']});
  update();

  function frameLabels({twin,battery,spacer,colorCover}) {
    const foot = twin ? 'Pied-lateral' : 'Pied-central';
    const base = battery ? 'Socle-Xiaomi' : 'Socle-USB-C';
    const labels = {
      'Socle-Pied-X1C':row('Socle et pied','Ensemble en bleu marine · logo à part',base,foot),
      'Pied-Logo-X1C':row('Pied et logo','IEMAI marine · plaque AMS · supports localisés',foot,'logo'),
      '01-Socle':row(battery?'Socle avec batterie':'Socle USB-C','PETG · 1 pièce',base),
      '02-Capot':row(battery?'Capot et deux clips':colorCover?'Capot · logo 4 couleurs':'Capot gravé',battery?'PETG · face gravée dessous':colorCover?'AMS · marine, blanc, turquoise et jaune':'PETG bleu marine',!battery&&colorCover?'CapotAMS':'Capot'),
      '06-Commandes-AMS':row('Commandes EE02','4 poussoirs et glissière · AMS','Reset','Touche-1','Glissiere'),
      '07-Guide-LED-transparent':row('Guide LED','PETG transparent','Guide-LED'),
      Reset:row('Reset','PETG turquoise','Reset'),
      Glissiere:row('Glissière ON/OFF','PETG jaune','Glissiere'),
      'Guide-LED':row('Guide LED','PETG transparent','Guide-LED'),
      '03-Cales':row('Quatre cales',spacer,'Cale-bas-droite','Cale-haut-gauche'),
      '04-Pied':row(twin?'Deux pieds latéraux':'Pied central',twin||battery?'PETG · sur le flanc':'PETG IEMAI · supports dans les ovales',foot),
      '05-Rallonge':row('Rallonge du pied','PETG · version avec batterie','Rallonge'),
      'Logo-BirdyGo-AMS':row('Plaque BirdyGo Atlas','4 couleurs AMS · décor dessous','logo'),
      [base]:row(battery?'Socle avec batterie':'Socle USB-C','PETG',base),
      [foot]:row(twin?'Pied latéral':'Pied central',twin?'PETG · imprimer deux fois':'PETG',foot),
      Capot:row('Capot gravé','PETG','Capot'), Clip:row('Clip','PETG · imprimer deux fois','Clip'),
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
    const diameter = i => Number(document.getElementById(settings[i].id).value).toLocaleString('fr')+' mm';
    const seal = row('Joints A et B','TPU 95A · choisir un joint au montage','09-Joint-TPU.stl','09-Joint-TPU-B.stl');
    const shell = row('Boîtier et accessoires','PETG · 2 plateaux AMS','face','roof');
    const labels = {
      stationProject:row('Station complète','4 plateaux · joints A et B inclus','face','01-Cuve.stl'),
      completeProject:row('Cadre et station','6 plateaux · joints A et B inclus','face'),
      'Casquette-X1C':row('Casquette seule','PETG monochrome · 1 plateau','03-Casquette.stl'),
      'Test-pince-X1C':row('Essai de la pince','PETG · taille réelle','Test-pince.stl'),
      caseProject:row('Cuve seule','PETG · 1 plateau','01-Cuve.stl'),
      jointProject:seal, 'Joint-TPU-X1C':seal, amsProject:shell, 'BirdyGo-Atlas-AMS':shell,
      '01-Facade-PETG':row('Façade monochrome','PETG','02-Facade.stl'),
      '02-Cuve-accessoires-PETG':row('Cuve et accessoires','PETG','01-Cuve.stl','03-Casquette.stl'),
      'Gabarits-PETG':row('Essais d’ajustement','PETG · carte, micro et câbles','Test-ESP32.stl'),
      Inserts:row('Passe-câbles','TPU 95A · '+diameter(0)+' et '+diameter(1),'04','05'),
      'Montage.txt':row('Notice de montage','Texte · TXT'),
      'Gabarit-joints.svg':row('Patron du joint','Découpe · SVG','09-Joint-TPU.stl'),
      '04':row('Passe-câble micro','TPU 95A · '+diameter(0),'04'), '05':row('Passe-câble alimentation','TPU 95A · '+diameter(1),'05')
    };
    for (const [key,label] of Object.entries({
      '01-Cuve':'Cuve','02-Facade':'Façade','03-Casquette':'Casquette','06-Rail-ESP32-x2':'Rail ESP32',
      '08-Plateau-cable':'Plateau du câble','09-Joint-TPU':'Joint A','09-Joint-TPU-B':'Joint B',
      'Test-ESP32':'Essai de la carte','Test-pince':'Essai du micro','Test-PETG-passe-cables':'Essai des câbles'
    })) labels[key] = row(label,key.startsWith('09')?'TPU 95A':key.startsWith('06')?'PETG · imprimer deux fois':'PETG',key+'.stl');
    for (const name of [...inlays,...visorParts]) {
      const [part,,color] = name.slice(0,-4).split('-');
      labels[name.slice(0,-4)] = row(part==='02'?'Façade':'Casquette','PETG · '+color,name);
    }
    return labels;
  }
}

function stationLayers(source,name) {
  const {fromSTL,inlays,visorParts,settings,insertMesh} = source;
  const colors = [0x284463,0xf5f2e7,0x149eac,0xf4bc39];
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
