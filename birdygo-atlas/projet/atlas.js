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

function showBird(step) {
  audio.pause();
  current = (current + step + birds.length) % birds.length;
  const [name, latin, image, sound] = birds[current];
  plate.srcset = image + '-720.webp 720w, ' + image + '.webp 1200w';
  plate.src = image + '.webp';
  plate.alt = name + ', illustration naturaliste';
  audio.src = '/assets/calls/' + sound + '.m4a';
  document.querySelector('.species strong').textContent = name;
  document.querySelector('.species i').textContent = latin;
  error.textContent = '';
  playback();
}
document.querySelector('#prev').onclick = () => showBird(-1);
document.querySelector('#next').onclick = () => showBird(1);
document.querySelector('#credits').onclick = () => document.querySelector('dialog').showModal();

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
