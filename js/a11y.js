/* Phone menu: adds a Menu button when a page hides its nav links on small screens. */
(function () {
  var nav = document.querySelector('nav');
  var list = nav && nav.querySelector('.nav-links');
  if (!list) return;
  if (!list.id) list.id = 'site-menu';
  var btn = document.createElement('button');
  btn.type = 'button';
  btn.className = 'nav-menu-btn';
  btn.setAttribute('aria-expanded', 'false');
  btn.setAttribute('aria-controls', list.id);
  btn.setAttribute('aria-label', 'Menu');
  btn.innerHTML = '<span class="bars" aria-hidden="true"></span>';
  list.parentNode.insertBefore(btn, list);

  function close() { nav.classList.remove('nav-open'); btn.setAttribute('aria-expanded', 'false'); }
  function check() {
    close();
    nav.classList.remove('nav-collapsed');
    nav.classList.toggle('nav-collapsed', getComputedStyle(list).display === 'none');
  }
  btn.addEventListener('click', function () {
    var open = !nav.classList.contains('nav-open');
    nav.classList.toggle('nav-open', open);
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
  });
  list.addEventListener('click', function (e) { if (e.target.closest('a')) close(); });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && nav.classList.contains('nav-open')) { close(); btn.focus(); }
  });
  var w = window.innerWidth;
  window.addEventListener('resize', function () { if (window.innerWidth !== w) { w = window.innerWidth; check(); } });
  check();
})();
