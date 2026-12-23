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

// Carousels: arrows wrap around, dots follow the scroll position
document.querySelectorAll('.carousel').forEach(carousel => {
  const track = carousel.firstElementChild;
  const count = track.children.length;
  const current = () => Math.round(track.scrollLeft / track.clientWidth);
  const go = (index, behavior = 'smooth') => track.scrollTo({ left: index * track.clientWidth, behavior });
  const button = (className, label, onClick, html = '') => {
    const element = document.createElement('button');
    element.type = 'button';
    element.className = className;
    element.setAttribute('aria-label', label);
    element.innerHTML = html;
    element.addEventListener('click', onClick);
    return element;
  };
  const step = delta => () => {
    const next = current() + delta;
    if (next < 0 || next >= count) go((next + count) % count, 'instant');
    else go(next);
  };
  const dots = document.createElement('div');
  dots.className = 'dots';
  for (let i = 0; i < count; i++) dots.append(button('', `Result ${i + 1}`, () => go(i)));
  carousel.append(
    button('arrow prev', 'Previous result', step(-1), '<svg viewBox="0 0 50 80"><path d="M45.6 75.8.4 38 45.6.4"/></svg>'),
    button('arrow next', 'Next result', step(1), '<svg viewBox="0 0 50 80"><path d="M.4.4 45.6 38 .4 75.8"/></svg>'),
    dots
  );
  const mark = () => [...dots.children].forEach((dot, i) => dot.classList.toggle('active', i === current()));
  track.addEventListener('scroll', mark, { passive: true });
  mark();
});
