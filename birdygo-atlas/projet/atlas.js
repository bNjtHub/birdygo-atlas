const birds = [
  ['Martin-pêcheur d’Europe', 'Alcedo atthis', 'alcedo-atthis', 'martin-pecheur', 'le'],
  ['Rougegorge familier', 'Erithacus rubecula', 'erithacus-rubecula-2', 'rougegorge', 'le'],
  ['Mésange bleue', 'Cyanistes caeruleus', 'cyanistes-caeruleus-2', 'mesange-bleue', 'la'],
  ['Merle noir', 'Turdus merula', 'turdus-merula', 'merle', 'le']
];
let current = 0;
const audio = document.querySelector('audio');
const listen = document.querySelector('#listen');
const error = document.querySelector('#audioError');
const plate = document.querySelector('#plate');

function playback() {
  const [name, , , , article] = birds[current];
  listen.classList.toggle('playing', !audio.paused);
  listen.title = audio.paused ? 'Écouter' : 'Pause';
  listen.setAttribute('aria-label', audio.paused ? 'Écouter ' + article + ' ' + name.toLowerCase() : 'Mettre en pause');
}
audio.addEventListener('play', playback);
audio.addEventListener('pause', playback);
listen.addEventListener('click', async () => {
  error.textContent = '';
  if (!audio.paused) return audio.pause();
  try {
    await audio.play();
  } catch (e) {
    if (e.name !== 'AbortError') error.textContent = 'Lecture impossible. Réessayez dans un instant.';
    playback();
  }
});

// Every plate is stacked and loaded ahead, so a change is a true crossfade with nothing left to download.
function fadeTo(slides, from, to) {
  const next = slides[to];
  const swap = () => {
    slides[from].classList.remove('on');
    slides[from].setAttribute('aria-hidden', 'true');
    next.classList.add('on');
    next.removeAttribute('aria-hidden');
  };
  next.decode().then(swap, swap);
}
const plates = birds.map(([name, , image], n) => {
  if (!n) return plate;
  const img = new Image(1200, 972);
  img.alt = name + ', illustration naturaliste';
  img.setAttribute('aria-hidden', 'true');
  img.sizes = plate.sizes;
  img.dataset.srcset = image + '-720.webp 720w, ' + image + '.webp 1200w';
  return img;
});
// Fetch the other plates once the page has loaded, or at the first change if that comes sooner.
const loadPlates = () => plates.forEach(img => { if (img.dataset.srcset) img.srcset = img.dataset.srcset; delete img.dataset.srcset; });
addEventListener('load', loadPlates);
const stack = document.createElement('div');
stack.className = 'plates';
plate.before(stack);
stack.append(...plates);
plate.classList.add('on');
if (matchMedia('(prefers-reduced-motion: reduce)').matches) stack.classList.add('instant');

function showBird(step) {
  audio.pause();
  loadPlates();
  const previous = current;
  current = (current + step + birds.length) % birds.length;
  const [name, latin, , sound] = birds[current];
  fadeTo(plates, previous, current);
  audio.src = '/assets/calls/' + sound + '.m4a';
  document.querySelector('.species strong').textContent = name;
  document.querySelector('.species i').textContent = latin;
  error.textContent = '';
  playback();
}
// Slideshow: a new bird every 7 s, held while a song plays, the tab is hidden or motion is reduced.
let slideshow;
function restartSlideshow() {
  clearInterval(slideshow);
  slideshow = setInterval(() => {
    if (audio.paused && !document.hidden && !matchMedia('(prefers-reduced-motion: reduce)').matches) showBird(1);
  }, 7000);
}
restartSlideshow();
document.querySelector('#prev').onclick = () => { showBird(-1); restartSlideshow(); };
document.querySelector('#next').onclick = () => { showBird(1); restartSlideshow(); };
document.querySelector('#credits').onclick = () => document.querySelector('[aria-labelledby="sources"]').showModal();
const film = document.querySelector('#film');
const clip = film.querySelector('video');
for (const button of document.querySelectorAll('[data-film]')) {
  button.onclick = () => {
    clip.src = button.dataset.film;
    film.showModal();
    clip.play().catch(() => {}); // Native controls remain available.
  };
}
film.onclose = () => clip.pause();

const menu = document.querySelector('.menu');
const nav = document.querySelector('nav');
menu.onclick = () => menu.setAttribute('aria-expanded', menu.getAttribute('aria-expanded') !== 'true');
document.addEventListener('click', event => {
  if (!menu.contains(event.target)) menu.setAttribute('aria-expanded', 'false');
});
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && menu.getAttribute('aria-expanded') === 'true') {
    menu.setAttribute('aria-expanded', 'false');
    menu.focus();
  }
});
function updateSection() {
  const active = ['#fabrication', '#windows'].includes(location.hash) ? location.hash : '#projet';
  nav.querySelector('[aria-current]').removeAttribute('aria-current');
  nav.querySelector('a[href="' + active + '"]').setAttribute('aria-current', 'location');
}
window.addEventListener('hashchange', updateSection);
updateSection();

const motion = matchMedia('(prefers-reduced-motion: reduce)');
for (const button of document.querySelectorAll('.preview')) {
  const video = button.querySelector('video');
  let visible = false;
  let enabled = !motion.matches;
  function refresh() {
    if (!visible || !enabled || document.hidden) return video.pause();
    if (!video.src) video.src = video.dataset.src;
    video.play().catch(() => {}); // On battery saver, leave the poster and play control.
  }
  function updateButton() {
    button.setAttribute('aria-pressed', !video.paused);
    button.title = video.paused ? 'Lancer la rotation' : 'Mettre en pause';
  }
  video.onplay = video.onpause = updateButton;
  button.onclick = () => {
    enabled = video.paused;
    refresh();
  };
  motion.addEventListener('change', () => {
    enabled = !motion.matches;
    refresh();
  });
  document.addEventListener('visibilitychange', refresh);
  new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting;
    refresh();
  }).observe(button);
}

// Desktop preview: the twelve demo plates fade into one another while the screen is on view.
const screen = document.querySelector('#screen');
if (screen) {
  const slides = [screen.querySelector('img')];
  slides[0].classList.add('on');
  let shown = 0;
  let timer;
  function addSlides() {
    for (let n = 2; n <= Number(screen.dataset.count); n++) {
      const img = new Image(960, 540);
      img.alt = '';
      img.setAttribute('aria-hidden', 'true');
      img.src = 'bureau-' + n + '.webp';
      screen.append(img);
      slides.push(img);
    }
  }
  function advance() {
    const from = shown;
    shown = (shown + 1) % slides.length;
    fadeTo(slides, from, shown);
  }
  function refreshScreen(visible) {
    clearInterval(timer);
    if (!visible || document.hidden || motion.matches) return;
    if (slides.length === 1) addSlides();
    timer = setInterval(advance, 6000);
  }
  let onView = false;
  new IntersectionObserver(([entry]) => {
    onView = entry.isIntersecting;
    refreshScreen(onView);
  }).observe(screen);
  document.addEventListener('visibilitychange', () => refreshScreen(onView));
}
