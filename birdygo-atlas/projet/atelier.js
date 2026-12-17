// The loader is inline in the page. Drop it when the workshop is ready, or when a script fails.
const hideLoader = () => document.querySelector('#loader')?.remove();
addEventListener('error', hideLoader);
addEventListener('unhandledrejection', hideLoader);

// The same navigation wraps both offline editors. Their own controls drive the 3D scene.
function startWorkshop() {
  hideLoader();
  const panel = document.querySelector('aside');
  const steps = [...panel.querySelectorAll('.tabs button')];
  const paging = document.querySelector('.paging');
  const preview = document.querySelector('#expandPanel');
  const views = document.querySelectorAll('nav button');
  const hashes = steps.map(step => step.dataset.hash);
  let current = 0;

  function sync(index) {
    current = index;
    const hash = hashes[index];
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
}
