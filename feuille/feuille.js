// Petits plus de la feuille : tout reste lisible sans ce fichier.
(function () {
  'use strict';

  // Le schéma suit la partie qu'on lit : chaque partie a son dessin.
  var schema = document.querySelector('.colle');
  var parties = Array.prototype.slice.call(document.querySelectorAll('.part'));
  if (schema && parties.length) {
    var attente = false;
    var suivre = function () {
      attente = false;
      var etat = 0;
      if (getComputedStyle(schema).position === 'sticky') {
        parties.forEach(function (p, i) { if (p.getBoundingClientRect().top < innerHeight * 0.45) { etat = i + 1; } });
      }
      if (schema.dataset.etat !== String(etat)) { schema.dataset.etat = etat; }
    };
    var demander = function () { if (!attente) { attente = true; requestAnimationFrame(suivre); } };
    addEventListener('scroll', demander, { passive: true });
    addEventListener('resize', demander);
    suivre();
  }

  // Un tableau ou une commande plus large que l'écran se fait défiler au clavier.
  function defilables() {
    document.querySelectorAll('.tw, .cmd').forEach(function (z) {
      if (z.scrollWidth > z.clientWidth + 1) {
        z.tabIndex = 0;
        z.setAttribute('role', 'region');
        z.setAttribute('aria-label', z.matches('.cmd') ? 'Commandes, à faire défiler' : 'Tableau, à faire défiler');
      } else if (z.tabIndex === 0) {
        ['tabindex', 'role', 'aria-label'].forEach(function (n) { z.removeAttribute(n); });
      }
    });
  }
  defilables();
  addEventListener('resize', defilables);
  document.querySelectorAll('details').forEach(function (d) { d.addEventListener('toggle', defilables); });
  if (document.fonts) { document.fonts.ready.then(defilables); }

  // Un lien vers un endroit rangé dans une fiche fermée ouvre la fiche.
  function ouvrir(id) {
    var cible = id && document.getElementById(id);
    if (!cible) { return; }
    // Une fiche sans compte rendu à part : le lien ouvre aussi son contenu.
    var seule = cible.matches('.projet') && !cible.querySelector('h4 a') && cible.querySelector('details');
    var d = seule || cible.closest('details');
    var ferme = false;
    while (d) { if (!d.open) { d.open = true; ferme = true; } d = d.parentElement.closest('details'); }
    if (ferme) { cible.scrollIntoView(); }
  }
  var ancre = function () { try { ouvrir(decodeURIComponent(location.hash.slice(1))); } catch (e) { /* ancre illisible */ } };
  addEventListener('hashchange', ancre);
  document.addEventListener('click', function (e) {
    var a = e.target.closest('a[href^="#"]');
    if (a) { ouvrir(a.getAttribute('href').slice(1)); }
  });
  ancre();

  // Déplier ou replier d'un coup tout le compte rendu.
  var suites = Array.prototype.slice.call(document.querySelectorAll('.suite-partie, .annexe'));
  if (suites.length > 1) {
    var tout = document.createElement('button');
    tout.type = 'button';
    tout.className = 'tout';
    var nommer = function () { tout.textContent = suites.every(function (d) { return d.open; }) ? 'Tout replier' : 'Tout déplier'; };
    tout.addEventListener('click', function () {
      var ouvre = !suites.every(function (d) { return d.open; });
      suites.forEach(function (d) { d.open = ouvre; });
      nommer();
    });
    suites.forEach(function (d) { d.addEventListener('toggle', nommer); });
    nommer();
    document.querySelector('.suite-cr').prepend(tout);
  }

  // Les petits dessins se tracent au stylo quand ils arrivent à l'écran.
  var dessins = Array.prototype.slice.call(document.querySelectorAll('.petit-dessin'));
  if ('IntersectionObserver' in window && document.body.animate) {
    var tracer = function (d) {
      d.style.opacity = '';
      d.querySelectorAll('path, circle, ellipse, text').forEach(function (t, i) {
        var regle = { duration: 520, delay: Math.min(i * 90, 900), easing: 'ease-out', fill: 'backwards' };
        if (t.matches('text, .tirets')) { t.animate([{ opacity: 0 }, { opacity: 1 }], regle); return; }
        t.setAttribute('pathLength', 1);
        t.animate([{ strokeDasharray: '1 1', strokeDashoffset: 1, opacity: 0 }, { opacity: 1, offset: 0.05 }, { strokeDasharray: '1 1', strokeDashoffset: 0, opacity: 1 }], regle);
      });
    };
    var veilleur = new IntersectionObserver(function (vus) {
      vus.forEach(function (v) { if (v.isIntersecting) { veilleur.unobserve(v.target); tracer(v.target); } });
    }, { threshold: 0.4 });
    dessins.forEach(function (d) { d.style.opacity = 0; veilleur.observe(d); });
  }

  // Pause des schémas animés de la veille.
  document.querySelectorAll('[data-anim]').forEach(function (zone) {
    var bouton = zone.querySelector('.pause');
    if (!bouton) { return; }
    bouton.hidden = false;
    bouton.addEventListener('click', function () {
      var arret = zone.classList.toggle('en-pause');
      bouton.textContent = arret ? 'Relancer le trafic' : 'Mettre en pause le trafic';
    });
  });

  // Un tableau plus large que l'écran le dit, dans mon écriture, tant qu'on ne l'a pas fait glisser.
  document.querySelectorAll('.tw').forEach(function (zone) {
    var mot = document.createElement('p');
    mot.className = 'a-glisser';
    mot.textContent = 'Glissez le tableau pour voir la suite';
    mot.hidden = true;
    zone.after(mot);
    new ResizeObserver(function () { mot.hidden = zone.scrollWidth - zone.clientWidth < 12; }).observe(zone);
    zone.addEventListener('scroll', function () { mot.hidden = true; }, { once: true, passive: true });
  });

  // À l'impression, toutes les fiches sont ouvertes.
  var fermees = [];
  addEventListener('beforeprint', function () {
    fermees = Array.prototype.slice.call(document.querySelectorAll('details:not([open])'));
    fermees.forEach(function (d) { d.open = true; });
    dessins.forEach(function (d) { d.style.opacity = ''; });
  });
  addEventListener('afterprint', function () { fermees.forEach(function (d) { d.open = false; }); });
})();
