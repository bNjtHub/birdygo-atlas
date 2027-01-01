/* Shared by Atlas and both workshops. Only change displayed text, never model data. */
(() => {
  const key = 'birdygo-atlas-language';
  const query = new URL(location.href).searchParams.get('lang');
  let language = 'fr';
  try { if (localStorage.getItem(key) === 'en') language = 'en'; } catch {}
  if (query === 'en' || query === 'fr') language = query;
  const labels = /* translations */ {};
  const original = new WeakMap();
  const attrs = ['title', 'alt', 'aria-label', 'placeholder'];
  const header = document.querySelector('header.wrap, aside .brand');
  const picker = document.createElement('div');
  picker.className = 'atlas-language';
  picker.setAttribute('role', 'group');
  for (const [code, name] of [['fr','Français'],['en','English']]) {
    const button = document.createElement('button');
    button.type = 'button';
    button.lang = code;
    button.title = name;
    button.setAttribute('aria-label', name);
    button.innerHTML = '<img src="/assets/flags/' + code + '.svg" width="18" height="18" alt="">' + code.toUpperCase();
    button.onclick = () => select(code);
    picker.append(button);
  }
  header.insertBefore(picker, header.querySelector('#expandPanel'));

  function translate(text) {
    if (/\.(3mf|stl|zip|pdf|svg|txt)$/i.test(text)) return text;
    if (Object.hasOwn(labels, text)) return labels[text];
    if (text.includes(' · ')) return text.split(' · ').map(translate).join(' · ');
    if (text.endsWith(' →')) {
      const title = text.slice(0, -2);
      if (Object.hasOwn(labels, title)) return labels[title] + ' →';
    }
    const note = '. Imprime à 100 % et vérifie le trait de 100 mm. Teste sur papier avant de découper le fond.';
    if (text.endsWith(note)) {
      const type = text.slice(0,-note.length).replace('Encoche rivet droit','Right rivet notch')
        .replace('Sans encoche','No notch').replace(/(\d+) encoches?$/, (_,n) => n+' notch'+(n==='1'?'':'es'));
      return type+'. Print at 100% and check the 100 mm line. Test on paper before cutting the board.';
    }
    return text.replace(/^(\d+) sur (\d+) réunis?$/, '$1 of $2 collected')
      .replace(/^(\d+) \/ (\d+) éléments réunis$/, '$1 of $2 collected')
      .replace(/^(\d+) encoches? en aperçu$/, '$1 notches in preview')
      .replace(/^Fente à ([\d,]+) mm de gauche et ([\d,]+) mm du bas\. Vérifie ton tracé avant de découper\.$/, 'Slot $1 mm from the left and $2 mm from the bottom. Check your marks before cutting.')
      .replace(/^(\d+) plots$/, '$1 posts')
      .replace(/^([\d,]+) mm et ([\d,]+) mm$/, '$1 mm and $2 mm')
      .replace(/^([\d,]+) mm$/, (_, n) => n.replace(',', '.') + ' mm')
      .replace(/^Alésages de ([\d,]+) et ([\d,]+) mm\. Mesurer puis tester à vide\.$/, '$1 and $2 mm bores. Measure and test before assembly.');
  }

  function update(node, field, value) {
    if (!value || !value.trim()) return;
    const cache = original.get(node);
    const previous = cache?.[field];
    if (language === 'fr' && !previous) return;
    const source = previous?.shown === value ? previous.source : value;
    const text = source.trim();
    const shown = language === 'en' ? source.replace(text, () => translate(text)) : source;
    if (shown === value) return;
    if (!cache) original.set(node, {});
    original.get(node)[field] = {source, shown};
    if (field === 'data') node.data = shown;
    else node.setAttribute(field, shown);
  }

  function render(node) {
    if (node.nodeType === Node.TEXT_NODE) {
      if (!node.parentElement?.matches('style, script')) update(node, 'data', node.data);
      return;
    }
    if (node.nodeType !== Node.ELEMENT_NODE || node.matches('script,style,template,.atlas-language')) return;
    for (const attr of attrs) if (node.hasAttribute(attr)) update(node, attr, node.getAttribute(attr));
    if (node.matches('canvas')) return;
    if (node.matches('meta[name=description]')) update(node, 'content', node.content);
    for (const child of node.childNodes) render(child);
  }

  const observer = new MutationObserver(records => {
    for (const record of records) {
      if (record.type === 'attributes') {
        const name = record.attributeName;
        update(record.target, name, record.target.getAttribute(name));
      } else if (record.type === 'characterData') render(record.target);
      else for (const node of record.addedNodes) render(node);
    }
  });

  function select(code) {
    observer.disconnect();
    language = code;
    document.documentElement.lang = code;
    try { localStorage.setItem(key, code); } catch {}
    const url = new URL(location.href);
    if (url.searchParams.has('lang') && url.searchParams.get('lang') !== code) {
      url.searchParams.set('lang', code);
      history.replaceState(history.state, '', url);
    }
    picker.setAttribute('aria-label', code === 'fr' ? 'Langue' : 'Language');
    for (const button of picker.children) button.setAttribute('aria-pressed', String(button.lang === code));
    document.dispatchEvent(new Event('atlas-language'));
    render(document.documentElement);
    if (code === 'en') observer.observe(document.documentElement, {
      childList: true, subtree: true, characterData: true, attributeFilter: attrs
    });
  }
  // Some workshops initialise after the first translation.
  for (const step of document.querySelectorAll('aside .tabs button')) step.dataset.originalLabel = step.textContent;
  select(language);
})();

/* Cloudflare Web Analytics, as on the rest of birdygo.app: no cookie, aggregate data only. Every Atlas page loads
   this file. Same token as fork/site/assets/loading.js in the BirdyGo site. Not on local or preview hosts. */
if (location.hostname === 'birdygo.app') {
  const beacon = document.createElement('script');
  beacon.defer = true;
  beacon.src = 'https://static.cloudflareinsights.com/beacon.min.js';
  beacon.setAttribute('data-cf-beacon', JSON.stringify({token: 'c856c457b1f446f19d77f0f6a4f53399'}));
  document.head.append(beacon);
}
