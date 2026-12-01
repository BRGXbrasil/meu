/* Default MEU presentation. Never persist a theme or touch application data. */
(function () {
  'use strict';

  var root = document.documentElement;
  var script = document.currentScript;
  var base = new URL('../', script.src);
  var modules = ['Dashboard', 'Rotina', 'Metas', 'Caixa', 'Oracle', 'Recamier',
    'Pet', 'Estilo', 'Reeducacao', 'Descobertas', 'Biblioteca'];
  var allowed = new Set([base.pathname, new URL('index.html', base).pathname]);
  modules.forEach(function (name) {
    allowed.add(new URL('standalone/BRGX ' + name + '.html', base).pathname);
  });

  root.dataset.preview = 'apple';
  root.dataset.previewPage = window.location.pathname.startsWith(new URL('standalone/', base).pathname)
    ? decodeURIComponent(window.location.pathname.split('/').pop()).replace('BRGX ', '').replace('.html', '').toLowerCase()
    : 'home';
  var stylesheet = document.createElement('link');
  stylesheet.rel = 'stylesheet';
  stylesheet.href = new URL('assets/brgx-apple-preview.css?v=2', base).href;
  document.head.appendChild(stylesheet);
  var themeColor = document.querySelector('meta[name="theme-color"]');
  if (themeColor) themeColor.content = '#f5f5f7';

  // Keep existing preview bookmarks working; normal navigation needs no parameter.
  if (new URLSearchParams(window.location.search).get('preview') !== 'apple') return;

  function updateLink(link) {
    var href = link.getAttribute('href');
    if (!href || href.charAt(0) === '#' || link.hasAttribute('download')) return;
    var url;
    try { url = new URL(href, window.location.href); } catch (_) { return; }
    if (url.origin !== window.location.origin || !allowed.has(url.pathname)) return;
    if (url.searchParams.get('preview') === 'apple') return;
    url.searchParams.set('preview', 'apple');
    link.setAttribute('href', url.pathname + url.search + url.hash);
  }

  function updateLinks(node) {
    if (node.nodeType !== 1) return;
    if (node.matches('a[href]')) updateLink(node);
    node.querySelectorAll('a[href]').forEach(updateLink);
  }

  document.addEventListener('DOMContentLoaded', function () {
    updateLinks(document.body);
    new MutationObserver(function (mutations) {
      mutations.forEach(function (mutation) {
        if (mutation.type === 'attributes') updateLink(mutation.target);
        else mutation.addedNodes.forEach(updateLinks);
      });
    }).observe(document.body, { childList: true, subtree: true, attributes: true, attributeFilter: ['href'] });
  });
})();
