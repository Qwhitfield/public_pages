/* Site navigation: dropdown menus and the phone Menu button.
   Pattern: disclosure buttons (aria-expanded + aria-controls). Works with mouse, touch and keyboard. */
(function () {
  var nav = document.querySelector('nav.site-nav');
  if (!nav) return;
  document.documentElement.classList.add('sn-js');

  // limited-time items (data-ends) disappear once their date has passed
  Array.prototype.forEach.call(nav.querySelectorAll('[data-ends]'), function (el) {
    var t = Date.parse(el.getAttribute('data-ends'));
    if (!isNaN(t) && Date.now() > t) el.parentNode.removeChild(el);
  });

  var toggle = nav.querySelector('.sn-toggle');
  var items = Array.prototype.slice.call(nav.querySelectorAll('.sn-item.has-panel'));
  var phone = window.matchMedia('(max-width: 960px)');
  var hover = window.matchMedia('(hover: hover) and (pointer: fine)');

  function setItem(item, open) {
    item.classList.toggle('is-open', open);
    item.querySelector('.sn-top').setAttribute('aria-expanded', open ? 'true' : 'false');
  }
  function closeAll(except) { items.forEach(function (it) { if (it !== except) setItem(it, false); }); }
  function setMenu(open) {
    nav.classList.toggle('is-open', open);
    if (toggle) toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    if (!open) closeAll();
  }

  items.forEach(function (item) {
    var btn = item.querySelector('.sn-top');
    var timer;
    var byHover = false;
    btn.addEventListener('click', function () {
      // a click right after the mouse opened it should keep it open, not shut it
      var open = byHover || !item.classList.contains('is-open');
      byHover = false;
      if (!phone.matches) closeAll(item);
      setItem(item, open);
    });
    item.addEventListener('mouseenter', function () {
      if (phone.matches || !hover.matches) return;
      clearTimeout(timer); closeAll(item);
      if (!item.classList.contains('is-open')) { setItem(item, true); byHover = true; }
    });
    item.addEventListener('mouseleave', function () {
      if (phone.matches || !hover.matches) return;
      timer = setTimeout(function () { setItem(item, false); byHover = false; }, 180);
    });
    // close a desktop dropdown once keyboard focus moves out of it
    item.addEventListener('focusout', function (e) {
      if (phone.matches) return;
      if (!item.contains(e.relatedTarget)) setItem(item, false);
    });
  });

  if (toggle) toggle.addEventListener('click', function () { setMenu(!nav.classList.contains('is-open')); });

  document.addEventListener('click', function (e) {
    if (!nav.contains(e.target)) { if (phone.matches) setMenu(false); else closeAll(); }
  });
  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    var openItem = nav.querySelector('.sn-item.is-open');
    if (openItem && (!phone.matches || openItem.contains(document.activeElement))) {
      setItem(openItem, false); openItem.querySelector('.sn-top').focus(); return;
    }
    if (phone.matches && nav.classList.contains('is-open')) { setMenu(false); toggle.focus(); }
  });
  // picking a same-page link (like /index.html#training) should close the menu
  nav.addEventListener('click', function (e) { if (e.target.closest('.sn-panel a, .sn-menu > .sn-item > a')) setMenu(false); });

  function reset() { setMenu(false); }
  if (phone.addEventListener) phone.addEventListener('change', reset); else if (phone.addListener) phone.addListener(reset);
})();
