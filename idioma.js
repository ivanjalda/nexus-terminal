/* Nexus Terminal · aviso de idioma.
   Si el navegador está en inglés y la página en español (o al revés), ofrece la otra versión
   con una barra pequeña que se puede cerrar. No cambia de página solo. */
(function () {
  'use strict';
  try {
    var pag = (document.documentElement.lang || '').slice(0, 2).toLowerCase();
    var nav = ((navigator.languages && navigator.languages[0]) || navigator.language || '').slice(0, 2).toLowerCase();
    if (!pag || !nav || pag === nav || (nav !== 'en' && nav !== 'es')) return;
    var alt = document.querySelector('link[rel="alternate"][hreflang="' + nav + '"]');
    if (!alt || !alt.href) return;
    var cerrado = false;
    try { cerrado = localStorage.getItem('nx-idioma-cerrado') === '1'; } catch (e) {}
    if (cerrado) return;
    var t = nav === 'en'
      ? { msg: 'This page is in Spanish.', ir: 'View it in English →', x: 'Close' }
      : { msg: 'Esta página está en inglés.', ir: 'Verla en español →', x: 'Cerrar' };
    var b = document.createElement('div');
    b.setAttribute('role', 'region');
    b.setAttribute('aria-label', nav === 'en' ? 'Language' : 'Idioma');
    b.style.cssText = 'display:flex;align-items:center;justify-content:center;gap:12px;flex-wrap:wrap;' +
      'padding:9px 44px 9px 16px;position:relative;background:var(--gold-bg,#2a2410);color:var(--text,#eceef2);' +
      'border-bottom:1px solid var(--gold,#d4af37);font-size:.9rem;line-height:1.4;text-align:center';
    var s = document.createElement('span'); s.textContent = t.msg;
    var a = document.createElement('a'); a.href = alt.href; a.hreflang = nav; a.textContent = t.ir;
    a.style.cssText = 'color:var(--gold2,#f0d27a);font-weight:600;text-decoration:underline';
    var c = document.createElement('button'); c.type = 'button'; c.textContent = '×'; c.setAttribute('aria-label', t.x);
    c.style.cssText = 'position:absolute;right:8px;top:50%;transform:translateY(-50%);background:none;border:0;' +
      'color:inherit;font-size:1.3rem;cursor:pointer;padding:4px 10px';
    c.onclick = function () { b.remove(); try { localStorage.setItem('nx-idioma-cerrado', '1'); } catch (e) {} };
    b.appendChild(s); b.appendChild(a); b.appendChild(c);
    document.body.insertBefore(b, document.body.firstChild);
  } catch (e) {}
})();
