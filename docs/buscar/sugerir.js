/* Resultados al escribir en el buscador de la portada (sin servicios externos).
   Lee buscar/indice.json (lo genera scripts/construir_indice.py) la primera vez que se usa la caja.
   Muestra pocos resultados de cada sección y un enlace a todos en /buscar/. Sin JavaScript, la caja sigue
   llevando a /buscar/?q=… como siempre. */
(function () {
  'use strict';
  var campo = document.getElementById('pq');
  var form = campo && campo.form;
  if (!campo || !form || !window.fetch) return;

  var datos = null, cargando = false, temporizador = null;
  var POR_GRUPO = 2, MIN = 2;
  var EN = (document.documentElement.lang || '').indexOf('en') === 0;
  var TXT = EN
    ? { todos: 'See all results', uno: ' result', varios: ' results', aviso: 'Results for', libros: 'Books' }
    : { todos: 'Ver todos los resultados', uno: ' resultado', varios: ' resultados', aviso: 'Resultados para', libros: 'Libros' };

  var GRUPOS = [
    { titulo: EN ? 'Medicine guides' : 'Guías de medicinas', secs: ['Sustancias'] },
    { titulo: EN ? 'Therapy guides' : 'Guías de terapia', secs: ['Terapia', 'Guías de terapia'] },
    { titulo: EN ? 'Encyclopedia' : 'Enciclopedia', secs: ['Enciclopedia'] },
    { titulo: 'Psiconáutica (wiki)', secs: ['Psiconáutica'] },
    { titulo: EN ? 'Medicines and research' : 'Medicinas e investigación', secs: ['Medicinas', 'Investigación'] },
    { titulo: EN ? 'Who’s who' : 'Quién es quién', secs: ['Quién es quién'] },
    { titulo: EN ? 'Trainings' : 'Formaciones', secs: ['Formaciones'] },
    { titulo: TXT.libros, libros: true },
    { titulo: EN ? 'Other pages' : 'Otras páginas', resto: true }
  ];

  var panel = document.createElement('div');
  panel.className = 'i-sug';
  panel.id = 'pq-sug';
  panel.hidden = true;
  var aviso = document.createElement('p');
  aviso.className = 'solo-lectores';
  aviso.setAttribute('role', 'status');
  aviso.setAttribute('aria-live', 'polite');
  var cuerpo = document.createElement('div');
  panel.appendChild(aviso);
  panel.appendChild(cuerpo);
  form.appendChild(panel);
  campo.setAttribute('aria-controls', 'pq-sug');
  campo.setAttribute('aria-expanded', 'false');

  function norm(t) { return t.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, ''); }
  function todos(texto, ts) { for (var i = 0; i < ts.length; i++) if (texto.indexOf(ts[i]) < 0) return false; return true; }
  function cuenta(texto, t) { var n = 0, i = texto.indexOf(t); while (i > -1 && n < 5) { n++; i = texto.indexOf(t, i + t.length); } return n; }

  function preparar(d) {
    d.paginas.forEach(function (p) {
      p._t = norm(p.titulo); p._d = norm(p.descripcion); p._r = norm(p.resumen);
      p._h = norm(p.encabezados.map(function (e) { return e.t; }).join(' '));
      p._todo = p._t + ' ' + p._d + ' ' + p._r + ' ' + p._h;
    });
    d.libros.forEach(function (l) {
      l._t = norm(l.titulo); l._a = norm(l.autor); l._d = norm(l.descripcion);
      l._todo = l._t + ' ' + l._a + ' ' + norm(l.sustancia.join(' ') + ' ' + l.categoria + ' ' + l.idioma) + ' ' + l._d;
    });
    return d;
  }
  function puntuaPagina(p, ts) {
    var pt = 0;
    ts.forEach(function (t) {
      if (p._t === t) pt += 30;
      pt += cuenta(p._t, t) * 10 + cuenta(p._h, t) * 2 + cuenta(p._d, t) * 3 + cuenta(p._r, t);
    });
    return pt;
  }
  function puntuaLibro(l, ts) {
    var pt = 0;
    ts.forEach(function (t) { pt += cuenta(l._t, t) * 10 + cuenta(l._a, t) * 8 + cuenta(l._d, t) * 3; });
    return pt;
  }

  /* título con las coincidencias en <mark> */
  function marca(el, texto, ts) {
    var s = '', m = [];
    for (var i = 0; i < texto.length; i++) {
      var c = norm(texto.charAt(i));
      for (var j = 0; j < c.length; j++) { s += c.charAt(j); m.push(i); }
    }
    var r = [];
    ts.forEach(function (t) {
      var k = s.indexOf(t);
      while (k > -1) { r.push([m[k], m[k + t.length - 1] + 1]); k = s.indexOf(t, k + t.length); }
    });
    r.sort(function (a, b) { return a[0] - b[0]; });
    var pos = 0;
    r.forEach(function (x) {
      if (x[0] < pos) return;
      if (x[0] > pos) el.appendChild(document.createTextNode(texto.slice(pos, x[0])));
      var mk = document.createElement('mark');
      mk.textContent = texto.slice(x[0], x[1]);
      el.appendChild(mk);
      pos = x[1];
    });
    if (pos < texto.length) el.appendChild(document.createTextNode(texto.slice(pos)));
    return el;
  }

  function cierra() {
    panel.hidden = true;
    campo.setAttribute('aria-expanded', 'false');
  }
  function enlaces() { return Array.prototype.slice.call(panel.querySelectorAll('a')); }

  function pinta() {
    var v = campo.value.trim();
    var ts = norm(v).split(/\s+/).filter(function (x) { return x; });
    cuerpo.textContent = '';
    if (!datos || norm(v).length < MIN) { cierra(); return; }
    var pags = datos.paginas.filter(function (p) { return todos(p._todo, ts); });
    pags.forEach(function (p) { p._pt = puntuaPagina(p, ts); });
    pags.sort(function (a, b) { return b._pt - a._pt; });
    var libs = datos.libros.filter(function (l) { return todos(l._todo, ts); });
    libs.forEach(function (l) { l._pt = puntuaLibro(l, ts); });
    libs.sort(function (a, b) { return b._pt - a._pt; });
    var total = pags.length + libs.length;
    if (!total) { cierra(); return; }

    var usadas = [];
    GRUPOS.forEach(function (g) {
      var items;
      if (g.libros) items = libs;
      else {
        items = pags.filter(function (p) { return g.secs ? g.secs.indexOf(p.seccion) > -1 : usadas.indexOf(p) < 0; });
        items.forEach(function (p) { usadas.push(p); });
      }
      if (!items.length) return;
      var t = document.createElement('p');
      t.className = 'i-sug-t';
      t.appendChild(document.createTextNode(g.titulo + ' '));
      var n = document.createElement('small');
      n.textContent = '(' + items.length + ')';
      t.appendChild(n);
      cuerpo.appendChild(t);
      items.slice(0, POR_GRUPO).forEach(function (x) {
        var a = document.createElement('a');
        a.href = x.url;
        marca(a, x.titulo, ts);
        if (g.libros && x.autor) {
          var s = document.createElement('span');
          s.textContent = x.autor;
          a.appendChild(s);
        }
        cuerpo.appendChild(a);
      });
    });
    var todo = document.createElement('a');
    todo.className = 'i-sug-todo';
    todo.href = 'buscar/?q=' + encodeURIComponent(v);
    todo.textContent = TXT.todos + ' (' + total + ')';
    cuerpo.appendChild(todo);
    aviso.textContent = TXT.aviso + ' «' + v + '»: ' + total + (total === 1 ? TXT.uno : TXT.varios);
    panel.hidden = false;
    campo.setAttribute('aria-expanded', 'true');
  }

  function carga() {
    if (datos || cargando) return;
    cargando = true;
    fetch('buscar/indice.json').then(function (r) {
      if (!r.ok) throw new Error(r.status);
      return r.json();
    }).then(function (d) {
      datos = preparar(d);
      cargando = false;
      pinta();
    }).catch(function () { cargando = false; });
  }

  campo.addEventListener('focus', carga);
  campo.addEventListener('input', function () {
    carga();
    clearTimeout(temporizador);
    temporizador = setTimeout(pinta, 120);
  });
  campo.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') { cierra(); }
    else if (e.key === 'ArrowDown' && !panel.hidden) {
      var l = enlaces();
      if (l.length) { e.preventDefault(); l[0].focus(); }
    }
  });
  panel.addEventListener('keydown', function (e) {
    var l = enlaces(), i = l.indexOf(document.activeElement);
    if (e.key === 'ArrowDown' && i < l.length - 1) { e.preventDefault(); l[i + 1].focus(); }
    else if (e.key === 'ArrowUp') { e.preventDefault(); if (i > 0) l[i - 1].focus(); else campo.focus(); }
    else if (e.key === 'Escape') { cierra(); campo.focus(); }
  });
  document.addEventListener('click', function (e) { if (!form.contains(e.target)) cierra(); });
  form.addEventListener('focusout', function () {
    setTimeout(function () { if (!form.contains(document.activeElement)) cierra(); }, 0);
  });
  campo.addEventListener('focus', function () { if (cuerpo.firstChild) { panel.hidden = false; campo.setAttribute('aria-expanded', 'true'); } });
})();
