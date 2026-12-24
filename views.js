/*!
 * AI Capability Governance and Implementation: views.js
 * Two things that make a very long page usable (D-47, D-48):
 *   1. One view at a time. The address (#...) decides which section or chapter shows. Everything stays in the HTML, so the
 *      page still reads in full without JavaScript, and "Show everything on one page" (?view=all) turns this off.
 *   2. Search in your own words. Ranks questions, tools, chapters, sections, terms and sources, and links to them.
 * No network calls; nothing typed leaves the browser. Licence: MIT (code) / CC BY 4.0 (content).
 */
(function () {
  'use strict';
  var doc = document.documentElement;
  var $ = function (id) { return document.getElementById(id); };
  var list = function (sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); };
  var content = document.querySelector('.content');
  if (!content) { return; }

  /* ---------- 1. Views ---------- */
  var showAll = /[?&]view=all(&|$)/.test(location.search);
  var hero = $('top'), playbook = $('playbook');
  var sections = Array.prototype.filter.call(content.children, function (e) { return e.tagName === 'SECTION'; });
  var chapters = list('.pb-ch'), parts = list('.pb-part'), panels = list('.pb-panel', playbook);
  var home = [hero, $('questions'), $('start-here')];
  var intro = Array.prototype.filter.call(playbook.querySelector('.wrap').children, function (e) { return panels.indexOf(e) < 0; });
  var baseTitle = document.title;

  function off(els, hidden) { els.forEach(function (e) { e.classList.toggle('v-off', hidden(e)); }); }

  /* Which view holds this element? Returns {key, focus} and shows only that view. */
  function show(el) {
    var chapter = el.closest('.pb-ch'), panel = el.closest('.pb-panel'), part = el.closest('.pb-part');
    var section = sections.filter(function (s) { return s.contains(el); })[0];
    var isHome = !section || home.indexOf(section) >= 0;
    var inBook = section === playbook;
    if (!chapter && part) { panel = null; }                    // a part opens its tile in the contents
    if (panel && panel.id === 'pb-read' && !chapter) { panel = null; }
    off([hero], function () { return !isHome; });
    off(sections, function (s) { return isHome ? home.indexOf(s) < 0 : s !== section; });
    if (inBook) {
      off(intro, function () { return !!(chapter || panel); });
      off(panels, function (p) { return chapter ? p.id !== 'pb-read' : p !== panel; });
      off(parts, function (p) { return !chapter || !p.contains(chapter); });
      off(list('.pb-parthead'), function () { return !!chapter; });
      off(chapters, function (c) { return c !== chapter; });
      if (chapter) { panels[0].hidden = false; }
      if (panel) { panel.hidden = false; }
    }
    var tile = part && !chapter ? document.querySelector('.pb-tile[data-part="' + part.id.slice(5) + '"]') : null;
    if (tile) { tile.open = true; }
    var view = chapter || panel || (isHome ? hero : section);
    return { key: isHome ? 'top' : (view.id || 'top'), view: view, land: tile || el };
  }

  var current = null;
  function go(first) {
    var id = location.hash.slice(1);
    if (id === 'main') { return; }                             // the skip link stays in the view it was used in
    var el = /^[\w-]+$/.test(id) ? $(id) : null;
    if (!el && id && !first) { return; }
    var r = show(el || hero), changed = r.key !== current;
    current = r.key;
    var h = r.view.querySelector('h1,h2,h3');
    document.title = r.key === 'top' || !h ? baseTitle : h.textContent.trim() + ' | AI Capability Governance';
    if (r.land.tagName === 'DETAILS') { r.land.open = true; }
    if (first && !id) { return; }
    /* Land on the target. A new view starts at its top and hands focus to its heading, so a screen reader announces it. */
    var land = function () {
      var whole = r.land === r.view || r.view.classList.contains('pb-panel') || r.land === playbook || r.key === 'top' && r.land === hero;
      if (whole) { window.scrollTo({ top: 0, behavior: 'instant' }); } else { r.land.scrollIntoView({ block: 'start', behavior: 'instant' }); }
      var f = whole ? h : r.land.querySelector('summary,h2,h3') || r.land;
      if (changed && f) {
        if (f.tagName !== 'SUMMARY') { f.tabIndex = -1; }
        f.focus({ preventScroll: true });
      }
    };
    window.setTimeout(land, 80);
    /* On a slow first load the browser does its own jump to the address after this; land again once loading ends (D-51). */
    if (first && document.readyState !== 'complete') {
      var moved = false;                                       // never pull back a reader who has already started
      ['wheel', 'touchstart', 'keydown'].forEach(function (ev) { window.addEventListener(ev, function () { moved = true; }, { once: true, passive: true }); });
      window.addEventListener('load', function () { window.setTimeout(function () { if (!moved) { land(); } }, 80); }, { once: true });
    }
  }
  if (!showAll) {
    doc.classList.add('view-one');
    go(true);
    window.addEventListener('hashchange', function () { go(false); });
    /* The same link twice changes no address, so no hashchange fires: show it again anyway. */
    document.addEventListener('click', function (e) {
      var a = e.target.closest('a[href^="#"]');
      if (a && a.getAttribute('href') === location.hash) { go(false); }
    });
  }
  list('[data-view-toggle]').forEach(function (a) {
    a.href = showAll ? location.pathname : '?view=all';
    a.textContent = showAll ? 'Show one page at a time' : 'Show everything on one page';
  });

  /* ---------- 2. Search ---------- */
  var STOP = ' a an and any are as at be by can could do does for from get got has have how i if in into is it its like me my need of on or our out put should so some that the their them there this to up us use used using was we what when where which who why will with would you your ai ';
  /* Words people use, and the words the portal uses for the same thing. */
  var SAME = {
    dpia: 'data protection impact assessment', atrs: 'transparency record', notetaker: 'transcription', note: 'transcription', taker: 'transcription',
    buy: 'procurement commercial', purchase: 'procurement commercial', licence: 'licensing cost', license: 'licence licensing cost', copilot: 'assistant',
    approved: 'approval catalogue', allowed: 'approved', blocked: 'approved', training: 'learning academy', course: 'training learning',
    environment: 'carbon sustainable', green: 'carbon sustainable', climate: 'carbon sustainable', job: 'workforce skills', jobs: 'workforce skills',
    sensitive: 'classification', rules: 'policy principles', safely: 'safe', accessible: 'accessibility', accessibility: 'accessible', disabled: 'accessibility'
  };
  var norm = function (s) { return s.toLowerCase().replace(/[’']/g, '').replace(/[^a-z0-9]+/g, ' ').trim(); };
  /* Light stemming, so "agents" finds "agent" and "building" finds "build". */
  var stem = function (w) { return w.length > 5 ? w.replace(/(ing|ies|es|ed|s)$/, '') : w.length > 3 ? w.replace(/s$/, '') : w; };
  var index = null;

  function text(el) { return el ? el.textContent.replace(/\s+/g, ' ').trim() : ''; }
  function build() {
    var out = [];
    function add(kind, weight, title, body, href, also) {
      out.push({ kind: kind, w: weight, title: title, body: body, href: href, t: ' ' + norm(title), a: ' ' + norm(also || ''), b: ' ' + norm(body) });
    }
    list('.qa').forEach(function (q) { add('Question', 1.5, text(q.querySelector('summary')), text(q.querySelector('.qa-body p')), '#' + q.id, q.getAttribute('data-also')); });
    list('#tools details[id]').forEach(function (d) {
      add('Tool', 1.2, text(d.querySelector('summary')).replace(/^\d+\.\s*/, ''), text(d.querySelector('.details-body')), '#' + d.id);
    });
    add('Tool', 1.2, 'Can I use AI for this? Five questions', text($('pb-tool')), '#tool-route');
    chapters.forEach(function (c) {
      var link = document.querySelector('.pb-dsec a[data-ch="' + c.id.slice(3) + '"] .pb-dt');
      add('Chapter', 1, text(link) || text(c.querySelector('h3')), text(c.querySelector('.pb-lede')) + ' ' + text(c.querySelector('.pb-body')), '#' + c.id, text(c.querySelector('h3')));
    });
    sections.forEach(function (s) {
      if (s.id && s !== playbook && s.id !== 'questions' && s.id !== 'tools' && s.id !== 'glossary') { add('Section', 0.9, text(s.querySelector('h2')), text(s), '#' + s.id, s.id); }
    });
    list('#glList > div').forEach(function (g, i) {
      g.id = g.id || 'term-' + i;
      add('Term', 0.8, text(g.querySelector('dt')), text(g.querySelector('dd')), '#' + g.id);
    });
    return out;
  }

  function count(hay, needle) { var n = 0, i = hay.indexOf(' ' + needle); while (i >= 0 && n < 6) { n += 1; i = hay.indexOf(' ' + needle, i + 1); } return n; }
  function find(q) {
    index = index || build();
    var all = norm(q).split(' ').filter(Boolean);
    var words = all.filter(function (w) { return STOP.indexOf(' ' + w + ' ') < 0; });
    if (!words.length) { words = all; }
    words = words.slice(0, 12).map(function (w) { return { own: stem(w), same: (Object.hasOwn(SAME, w) ? SAME[w] : '').split(' ').filter(Boolean).map(stem) }; });
    if (!words.length) { return []; }
    var phrase = norm(q);
    return index.map(function (d) {
      var hit = 0, score = 0;
      words.forEach(function (w) {
        var s = (count(d.t, w.own) ? 10 : 0) + (count(d.a, w.own) ? 7 : 0) + count(d.b, w.own);
        w.same.forEach(function (x) { s += (count(d.t, x) ? 3 : 0) + (count(d.a, x) ? 2 : 0) + count(d.b, x) * 0.2; });
        if (s > 0) { hit += 1; score += s; }
      });
      if (phrase.length > 3 && d.t.indexOf(' ' + phrase) >= 0) { score += 12; }
      return { d: d, s: score * d.w * Math.pow(hit / words.length, 2) };
    }).filter(function (r) { return r.s >= 1; }).sort(function (a, b) { return b.s - a.s; });
  }

  function snippet(d, q) {
    var w = norm(q).split(' ').filter(function (x) { return x.length > 2 && STOP.indexOf(' ' + x + ' ') < 0; })[0];
    var i = w ? d.body.toLowerCase().indexOf(stem(w)) : -1;
    var start = d.kind === 'Question' || i < 60 ? 0 : d.body.indexOf(' ', i - 50) + 1;
    var s = d.body.slice(start, start + 150);
    return (start ? '… ' : '') + (d.body.length > start + 150 ? s.replace(/\s\S*$/, '') + ' …' : s);
  }

  /* One search box: label, input, status line and a list of links. Used in the masthead and on the home view. */
  var MAX = 6;
  function box(host, id, label, onPick) {
    var form = document.createElement('form'); form.className = 'vs'; form.setAttribute('role', 'search');
    var l = document.createElement('label'); l.htmlFor = id; l.textContent = label;
    var input = document.createElement('input');
    input.type = 'search'; input.id = id; input.maxLength = 120; input.autocomplete = 'off';
    input.placeholder = 'For example: note-taker in meetings';
    var status = document.createElement('p'); status.className = 'vs-count'; status.setAttribute('role', 'status');
    if (id === 'siteSearch') { status.id = 'ssCount'; }
    var ul = document.createElement('ul'); ul.className = 'vs-list'; ul.hidden = true;
    [l, input, status, ul].forEach(function (e) { form.appendChild(e); });
    host.appendChild(form);
    var timer = null, limit = MAX;
    function render() {
      var q = input.value.trim();
      ul.textContent = ''; ul.hidden = true; status.textContent = '';
      if (q.length < 2) { return; }
      var res = find(q);
      status.textContent = !res.length ? 'Nothing found for “' + q + '”. Try one or two main words.' :
        res.length + (res.length === 1 ? ' result' : ' results') + (res.length > limit ? '. Showing the best ' + limit + '.' : '.');
      res.slice(0, limit).forEach(function (r) {
        var li = document.createElement('li'), a = document.createElement('a');
        a.href = r.d.href;
        [['vs-kind', r.d.kind], ['vs-title', r.d.title], ['vs-snip', snippet(r.d, q)]].forEach(function (p) {
          var s = document.createElement('span'); s.className = p[0]; s.textContent = p[1]; a.appendChild(s); a.appendChild(document.createTextNode(' '));
        });
        a.addEventListener('click', function () { if (onPick) { onPick(); } });
        li.appendChild(a); ul.appendChild(li);
      });
      if (res.length > limit) {
        var more = document.createElement('li'), b = document.createElement('button');
        b.type = 'button'; b.className = 'btn btn-secondary btn-sm'; b.textContent = 'Show more results';
        b.addEventListener('click', function () { var from = limit; limit += 14; render(); var n = ul.children[from]; if (n) { n.firstChild.focus(); } });
        more.appendChild(b); ul.appendChild(more);
      }
      ul.hidden = !res.length;
    }
    input.addEventListener('input', function () { limit = MAX; window.clearTimeout(timer); timer = window.setTimeout(render, 140); });
    form.addEventListener('submit', function (e) { e.preventDefault(); window.clearTimeout(timer); render(); var a = ul.querySelector('a'); if (a) { a.focus(); } });
    return { input: input, clear: function () { input.value = ''; render(); } };
  }

  if ($('heroSearch')) { box($('heroSearch'), 'homeSearch', 'Search in your own words'); }
  var btn = $('searchBtn'), header = document.querySelector('.site-header');
  if (btn && header) {
    var panel = document.createElement('div');
    panel.className = 'vs-panel no-print'; panel.id = 'searchPanel'; panel.hidden = true;
    header.appendChild(panel);
    var close = function () { panel.hidden = true; btn.setAttribute('aria-expanded', 'false'); };
    var top = box(panel, 'siteSearch', 'Search the whole site', close);
    var open = function () { panel.hidden = false; btn.setAttribute('aria-expanded', 'true'); top.input.focus(); };
    btn.addEventListener('click', function () { if (panel.hidden) { open(); } else { top.clear(); close(); } });
    document.addEventListener('keydown', function (e) {
      if (e.key === '/' && !/^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement.tagName)) { e.preventDefault(); open(); }
      if (e.key === 'Escape' && !panel.hidden) { top.clear(); close(); btn.focus(); }
    });
  }
}());
