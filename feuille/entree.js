// L'entrée du site : un bureau vu du dessus, la caméra descend vers le cahier, il s'ouvre et sa page devient la page d'accueil.
// Le bureau est une image calculée dans Blender (_outils/bureau), posée sur son relief pour que la caméra puisse bouger. Le cahier s'ouvre en direct.
// Elle joue à la première visite et à chaque actualisation, jamais en revenant d'une autre page ; « ?bureau » dans l'adresse la rejoue aussi. Sans WebGL 2, sans carte graphique ou si les images tardent, il n'y a pas d'entrée.
(function () {
  'use strict';
  var version = document.currentScript.src.split('?')[1] || '';
  var vue = false;
  try { vue = localStorage.getItem('entree') === 'vue'; } catch (e) { vue = true; } // mémoire bloquée : pas d'entrée, plutôt qu'une entrée à chaque page
  var trajet = performance.getEntriesByType('navigation')[0], actualisee = !!trajet && trajet.type === 'reload';
  if (!actualisee && (location.hash || (vue && !/[?&]bureau\b/.test(location.search)))) { return; }
  var racine = document.documentElement;
  var scene = document.createElement('canvas');
  var gl = scene.getContext('webgl2', { antialias: true, alpha: true, failIfMajorPerformanceCaveat: true });
  if (!gl) { return; }
  var carte = gl.getExtension('WEBGL_debug_renderer_info');
  if (carte && /swiftshader|llvmpipe|software|basic render/i.test(gl.getParameter(carte.UNMASKED_RENDERER_WEBGL))) { return; }
  scene.className = 'entree-scene';
  scene.setAttribute('aria-hidden', 'true');
  racine.appendChild(scene);
  if (actualisee) { // le cahier s'ouvre sur le haut de l'accueil : on ne revient pas à l'endroit où l'on était
    if (location.hash) { history.replaceState(null, '', location.pathname + location.search); }
    history.scrollRestoration = 'manual';
    addEventListener('load', function () { setTimeout(function () { history.scrollRestoration = 'auto'; }, 0); });
  }
  var fini = false;
  var gestes = ['pointerdown', 'wheel', 'touchmove', 'keydown'];
  function finir() {
    if (fini) { return; }
    fini = true;
    gestes.forEach(function (g) { removeEventListener(g, finir); });
    scene.classList.add('partie');
    setTimeout(function () { scene.remove(); var x = gl.getExtension('WEBGL_lose_context'); if (x) { x.loseContext(); } }, 260);
  }
  gestes.forEach(function (g) { addEventListener(g, finir, { passive: true }); });
  addEventListener('resize', function () { if (W && racine.clientWidth !== W) { finir(); } });
  setTimeout(finir, 9000);

  var W, H, R, P; // la fenêtre, ses pixels par point, et la page du cahier dans la même unité
  var doux = function (x) { x = Math.min(1, Math.max(0, x)); return x * x * x * (x * (x * 6 - 15) + 10); };
  var part = function (t, a, b) { return Math.min(1, Math.max(0, (t - a) / (b - a))); };

  // --- la page, recopiée ---
  function toile(l, h) { var c = document.createElement('canvas'); c.width = Math.round(l * R); c.height = Math.round(h * R); var x = c.getContext('2d'); x.scale(R, R); return x; }
  function carreaux(x, g, l, h) { // g : ce qui dépasse à gauche de l'écran
    x.fillStyle = '#fff'; x.fillRect(-g, 0, g + l, h);
    // comme dans la feuille de style : les lignes partent du bas de la page
    var i, bas = Math.round(racine.getBoundingClientRect().bottom) - 1;
    x.fillStyle = '#e2e7fa'; for (i = -32 * Math.floor(g / 32); i < l; i += 32) { x.fillRect(i, 0, 1, h); }
    x.fillStyle = '#f1f4fd'; for (i = bas % 8; i < h; i += 8) { x.fillRect(-g, i, g + l, 1); }
    x.fillStyle = '#d0d7f3'; for (i = bas % 32; i < h; i += 32) { x.fillRect(-g, i, g + l, 1); }
  }
  // un élément du dessin, dans le repère du dessin
  function trace(x, f) {
    if (f.closest('defs') || f.matches('.rond, .zone')) { return; }
    var s = getComputedStyle(f), g = function (a) { return +f.getAttribute(a) || 0; };
    var m = f.ownerSVGElement.getScreenCTM().inverse().multiply(f.getScreenCTM());
    x.save();
    x.transform(m.a, m.b, m.c, m.d, m.e, m.f);
    x.globalAlpha = +s.opacity;
    if (f.matches('text')) {
      x.font = s.fontWeight + ' ' + s.fontSize + ' ' + s.fontFamily;
      x.textRendering = 'geometricPrecision';
      x.textAlign = s.textAnchor === 'middle' ? 'center' : s.textAnchor === 'end' ? 'right' : 'left';
      x.fillStyle = s.fill; x.fillText(f.textContent, g('x'), g('y'));
    } else {
      var c = new Path2D(f.getAttribute('d') || undefined);
      if (!f.matches('path')) { c.ellipse(g('cx'), g('cy'), g('rx') || g('r'), g('ry') || g('r'), 0, 0, 7); }
      if (s.fill !== 'none') { x.fillStyle = s.fill; x.fill(c); }
      if (s.stroke !== 'none') {
        x.strokeStyle = s.stroke; x.lineWidth = parseFloat(s.strokeWidth); x.lineCap = s.strokeLinecap; x.lineJoin = s.strokeLinejoin;
        if (s.strokeDasharray !== 'none') { x.setLineDash(s.strokeDasharray.split(/[ ,]+/).map(parseFloat)); }
        x.stroke(c);
      }
    }
    x.restore();
  }
  // Le premier écran, recopié tel qu'il est affiché.
  function ecran() {
    var x = toile(P.l, P.h);
    x.translate(P.x, 0);
    carreaux(x, P.x, P.l - P.x, P.h);
    if (W > 1100) { x.fillStyle = '#e2566b'; x.fillRect(417, 0, 2, P.h); }
    var dansEcran = function (r) { return r.width && r.top < P.h && r.bottom > 0; };
    var marche = document.createTreeWalker(document.querySelector('.une'), NodeFilter.SHOW_TEXT);
    var n, zone = document.createRange();
    while ((n = marche.nextNode())) {
      var p = n.parentElement;
      if (!n.data.trim() || p.closest('svg, .vh')) { continue; }
      var s = getComputedStyle(p), mot, mots = /\S+/g;
      x.font = s.fontWeight + ' ' + s.fontSize + ' ' + s.fontFamily;
      x.fillStyle = s.color;
      var haut = x.measureText('M').fontBoundingBoxAscent, lien = p.closest('a');
      while ((mot = mots.exec(n.data))) {
        zone.setStart(n, mot.index); zone.setEnd(n, mot.index + mot[0].length);
        var r = zone.getBoundingClientRect();
        if (!dansEcran(r)) { continue; }
        x.fillText(mot[0], r.left, r.top + haut);
        if (lien) { x.fillRect(r.left, r.top + haut + 5, r.width + (n.data[mots.lastIndex] === ' ' ? 8 : 0), 2); }
      }
    }
    document.querySelectorAll('.une svg').forEach(function (d) {
      if (!d.getClientRects().length) { return; }
      var m = d.getScreenCTM(), v = d.viewBox.baseVal, k = m.a * R, main = d.querySelector('g[filter]');
      // les traits du groupe filtré, à l'échelle du dessin, puis le même tremblé que sur la page
      var y = toile((v.x + v.width) * m.a, (v.y + v.height) * m.a);
      y.scale(m.a, m.a);
      main.querySelectorAll('path, circle, ellipse, text').forEach(function (f) { trace(y, f); });
      var f = document.querySelector(main.getAttribute('filter').slice(4, -1)).cloneNode(true);
      f.id = 'tremble-entree';
      f.setAttribute('x', 0); f.setAttribute('y', 0); f.setAttribute('width', y.canvas.width); f.setAttribute('height', y.canvas.height);
      f.firstElementChild.setAttribute('baseFrequency', f.firstElementChild.getAttribute('baseFrequency') / k);
      f.lastElementChild.setAttribute('scale', f.lastElementChild.getAttribute('scale') * k);
      d.appendChild(f);
      var z = document.createElement('canvas'); z.width = y.canvas.width; z.height = y.canvas.height;
      var zx = z.getContext('2d');
      if ('filter' in zx) { zx.filter = 'url(#tremble-entree)'; }
      zx.drawImage(y.canvas, 0, 0);
      f.remove();
      x.drawImage(z, m.e, m.f, z.width / R, z.height / R);
      x.save(); x.transform(m.a, m.b, m.c, m.d, m.e, m.f);
      d.querySelectorAll('path, circle, ellipse, text').forEach(function (f) { if (!main.contains(f)) { trace(x, f); } });
      x.restore();
    });
    return x.canvas;
  }

  // --- les mesures du bureau, en centimètres (données par _outils/bureau/scene.py) ---
  var debout = innerHeight > innerWidth;
  var BUREAU = debout
    ? { nom: 'debout', cible: [0, 5.5, 2], oeil: [0, -62.8318, 155.4756], fx: 0.161965, fy: 0.323929, cadre: [0.000000, 0.509714, 0.704571, 0.246000], grille: [300, 600] }
    : { nom: 'large', cible: [0, 12.6, 3], oeil: [0, -63.6704, 152.6891], fx: 0.4465, fy: 0.235, cadre: [0.302566, 0.600240, 0.273493, 0.346174], grille: [800, 421] };
  var CAHIER = { x: 0, y: -8.6, tourne: 3 * Math.PI / 180, l: 17.6, h: 22.6 }, PAGE = { g: -8.65, l: 17.1, h: 22 };
  var moins = function (a, b) { return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]; };
  var fois = function (a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; };
  var croix = function (a, b) { return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; };
  var unite = function (a) { var n = Math.sqrt(fois(a, a)); return [a[0] / n, a[1] / n, a[2] / n]; };
  var entre = function (a, b, k) { return a.map(function (v, i) { return v + (b[i] - v) * k; }); };
  function repere(oeil, cible, haut) { var f = unite(moins(cible, oeil)), d = unite(croix(f, haut)); return { o: oeil, f: f, d: d, h: croix(d, f) }; }

  var TETE = '#version 300 es\nprecision highp float; precision highp int; precision highp sampler2D;\n';
  // photo(p) : où le point p du bureau se trouve sur l'image calculée ; local(p) : le point dans le repère du cahier
  var COMMUN = TETE + `uniform mat4 vue; uniform vec3 o0, d0, h0, f0; uniform vec2 fov0; uniform vec4 cadre; uniform vec4 pose;
  vec2 photo(vec3 p) { vec3 v = p - o0; float z = dot(v, f0); return vec2(dot(v, d0) / z / fov0.x, -dot(v, h0) / z / fov0.y) * .5 + .5; }
  vec2 pres(vec2 u) { return (u - cadre.xy) / cadre.zw; }
  vec2 local(vec2 p) { p -= pose.xy; return vec2(dot(p, pose.zw), dot(p, vec2(-pose.w, pose.z))); }
  vec3 monde(vec3 p) { return vec3(pose.xy + p.x * pose.zw + p.y * vec2(-pose.w, pose.z), p.z); }
  `;
  var SOL_S = COMMUN + `in vec2 q; out vec2 uv; out vec3 pos; uniform sampler2D relief;
  void main() {
    float h = texelFetch(relief, ivec2(q * vec2(textureSize(relief, 0) - 1) + .5), 0).r * 25.5;
    vec3 v = f0 + d0 * (q.x * 2. - 1.) * fov0.x - h0 * (q.y * 2. - 1.) * fov0.y;
    pos = o0 + v * (h - o0.z) / v.z; uv = q;
    gl_Position = vue * vec4(pos, 1.);
  }`;
  var SOL_C = COMMUN + `in vec2 uv; in vec3 pos; out vec4 sortie; uniform sampler2D loin, ferme, ouvert; uniform float t, voile;
  void main() {
    vec2 c = pres(uv), b = min(c, 1. - c), l = local(pos.xy);
    float m = smoothstep(0., .03, min(b.x, b.y));
    vec3 k = mix(texture(loin, uv).rgb, texture(ferme, c).rgb, m);
    // à droite de la reliure, les pages se découvrent tout de suite ; à gauche, la couverture n'est posée qu'à la fin
    float d = l.x > -8.8 ? smoothstep(.03, .2, t) : smoothstep(.93, 1., t);
    k = mix(k, texture(ouvert, c).rgb, m * d);
    vec2 r = abs(l - vec2(-17.65, 0.)) - vec2(8.8, 11.3); float a = 3.5 * (1.3 - t);
    k *= 1. - .45 * smoothstep(.55, .95, t) * (1. - smoothstep(.93, 1., t)) * smoothstep(a, -a, max(r.x, r.y));
    sortie = vec4(k * voile, voile);
  }`;
  // Une feuille ou la couverture : q.x va de la reliure au bord ; t : 0 fermée, 1 retournée à gauche
  var PAPIER_S = COMMUN + `in vec2 q; out vec2 uv; out vec3 pos, fermee, posee; out vec2 plat; uniform vec4 carton; uniform float t, courbe, haut, epais;
  void main() {
    uv = q; float a = t * 3.14159265, pas = q.x * carton.z / 24., x = 0., z = 0.;
    for (int k = 0; k < 24; k++) { float u = (float(k) + .5) / 24. * q.x, b = a + courbe * sin(a) * (u - .35); x += cos(b) * pas; z += sin(b) * pas; }
    // la reliure est à mi-hauteur : la feuille est posée en « haut » d'un côté, juste au-dessus du bureau de l'autre
    float milieu = .745, n = haut - milieu; vec2 dir = vec2(-sin(a), cos(a)) * (n + epais);
    float y = carton.y - q.y * carton.w;
    pos = monde(vec3(carton.x + x + dir.x, y, milieu + z + dir.y));
    plat = vec2(q.x * carton.z, (q.y - .5) * carton.w);
    fermee = monde(vec3(carton.x + q.x * carton.z, y, 1.3)); posee = monde(vec3(carton.x - q.x * carton.z, y, .2));
    gl_Position = vue * vec4(pos, 1.);
  }`;
  var PAPIER_C = COMMUN + `in vec2 uv; in vec3 pos, fermee, posee; in vec2 plat; out vec4 sortie;
  uniform sampler2D ferme, ouvert, encre; uniform int genre; uniform vec4 carton; uniform float t, coin, net, ombre, voile;
  void main() {
    vec2 v = vec2(max(plat.x - carton.z + coin, 0.), max(abs(plat.y) - carton.w * .5 + coin, 0.)); if (length(v) > coin && coin > 0.) discard;
    vec3 n = normalize(cross(dFdx(pos), dFdy(pos))); bool dessus = gl_FrontFacing;
    if (dot(n, f0) > 0. && genre == 0) n = -n;
    vec3 l = normalize(vec3(-.42, .4, .8)), c;
    if (genre == 0) { // la page du site, éclairée comme le papier du cahier ouvert
      vec3 e = texture(ouvert, pres(photo(vec3(pos.xy, 1.17)))).rgb / .93;
      e *= 1. - .34 * smoothstep(.55, -.1, uv.x - ombre) * smoothstep(-1., -.1, ombre); // l'ombre de la feuille qui se tourne
      e *= 1. - .3 * exp(-plat.x / .7);
      c = texture(encre, uv).rgb * mix(e, vec3(1.), net);
    } else {
      vec2 p = local(pos.xy); float a = t * 3.14159265; vec3 nn = n; if (nn.z * cos(a) < 0. ) nn = -nn; // la normale du recto
      if (abs(cos(a)) < .12) nn = monde(vec3(-1., 0., 0.)) - monde(vec3(0.));
      if (genre == 2) { sortie = vec4(vec3(.055, .13, .36) * voile, voile); return; }
      float recto = .68 + .32 * max(dot(nn, l), 0.) / l.z, verso = .87 + .13 * max(dot(-nn, l), 0.) / l.z;
      recto = min(recto, 1.04); verso = min(verso, 1.05) * mix(.92, 1., smoothstep(.1, .8, t));
      if (dessus) c = genre == 1 ? texture(ferme, pres(photo(fermee))).rgb * mix(1., recto, smoothstep(0., .06, t)) : texture(encre, uv).rgb * vec3(.93, .925, .91) * recto;
      else c = genre == 1 ? texture(ouvert, pres(photo(posee))).rgb * mix(verso, 1., smoothstep(.95, 1., t)) : texture(encre, uv).rgb * vec3(.9, .895, .88) * verso;
      if (genre == 3) c *= 1. - .25 * exp(-plat.x / .8);
    }
    sortie = vec4(c * voile, voile);
  }`;
  function programme(sommets, couleurs) {
    var p = gl.createProgram();
    [[gl.VERTEX_SHADER, sommets], [gl.FRAGMENT_SHADER, couleurs]].forEach(function (s) {
      var o = gl.createShader(s[0]); gl.shaderSource(o, s[1].trim()); gl.compileShader(o); gl.attachShader(p, o);
    });
    gl.bindAttribLocation(p, 0, 'q');
    gl.linkProgram(p);
    return p;
  }
  function prendre(p) {
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) { throw new Error(gl.getProgramInfoLog(p)); }
    gl.useProgram(p);
    var u = {};
    for (var i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) { var nom = gl.getActiveUniform(p, i).name.replace('[0]', ''); u[nom] = gl.getUniformLocation(p, nom); }
    return u;
  }
  // Lancés tout de suite : la carte graphique et le réseau travaillent pendant que la page se charge.
  var sol = programme(SOL_S, SOL_C), papier = programme(PAPIER_S, PAPIER_C);
  var images = Promise.all(['loin', 'ferme', 'ouvert', 'relief'].map(function (n) {
    var i = new Image(); i.src = 'feuille/entree/' + BUREAU.nom + '-' + n + '.webp?' + version; return i.decode().then(function () { return i; });
  }));
  images.catch(function () {}); // l'échec est traité plus bas, quand la page est prête
  function texture(image) {
    var x = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, x);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, image);
    gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    return x;
  }

  function grille(nx, ny) {
    var pts = new Float32Array((nx + 1) * (ny + 1) * 2), idx = new Uint32Array(nx * ny * 6), a, b, i = 0, j = 0, o, v = gl.createVertexArray();
    for (b = 0; b <= ny; b++) { for (a = 0; a <= nx; a++) { pts[i++] = a / nx; pts[i++] = b / ny; } }
    for (b = 0; b < ny; b++) { for (a = 0; a < nx; a++) { o = b * (nx + 1) + a; idx.set([o, o + nx + 1, o + 1, o + 1, o + nx + 1, o + nx + 2], j); j += 6; } }
    gl.bindVertexArray(v);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, pts, gl.STATIC_DRAW);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, idx, gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    return { v: v, n: idx.length };
  }

  function jouer(photos) {
    if (fini) { return; }
    try { localStorage.setItem('entree', 'vue'); } catch (e) { /* « ?bureau » seulement */ }
    W = racine.clientWidth; H = innerHeight;
    // la page du cahier est plus haute que l'écran (ou plus large, sur un téléphone) : l'écran en montre le haut
    P = { l: Math.max(W, H * PAGE.l / PAGE.h) }; P.h = P.l * PAGE.h / PAGE.l; P.x = Math.round((P.l - W) / 2);
    R = Math.min(devicePixelRatio || 1, 2);
    scene.width = W * R; scene.height = H * R; scene.style.width = W + 'px'; scene.style.height = H + 'px';
    R = Math.min(R, Math.min(4096, gl.getParameter(gl.MAX_TEXTURE_SIZE)) / Math.max(P.l, P.h));
    var encre = texture(ecran());
    var r1 = R; R = 1; var bl = toile(1024, 1317); carreaux(bl, 0, 1024, 1317); var vide = texture(bl.canvas); R = r1;
    var tx = photos.map(texture);
    gl.bindTexture(gl.TEXTURE_2D, tx[3]); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
    [tx[0], tx[1], tx[2], tx[3], encre].forEach(function (x, i) { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, x); });
    gl.activeTexture(gl.TEXTURE4);
    var aniso = gl.getExtension('EXT_texture_filter_anisotropic');
    if (aniso) { [encre, vide].forEach(function (x) { gl.bindTexture(gl.TEXTURE_2D, x); gl.texParameterf(gl.TEXTURE_2D, aniso.TEXTURE_MAX_ANISOTROPY_EXT, 8); }); }
    var terrain = grille(BUREAU.grille[0] - 1, BUREAU.grille[1] - 1), feuille = grille(48, 2);

    var c = Math.cos(CAHIER.tourne), s = Math.sin(CAHIER.tourne), z0 = repere(BUREAU.oeil, BUREAU.cible, [0, 1, 0]);
    var us = prendre(sol), up = prendre(papier);
    [[sol, us], [papier, up]].forEach(function (p) {
      gl.useProgram(p[0]); var u = p[1];
      gl.uniform3fv(u.o0, z0.o); gl.uniform3fv(u.d0, z0.d); gl.uniform3fv(u.h0, z0.h); gl.uniform3fv(u.f0, z0.f);
      gl.uniform2f(u.fov0, BUREAU.fx, BUREAU.fy); gl.uniform4fv(u.cadre, BUREAU.cadre); gl.uniform4f(u.pose, CAHIER.x, CAHIER.y, c, s);
      gl.uniform1i(u.loin, 0); gl.uniform1i(u.ferme, 1); gl.uniform1i(u.ouvert, 2); gl.uniform1i(u.relief, 3); gl.uniform1i(u.encre, 4);
    });

    // la caméra : du bureau entier jusqu'au haut de la page, exactement à la taille de l'écran
    var a = W / H, large = BUREAU.fx / BUREAU.fy, marge = 0.955;
    var fy = (a > large ? BUREAU.fx / a : BUREAU.fy) * marge, fx = fy * a;
    var vuL = PAGE.l * W / P.l, vuH = vuL / a, lx = PAGE.g + PAGE.l / 2, ly = PAGE.h / 2 - vuH / 2;
    var fin = [CAHIER.x + lx * c - ly * s, CAHIER.y + lx * s + ly * c, 1.16], dFin = vuL / 2 / fx;
    var v0 = moins(BUREAU.oeil, BUREAU.cible), d0 = Math.sqrt(fois(v0, v0)), angle0 = Math.atan2(-v0[1], v0[2]);
    function camera(k) {
      // on vise d'abord le cahier, puis on se redresse au-dessus de lui
      var vise = 1 - Math.pow(1 - k, 1.7), t = entre(BUREAU.cible, fin, vise), d = d0 * Math.pow(dFin / d0, k), an = angle0 * (1 - k), to = CAHIER.tourne * k;
      var z = repere([t[0] + d * Math.sin(an) * Math.sin(to), t[1] - d * Math.sin(an) * Math.cos(to), t[2] + d * Math.cos(an)], t, [-Math.sin(to), Math.cos(to), 0]);
      var n = 1, f = 500, A = -(f + n) / (f - n), B = -2 * f * n / (f - n), e = [-fois(z.d, z.o), -fois(z.h, z.o), fois(z.f, z.o)], m = [], i;
      for (i = 0; i < 3; i++) { m.push(z.d[i] / fx, z.h[i] / fy, -z.f[i] * A, z.f[i]); }
      m.push(e[0] / fx, e[1] / fy, e[2] * A + B, -e[2]);
      return m;
    }

    gl.viewport(0, 0, scene.width, scene.height); gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL);
    var DUREE = 4700, FEUILLES = 4;
    var image = function (ms) {
      var q = part(ms, 0, 3400); ms -= 1000 * q * q * (3 - 2 * q); // la descente prend une seconde de plus, sans à-coup
      var k = 0.035 * part(ms, 0, 900) + 0.965 * doux(part(ms, 450, 3500)), vue = camera(k), voile = part(ms, 0, 260);
      var t = part(ms, 1450, 2450); t = t * t * (3 - 2 * t);
      gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      gl.useProgram(sol); gl.bindVertexArray(terrain.v);
      gl.uniformMatrix4fv(us.vue, false, vue); gl.uniform1f(us.t, t); gl.uniform1f(us.voile, voile);
      gl.drawElements(gl.TRIANGLES, terrain.n, gl.UNSIGNED_INT, 0);
      gl.useProgram(papier); gl.bindVertexArray(feuille.v); gl.uniformMatrix4fv(up.vue, false, vue); gl.uniform1f(up.voile, voile);
      var net = doux(part(ms, 2700, 3480));
      var mettre = function (genre, carton, t, courbe, haut, epais, coin, image) {
        gl.bindTexture(gl.TEXTURE_2D, image); gl.uniform1i(up.genre, genre); gl.uniform4fv(up.carton, carton);
        gl.uniform1f(up.t, t); gl.uniform1f(up.courbe, courbe); gl.uniform1f(up.haut, haut); gl.uniform1f(up.epais, epais); gl.uniform1f(up.coin, coin);
        gl.drawElements(gl.TRIANGLES, feuille.n, gl.UNSIGNED_INT, 0);
      };
      var page = [PAGE.g, PAGE.h / 2, PAGE.l, PAGE.h], i;
      if (t > 0) {
        gl.uniform1f(up.net, net); var f = part(ms, 1640 + (FEUILLES - 1) * 130, 2560 + (FEUILLES - 1) * 130); gl.uniform1f(up.ombre, Math.cos(f * f * (3 - 2 * f) * Math.PI));
        mettre(0, page, 0, 0, 1.16, 0, 0.45 * (1 - net), encre);
        for (i = 0; i < FEUILLES; i++) {
          f = part(ms, 1640 + i * 130, 2560 + i * 130); f = f * f * (3 - 2 * f);
          mettre(3, page, f, -1.35, (f < 0.5 ? 1.18 + (FEUILLES - i) * 0.02 : 1.2 - i * 0.02), 0, 0.45, vide);
        }
      }
      // la couverture : le dessus, la garde, et la tranche du carton entre les deux
      var cv = [-CAHIER.l / 2, CAHIER.h / 2, CAHIER.l, CAHIER.h];
      if (t > 0.02 && t < 0.98) { for (i = 1; i < 6; i++) { mettre(2, cv, t, 0, 1.3, -0.02 * i, 0.55, vide); } }
      if (t > 0.02) { mettre(1, cv, t, 0, 1.3, -0.12, 0.55, vide); }
      mettre(1, cv, t, 0, 1.3, 0, 0.55, vide);
    };

    var debut = 0;
    var tour = function (ms) {
      if (fini) { return; }
      debut = debut || ms;
      image(ms - debut);
      if (ms - debut >= DUREE) { finir(); return; }
      requestAnimationFrame(tour);
    };
    // une image à blanc, pour que la carte graphique soit prête avant le départ
    image(3200); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4));
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    requestAnimationFrame(function () { requestAnimationFrame(tour); });
  }

  var attente = setTimeout(finir, 3500); // connexion trop lente : la page, tout de suite
  addEventListener('DOMContentLoaded', function () {
    Promise.all([images].concat(['400 20px Ecriture', '700 20px Ecriture'].map(function (f) { return document.fonts.load(f); }))).then(function (r) {
      clearTimeout(attente);
      requestAnimationFrame(function () { try { jouer(r[0]); } catch (e) { finir(); console.warn(e); } });
    }).catch(finir);
  });
})();
