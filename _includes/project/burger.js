// Open the navigation on small screens
document.querySelector('.navbar-burger').addEventListener('click', event => {
  const open = event.currentTarget.classList.toggle('is-active');
  event.currentTarget.setAttribute('aria-expanded', String(open));
  document.querySelector('.navbar-menu').classList.toggle('is-active', open);
});
