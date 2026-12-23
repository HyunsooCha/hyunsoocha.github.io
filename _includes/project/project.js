// First frames load shortly before they are needed, together with the neighbouring slides
const showFrame = clip => {
  const image = clip?.querySelector('img[data-src]');
  if (!image) return;
  image.src = image.dataset.src;
  image.removeAttribute('data-src');
};
const frames = new IntersectionObserver(entries => entries.forEach(({ target, isIntersecting }) => {
  if (!isIntersecting) return;
  frames.unobserve(target);
  const slide = target.closest('.item');
  [target, slide?.previousElementSibling, slide?.nextElementSibling].forEach(showFrame);
}), { rootMargin: '600px 0px' });

// Videos download and play only while they are on screen
const videos = new IntersectionObserver(entries => entries.forEach(({ target, isIntersecting }) => {
  if (isIntersecting) target.querySelector('video').play().catch(() => {});
  else target.querySelector('video').pause();
}));
addEventListener('load', () => document.querySelectorAll('.clip').forEach(clip => {
  const video = clip.querySelector('video');
  video.addEventListener('playing', () => video.classList.add('playing'), { once: true });
  clip.addEventListener('click', () => video.play());
  frames.observe(clip);
  videos.observe(clip);
}));

// Results with several items: numbered steps, following the scroll position
document.querySelectorAll('.track').forEach(track => {
  const items = [...track.children];
  const at = index => items[index].offsetLeft - items[0].offsetLeft;
  const current = () => items.reduce((best, item, i) => Math.abs(at(i) - track.scrollLeft) < Math.abs(at(best) - track.scrollLeft) ? i : best, 0);
  const go = (index, behavior = 'smooth') => track.scrollTo({ left: at(index), behavior });
  const steps = document.createElement('div');
  steps.className = 'steps';
  const add = (text, label, onClick) => {
    const button = document.createElement('button');
    button.type = 'button';
    button.textContent = text;
    button.setAttribute('aria-label', label);
    button.addEventListener('click', onClick);
    steps.append(button);
    return button;
  };
  const buttons = items.map((item, i) => add(item.dataset.label || i + 1, item.dataset.label || `Result ${i + 1}`, () => go(i)));
  add('Next', 'Next result', () => {
    const next = (current() + 1) % items.length;
    go(next, next ? 'smooth' : 'instant');
  }).className = 'next';
  const mark = () => {
    const index = current();
    buttons.forEach((button, i) => {
      button.classList.toggle('active', i === index);
      button.setAttribute('aria-current', String(i === index));
    });
  };
  track.previousElementSibling.append(steps);
  track.addEventListener('scroll', mark, { passive: true });
  mark();
});

// Interpolation sliders
document.querySelectorAll('.frames').forEach(frames => {
  const slider = frames.nextElementSibling;
  const columns = Number(frames.style.getPropertyValue('--cols'));
  const show = () => {
    frames.style.setProperty('--col', slider.value % columns);
    frames.style.setProperty('--row', Math.floor(slider.value / columns));
  };
  slider.addEventListener('input', show);
  show();
});

// Talk: load the player only when it is asked for
document.getElementById('talk')?.addEventListener('click', event => {
  event.preventDefault();
  const talk = event.currentTarget;
  const player = document.createElement('iframe');
  player.src = talk.dataset.player;
  player.title = talk.getAttribute('aria-label');
  player.allow = 'autoplay; encrypted-media; fullscreen';
  const box = document.createElement('div');
  box.className = 'talk';
  box.append(player);
  talk.replaceWith(box);
});

// Copy the BibTeX entry
const copyButton = document.getElementById('bibtex-copy');
copyButton.addEventListener('click', async () => {
  await navigator.clipboard.writeText(document.getElementById('bibtex-text').textContent);
  copyButton.textContent = 'Copied';
  setTimeout(() => { copyButton.textContent = 'Copy'; }, 2000);
});
