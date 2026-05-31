// generate_pptx.js — Présentation Paris Tourism Graph
// Sarah · L3 MIAGE · Graphe et Open Data · 2025-2026
const PptxGenJS = require("pptxgenjs");

const pres = new PptxGenJS();
pres.layout = "LAYOUT_16x9"; // 10" × 5.625"
pres.author = "Sarah";
pres.title = "Carte Touristique Interactive de Paris";

// ── Palette ─────────────────────────────────────────────────────────────────
const C = {
  DARK:       "1F1208",   // fond sombre (titre/conclusion)
  AMBER:      "B45309",   // accent principal
  AMBER2:     "D97706",   // accent secondaire
  AMBER_PALE: "FEF3C7",   // fond encadrés
  CREAM:      "F8F3EC",   // fond slides claires
  CARD:       "FFFFFF",   // fond cartes
  INK:        "1F2937",   // texte principal
  MUTED:      "6B7280",   // texte secondaire
  WHITE:      "FFFFFF",
  CODE_BG:    "1E293B",   // fond blocs de code
  CODE_TEXT:  "E2E8F0",
};

const W = 10, H = 5.625; // dimensions slide

// ── Helpers ──────────────────────────────────────────────────────────────────

function mkShadow() {
  return { type: "outer", color: "7A5326", blur: 10, offset: 3, angle: 135, opacity: 0.13 };
}

/** Fond uniforme pour les slides de contenu */
function contentBg(slide) {
  slide.background = { color: C.CREAM };
}

/** Titre de section en haut de chaque slide de contenu */
function sectionTitle(slide, text, y = 0.28) {
  slide.addText(text, {
    x: 0.5, y, w: 9, h: 0.7,
    fontSize: 30, bold: true, color: C.AMBER,
    fontFace: "Calibri", margin: 0,
  });
}

/** Petite carte blanche avec ombre légère */
function card(slide, x, y, w, h, fill = C.CARD) {
  slide.addShape(pres.shapes.RECTANGLE, {
    x, y, w, h, fill: { color: fill },
    line: { color: "E8DDD0", width: 0.5 },
    shadow: mkShadow(),
  });
}

/** Badge numéroté ambré (cercle) */
function badge(slide, num, x, y, r = 0.26) {
  slide.addShape(pres.shapes.OVAL, {
    x: x - r, y: y - r, w: r * 2, h: r * 2,
    fill: { color: C.AMBER }, line: { color: C.AMBER, width: 0 },
  });
  slide.addText(String(num), {
    x: x - r, y: y - r, w: r * 2, h: r * 2,
    fontSize: 12, bold: true, color: C.WHITE,
    align: "center", valign: "middle", fontFace: "Calibri", margin: 0,
  });
}

/** Trait vertical ambré (accent gauche de carte) */
function leftAccent(slide, x, y, h) {
  slide.addShape(pres.shapes.RECTANGLE, {
    x, y, w: 0.06, h, fill: { color: C.AMBER }, line: { color: C.AMBER, width: 0 },
  });
}

// ════════════════════════════════════════════════════════════════════════════
// SLIDE 1 — TITRE
// ════════════════════════════════════════════════════════════════════════════
{
  const s = pres.addSlide();
  s.background = { color: C.DARK };

  // Bande ambrée à gauche
  s.addShape(pres.shapes.RECTANGLE, {
    x: 0, y: 0, w: 0.18, h: H,
    fill: { color: C.AMBER }, line: { color: C.AMBER, width: 0 },
  });

  // Tour Eiffel stylisée (trois rectangles empilés + base)
  const ex = 8.6, ey = 1.0;
  s.addShape(pres.shapes.ISOSCELES_TRIANGLE || pres.shapes.RECTANGLE, {
    x: ex + 0.1, y: ey, w: 0.5, h: 0.08,
    fill: { color: "D97706" }, line: { color: "D97706", width: 0 },
  });
  s.addShape(pres.shapes.RECTANGLE, {
    x: ex, y: ey + 0.05, w: 0.7, h: 0.5,
    fill: { color: "D97706" }, line: { color: "D97706", width: 0 },
  });
  s.addShape(pres.shapes.RECTANGLE, {
    x: ex - 0.15, y: ey + 0.5, w: 1.0, h: 0.35,
    fill: { color: "C96A10" }, line: { color: "C96A10", width: 0 },
  });
  s.addShape(pres.shapes.RECTANGLE, {
    x: ex - 0.35, y: ey + 0.8, w: 1.4, h: 0.3,
    fill: { color: "B45309" }, line: { color: "B45309", width: 0 },
  });
  s.addShape(pres.shapes.RECTANGLE, {
    x: ex - 0.5, y: ey + 1.05, w: 1.7, h: 0.15,
    fill: { color: "9A3D07" }, line: { color: "9A3D07", width: 0 },
  });
  // Jambes
  s.addShape(pres.shapes.RECTANGLE, {
    x: ex - 0.45, y: ey + 1.18, w: 0.3, h: 0.55,
    fill: { color: "9A3D07" }, line: { color: "9A3D07", width: 0 },
  });
  s.addShape(pres.shapes.RECTANGLE, {
    x: ex + 0.85, y: ey + 1.18, w: 0.3, h: 0.55,
    fill: { color: "9A3D07" }, line: { color: "9A3D07", width: 0 },
  });

  // Titre principal
  s.addText("Carte Touristique\nInteractive de Paris", {
    x: 0.5, y: 0.7, w: 7.8, h: 2.2,
    fontSize: 42, bold: true, color: C.WHITE,
    fontFace: "Calibri", align: "left", valign: "middle",
    lineSpacingMultiple: 1.1,
  });

  // Sous-titre
  s.addText("Graphe, Open Data & Planification de journée", {
    x: 0.5, y: 2.9, w: 7.8, h: 0.6,
    fontSize: 20, bold: false, color: C.AMBER2,
    fontFace: "Calibri", align: "left", italic: true,
  });

  // Ligne auteur
  s.addShape(pres.shapes.RECTANGLE, {
    x: 0.5, y: 4.7, w: 9, h: 0.65,
    fill: { color: "2C1A0E" }, line: { color: C.AMBER, width: 1 },
    shadow: mkShadow(),
  });
  s.addText("Sarah  ·  L3 MIAGE  ·  Graphe et Open Data  ·  2025-2026", {
    x: 0.5, y: 4.7, w: 9, h: 0.65,
    fontSize: 14, color: "D6B878", fontFace: "Calibri",
    align: "center", valign: "middle",
  });
  s.addNotes(`Bonjour à tous. Je m'appelle Sarah et je vais vous présenter mon projet de fin de semestre en Graphe et Open Data : une Carte Touristique Interactive de Paris. L'idée centrale est d'appliquer la théorie des graphes et les données Open Data pour aider un touriste à planifier efficacement sa journée à Paris.`);
}

// ════════════════════════════════════════════════════════════════════════════
// SLIDE 2 — SOMMAIRE
// ════════════════════════════════════════════════════════════════════════════
{
  const s = pres.addSlide();
  contentBg(s);
  sectionTitle(s, "Sommaire");

  const items = [
    { n: 1, title: "Contexte & Objectifs",        sub: "Problème et buts de l'application" },
    { n: 2, title: "Présentation de l'application", sub: "Stack technique et données" },
    { n: 3, title: "Sources de données Open Data", sub: "OSM, Overpass API, GTFS IDFM" },
    { n: 4, title: "Le graphe de transport",      sub: "Nœuds, arêtes, contraintes" },
    { n: 5, title: "Les algorithmes",             sub: "Dijkstra, Haversine, planificateur" },
    { n: 6, title: "Démonstration & Résultats",   sub: "Live + conclusion" },
  ];

  const cols = [[0, 1, 2], [3, 4, 5]];
  const xs = [0.45, 5.15];
  const startY = 1.2;
  const cardH = 1.1;
  const gap = 0.12;

  cols.forEach((colIdx, ci) => {
    colIdx.forEach((idx, ri) => {
      const item = items[idx];
      const x = xs[ci];
      const y = startY + ri * (cardH + gap);
      const w = 4.5;

      card(s, x, y, w, cardH);
      leftAccent(s, x, y, cardH);

      // Numéro
      badge(s, item.n, x + 0.32, y + cardH / 2);

      // Texte
      s.addText(item.title, {
        x: x + 0.7, y: y + 0.1, w: w - 0.8, h: 0.5,
        fontSize: 15, bold: true, color: C.INK, fontFace: "Calibri", margin: 0,
      });
      s.addText(item.sub, {
        x: x + 0.7, y: y + 0.55, w: w - 0.8, h: 0.4,
        fontSize: 12, color: C.MUTED, fontFace: "Calibri", margin: 0,
      });
    });
  });
  s.addNotes(`Voici le plan de ma présentation. Je commencerai par le contexte et les objectifs, puis je vous présenterai l'application et ses données. J'expliquerai ensuite comment le graphe est modélisé, les algorithmes utilisés, et je terminerai par une démonstration en direct.`);
}

// ════════════════════════════════════════════════════════════════════════════
// SLIDE 3 — CONTEXTE & OBJECTIFS
// ════════════════════════════════════════════════════════════════════════════
{
  const s = pres.addSlide();
  contentBg(s);
  sectionTitle(s, "1. Contexte & Objectifs");

  // Encadré problème
  s.addShape(pres.shapes.RECTANGLE, {
    x: 0.5, y: 1.15, w: 9, h: 0.85,
    fill: { color: C.AMBER_PALE }, line: { color: C.AMBER, width: 1.5 },
  });
  leftAccent(s, 0.5, 1.15, 0.85);
  s.addText("Comment planifier efficacement une journée touristique à Paris en optimisant les déplacements ?", {
    x: 0.7, y: 1.15, w: 8.6, h: 0.85,
    fontSize: 15, italic: true, color: C.INK, fontFace: "Calibri",
    valign: "middle", align: "left",
  });

  // Objectifs
  s.addText("Objectifs du projet", {
    x: 0.5, y: 2.2, w: 9, h: 0.4,
    fontSize: 16, bold: true, color: C.AMBER, fontFace: "Calibri", margin: 0,
  });

  const objectives = [
    "Visualiser les lieux d'intérêt sur une carte interactive (musées, sites, parcs, restaurants)",
    "Calculer le trajet métro le plus rapide entre deux points (algorithme de Dijkstra)",
    "Générer automatiquement un programme de journée personnalisé",
    "Intégrer des contraintes pratiques : toilettes publiques, horaires d'ouverture",
  ];

  const objColors = [C.AMBER, "0891B2", "166534", "7C3AED"];
  objectives.forEach((obj, i) => {
    const y = 2.75 + i * 0.65;
    badge(s, i + 1, 0.76, y + 0.2);
    s.addText(obj, {
      x: 1.15, y: y + 0.0, w: 8.2, h: 0.5,
      fontSize: 14, color: C.INK, fontFace: "Calibri", margin: 0, valign: "middle",
    });
  });
  s.addNotes(`La question centrale était : comment planifier efficacement une journée touristique à Paris en optimisant les déplacements ? Paris compte des centaines de lieux d'intérêt, mais un touriste perd souvent un temps considérable dans les transports. L'objectif était de créer une application permettant de visualiser tous ces lieux sur une carte interactive, de calculer automatiquement le trajet métro le plus rapide entre deux points, de générer un programme de journée personnalisé, et d'intégrer des contraintes pratiques comme les toilettes publiques ou les horaires d'ouverture.`);
}

// ════════════════════════════════════════════════════════════════════════════
// SLIDE 4 — PRÉSENTATION DE L'APPLICATION
// ════════════════════════════════════════════════════════════════════════════
{
  const s = pres.addSlide();
  contentBg(s);
  sectionTitle(s, "2. Présentation de l'application");

  // Colonne gauche — Fonctionnalités utilisateur (6 options)
  card(s, 0.45, 1.1, 4.5, 4.2);
  leftAccent(s, 0.45, 1.1, 4.2);
  s.addText("Ce qu'on peut faire", {
    x: 0.65, y: 1.1, w: 4.1, h: 0.48,
    fontSize: 14, bold: true, color: C.AMBER, fontFace: "Calibri", margin: 0, valign: "middle",
  });
  const features = [
    { t: "Adresse & géolocalisation",  d: "Saisir une adresse ou activer le GPS — la carte se recentre automatiquement" },
    { t: "Carte interactive & clusters", d: "Musées, sites touristiques, parcs, restaurants et toilettes regroupés par zone" },
    { t: "Filtres par catégorie",       d: "Afficher une ou plusieurs catégories · Filtre « ouvert maintenant »" },
    { t: "Trier par proximité",         d: "Les lieux les plus proches de votre position apparaissent en premier" },
    { t: "Itinéraire métro coloré",     d: "Trajet le plus court avec les couleurs officielles de chaque ligne RATP" },
    { t: "Planificateur de journée",    d: "Choix des activités, heure de départ, planning horaire complet sur la carte" },
  ];
  features.forEach((it, i) => {
    const y = 1.65 + i * 0.59;
    // Puce colorée
    s.addShape(pres.shapes.OVAL, {
      x: 0.63, y: y + 0.06, w: 0.18, h: 0.18,
      fill: { color: C.AMBER }, line: { color: C.AMBER, width: 0 },
    });
    s.addText(it.t, {
      x: 0.9, y, w: 3.9, h: 0.28,
      fontSize: 12, bold: true, color: C.INK, fontFace: "Calibri", margin: 0,
    });
    s.addText(it.d, {
      x: 0.9, y: y + 0.27, w: 3.9, h: 0.28,
      fontSize: 10, color: C.MUTED, fontFace: "Calibri", margin: 0,
    });
  });

  // Colonne droite — Stats callouts
  const stats = [
    { n: "86",    label: "musées" },
    { n: "321",   label: "sites touristiques" },
    { n: "1 050", label: "parcs et jardins" },
    { n: "8 825", label: "restaurants" },
    { n: "920",   label: "toilettes publiques" },
    { n: "324",   label: "stations de métro" },
  ];
  const cols2 = 2, rows2 = 3;
  const cw = 2.1, ch = 1.15, cgx = 0.1, cgy = 0.12;
  const startX2 = 5.2, startY2 = 1.1;

  stats.forEach((st, i) => {
    const col = i % cols2, row = Math.floor(i / cols2);
    const x = startX2 + col * (cw + cgx);
    const y = startY2 + row * (ch + cgy);
    card(s, x, y, cw, ch, C.CARD);
    s.addText(st.n, {
      x, y: y + 0.1, w: cw, h: 0.6,
      fontSize: 30, bold: true, color: C.AMBER, fontFace: "Calibri",
      align: "center", valign: "middle", margin: 0,
    });
    s.addText(st.label, {
      x, y: y + 0.68, w: cw, h: 0.35,
      fontSize: 11, color: C.MUTED, fontFace: "Calibri",
      align: "center", margin: 0,
    });
  });
  s.addNotes(`L'application s'ouvre directement dans le navigateur. On peut saisir n'importe quelle adresse parisienne ou activer la géolocalisation GPS pour se positionner sur la carte. Cinq catégories de lieux sont affichées : musées, sites touristiques, parcs, restaurants et toilettes, regroupés en clusters pour ne pas surcharger la carte. On peut filtrer par catégorie, afficher uniquement les lieux ouverts en ce moment, et trier par proximité de sa position. En cliquant sur un lieu, l'application calcule l'itinéraire métro le plus court depuis notre position, avec chaque ligne affichée dans sa couleur officielle RATP et le détail de chaque correspondance. Enfin, le planificateur de journée permet de sélectionner des activités dans l'ordre de son choix, de fixer une heure de départ, et de générer un planning horaire complet avec les trajets tracés sur la carte.`);
}

// ════════════════════════════════════════════════════════════════════════════
// SLIDE 5 — SOURCES DE DONNÉES OPEN DATA
// ════════════════════════════════════════════════════════════════════════════
{
  const s = pres.addSlide();
  contentBg(s);
  sectionTitle(s, "3. Sources de données Open Data");

  const sources = [
    {
      title: "OpenStreetMap (OSM)",
      color: "228B22",
      body: "Base de données géographique mondiale libre et collaborative (plus de 10 milliards d'éléments). Chaque lieu est décrit par des étiquettes : amenity=museum, tourism=attraction, leisure=park…",
    },
    {
      title: "API Overpass",
      color: C.AMBER,
      body: "Moteur de requête dédié à OpenStreetMap. Permet d'extraire précisément tous les points d'intérêt d'une zone géographique en appliquant des filtres par type, nom ou attributs.",
    },
    {
      title: "GTFS IDFM — Île-de-France Mobilités",
      color: "0891B2",
      body: "Format standard international de données de transport public (General Transit Feed Specification). Fournit : stations, lignes, couleurs officielles et temps de trajet réels entre chaque station.",
    },
  ];

  const cardY = [1.12, 2.5, 3.88];
  const cardH2 = 1.18;

  sources.forEach((src, i) => {
    const y = cardY[i];
    card(s, 0.45, y, 9, cardH2);
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0.45, y, w: 0.07, h: cardH2,
      fill: { color: src.color }, line: { color: src.color, width: 0 },
    });
    s.addText(src.title, {
      x: 0.7, y: y + 0.07, w: 8.6, h: 0.38,
      fontSize: 14, bold: true, color: C.INK, fontFace: "Calibri", margin: 0,
    });
    s.addText(src.body, {
      x: 0.7, y: y + 0.45, w: 8.6, h: 0.62,
      fontSize: 11.5, color: C.INK, fontFace: "Calibri", margin: 0,
    });
  });
  s.addNotes(`Les données proviennent de trois sources principales. D'abord OpenStreetMap, une base de données géographique mondiale libre et collaborative avec plus de 10 milliards d'éléments. Chaque lieu est décrit par des tags clé-valeur : amenity=museum pour un musée, leisure=park pour un parc. Pour interroger OSM, j'utilise l'API Overpass qui permet d'extraire des données avec des filtres précis sur une zone donnée — vous pouvez voir ici un exemple de requête pour récupérer toutes les toilettes de Paris. Enfin, pour le réseau métro, j'utilise le format GTFS d'Île-de-France Mobilités, le standard international pour les données de transport, qui fournit les stations, les lignes et les temps de trajet officiels.`);
}

// ════════════════════════════════════════════════════════════════════════════
// SLIDE 6 — LE GRAPHE DE TRANSPORT
// ════════════════════════════════════════════════════════════════════════════
{
  const s = pres.addSlide();
  contentBg(s);
  sectionTitle(s, "4. Le graphe de transport");

  // Colonne gauche — Structure
  card(s, 0.45, 1.1, 4.35, 4.15);
  leftAccent(s, 0.45, 1.1, 4.15);
  s.addText("Structure du graphe", {
    x: 0.65, y: 1.1, w: 4.0, h: 0.48,
    fontSize: 14, bold: true, color: C.AMBER, fontFace: "Calibri", margin: 0, valign: "middle",
  });

  const graphItems = [
    { label: "Nœuds", val: "324 stations de métro" },
    { label: "Arêtes", val: "936 connexions directes" },
    { label: "Poids", val: "Temps de trajet (minutes)" },
    { label: "Correspondances", val: "Arêtes de transfert entre lignes" },
    { label: "Algorithme", val: "Dijkstra — O(V²), V = 324" },
  ];
  graphItems.forEach((it, i) => {
    const y = 1.75 + i * 0.67;
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0.62, y: y + 0.04, w: 1.5, h: 0.38,
      fill: { color: C.AMBER_PALE }, line: { color: C.AMBER, width: 0.5 },
    });
    s.addText(it.label, {
      x: 0.62, y: y + 0.04, w: 1.5, h: 0.38,
      fontSize: 11, bold: true, color: C.AMBER, fontFace: "Calibri",
      align: "center", valign: "middle", margin: 0,
    });
    s.addText(it.val, {
      x: 2.25, y: y + 0.04, w: 2.4, h: 0.38,
      fontSize: 12, color: C.INK, fontFace: "Calibri", margin: 0, valign: "middle",
    });
  });

  // Colonne droite — Nœuds de contrainte
  card(s, 5.0, 1.1, 4.5, 4.15);
  leftAccent(s, 5.0, 1.1, 4.15);
  s.addText("Nœuds de contrainte", {
    x: 5.2, y: 1.1, w: 4.1, h: 0.48,
    fontSize: 14, bold: true, color: "0891B2", fontFace: "Calibri", margin: 0, valign: "middle",
  });
  s.addText("Les toilettes publiques de Paris sont modelisees comme des noeuds types 'contrainte' dans le graphe.", {
    x: 5.15, y: 1.65, w: 4.2, h: 0.7,
    fontSize: 12, color: C.INK, fontFace: "Calibri", margin: 0,
  });

  const contraintes = [
    "920 nœuds de type « toilet »",
    "Attributs : gratuit / payant / PMR",
    "Requête : nœud le plus proche d'un point donné",
    "Algorithme : findNearestToilet(lat, lon) — O(n)",
    "Intégré dans le planificateur de journée",
  ];
  contraintes.forEach((c, i) => {
    s.addText([
      { text: "▶ ", options: { color: "0891B2", bold: true } },
      { text: c, options: { color: C.INK } },
    ], {
      x: 5.15, y: 2.47 + i * 0.53, w: 4.2, h: 0.42,
      fontSize: 12, fontFace: "Calibri", margin: 0, valign: "middle",
    });
  });
  s.addNotes(`Le réseau métro parisien est modélisé comme un graphe orienté pondéré. Les noeuds sont les 324 stations de métro, les arêtes sont les 936 connexions directes entre stations adjacentes avec pour poids le temps de trajet en minutes. Des arêtes spéciales représentent les correspondances entre lignes. Ce qui est particulièrement pertinent pour ce cours, c'est l'utilisation de noeuds de contrainte : les 920 toilettes publiques sont modélisées comme des noeuds d'un type particulier dans le graphe. Lorsque l'application génère un planning, elle recherche pour chaque activité longue le noeud de type toilet le plus proche, en complexité O(n) sur l'ensemble des noeuds de ce type.`);
}

// ════════════════════════════════════════════════════════════════════════════
// SLIDE 7 — ALGORITHME DE DIJKSTRA
// ════════════════════════════════════════════════════════════════════════════
{
  const s = pres.addSlide();
  contentBg(s);
  sectionTitle(s, "5a. Algorithme de Dijkstra");

  // Colonne gauche — Principe
  card(s, 0.45, 1.1, 4.5, 4.15);
  leftAccent(s, 0.45, 1.1, 4.15);
  s.addText("Principe de l'algorithme", {
    x: 0.65, y: 1.1, w: 4.1, h: 0.48,
    fontSize: 14, bold: true, color: C.AMBER, fontFace: "Calibri", margin: 0, valign: "middle",
  });
  const steps = [
    "Initialiser : dist(source) = 0,  dist(autres) = ∞",
    "Choisir le nœud non visité avec la distance minimale",
    "Mettre à jour les distances des voisins (relaxation)",
    "Répéter jusqu'à atteindre la destination",
  ];
  steps.forEach((st, i) => {
    const y = 1.75 + i * 0.82;
    badge(s, i + 1, 0.76, y + 0.22);
    s.addText(st, {
      x: 1.15, y, w: 3.65, h: 0.65,
      fontSize: 12.5, color: C.INK, fontFace: "Calibri", margin: 0, valign: "middle",
    });
  });

  // Colonne droite — Résultats dans l'application
  card(s, 5.15, 1.1, 4.35, 4.15);
  leftAccent(s, 5.15, 1.1, 4.15);
  s.addText("Dans l'application", {
    x: 5.35, y: 1.1, w: 3.9, h: 0.48,
    fontSize: 14, bold: true, color: C.AMBER, fontFace: "Calibri", margin: 0, valign: "middle",
  });

  const results = [
    { label: "Graphe", val: "324 nœuds  ·  936 arêtes" },
    { label: "Complexité", val: "O(V²) — résultat < 10 ms" },
    { label: "Poids", val: "Temps de trajet en minutes" },
    { label: "Résultat", val: "Chemin + liste de segments de lignes" },
    { label: "Affichage", val: "Chaque ligne colorée avec couleur officielle" },
    { label: "Temps total", val: "Marche initiale + métro + marche finale" },
  ];
  results.forEach((r, i) => {
    const y = 1.75 + i * 0.57;
    s.addShape(pres.shapes.RECTANGLE, {
      x: 5.28, y: y + 0.03, w: 1.4, h: 0.36,
      fill: { color: C.AMBER_PALE }, line: { color: C.AMBER, width: 0.5 },
    });
    s.addText(r.label, {
      x: 5.28, y: y + 0.03, w: 1.4, h: 0.36,
      fontSize: 10, bold: true, color: C.AMBER, fontFace: "Calibri",
      align: "center", valign: "middle", margin: 0,
    });
    s.addText(r.val, {
      x: 6.75, y: y + 0.03, w: 2.6, h: 0.36,
      fontSize: 11, color: C.INK, fontFace: "Calibri", margin: 0, valign: "middle",
    });
  });
  s.addNotes(`L'algorithme central de l'application est Dijkstra, pour trouver le plus court chemin dans le graphe métro. Le principe est classique : on initialise la distance de la source à zéro et celle de toutes les autres stations à l'infini. À chaque étape, on choisit le noeud non visité ayant la distance minimale, on relaxe ses voisins en mettant à jour leurs distances si on a trouvé un meilleur chemin, et on répète jusqu'à atteindre la destination. Sur notre graphe de 324 noeuds et 936 arêtes, la complexité est O(V²) et le calcul s'exécute en moins de 10 millisecondes dans le navigateur. Le résultat est le chemin optimal décomposé en segments de lignes, chacun affiché avec la couleur officielle de la ligne correspondante.`);
}

// ════════════════════════════════════════════════════════════════════════════
// SLIDE 8 — FORMULE DE HAVERSINE
// ════════════════════════════════════════════════════════════════════════════
{
  const s = pres.addSlide();
  contentBg(s);
  sectionTitle(s, "5b. Formule de Haversine — Distance GPS");

  // Question
  s.addShape(pres.shapes.RECTANGLE, {
    x: 0.45, y: 1.12, w: 9, h: 0.65,
    fill: { color: C.AMBER_PALE }, line: { color: C.AMBER, width: 1 },
  });
  leftAccent(s, 0.45, 1.12, 0.65);
  s.addText("Comment calculer la distance réelle entre deux points GPS sur la sphère terrestre ?", {
    x: 0.65, y: 1.12, w: 8.6, h: 0.65,
    fontSize: 14, italic: true, color: C.INK, fontFace: "Calibri",
    valign: "middle",
  });

  // Formule — encadré ambré
  s.addShape(pres.shapes.RECTANGLE, {
    x: 0.45, y: 1.9, w: 5.2, h: 2.0,
    fill: { color: C.AMBER_PALE }, line: { color: C.AMBER, width: 1 },
  });
  leftAccent(s, 0.45, 1.9, 2.0);
  s.addText(
    "a = sin²(Δlat/2) + cos(lat₁)·cos(lat₂)·sin²(Δlon/2)\n\nd = 2 · R · arctan2( √a,  √(1−a) )\n\nR = 6 371 000 m  (rayon de la Terre)\n\nTemps de marche = d ÷ 4 500 m/h × 60",
    {
      x: 0.6, y: 1.95, w: 4.9, h: 1.9,
      fontSize: 13, color: C.INK, fontFace: "Calibri",
      valign: "middle", align: "left",
    }
  );

  // 4 usages — colonne droite, espacés pour tenir dans la slide
  s.addText("Utilisations dans l'application", {
    x: 5.85, y: 1.85, w: 3.7, h: 0.42,
    fontSize: 14, bold: true, color: C.AMBER, fontFace: "Calibri", margin: 0,
  });
  const uses = [
    "Station de metro la plus proche d'un lieu",
    "Temps de marche estime (~4,5 km/h)",
    "Tri des lieux par proximite (geoloc.)",
    "Toilette la plus proche (noeud contrainte)",
  ];
  uses.forEach((u, i) => {
    const y = 2.38 + i * 0.57;
    s.addShape(pres.shapes.OVAL, {
      x: 5.85, y: y + 0.07, w: 0.24, h: 0.24,
      fill: { color: C.AMBER }, line: { color: C.AMBER, width: 0 },
    });
    s.addText(u, {
      x: 6.2, y, w: 3.3, h: 0.5,
      fontSize: 12.5, color: C.INK, fontFace: "Calibri", margin: 0, valign: "middle",
    });
  });

  // Note complexité — tout en bas, pleine largeur
  s.addShape(pres.shapes.RECTANGLE, {
    x: 0.45, y: 4.85, w: 9.1, h: 0.5,
    fill: { color: "F0E8DC" }, line: { color: "D6B896", width: 0.5 },
  });
  s.addText("Complexite : O(n) — calcul direct, aucune structure de graphe supplementaire requise", {
    x: 0.6, y: 4.85, w: 8.8, h: 0.5,
    fontSize: 12, color: C.MUTED, fontFace: "Calibri", italic: true, valign: "middle",
  });
  s.addNotes(`Pour calculer des distances réelles à partir de coordonnées GPS, j'utilise la formule de Haversine. Elle prend en compte la courbure sphérique de la Terre, ce que ne fait pas la simple distance euclidienne. Dans l'application, elle sert à quatre choses : trouver la station de métro la plus proche d'un lieu donné, estimer le temps de marche à pied à 4,5 km/h, trier les lieux à visiter par proximité après géolocalisation de l'utilisateur, et identifier le noeud de contrainte toilet le plus proche. C'est un calcul direct en O(n), sans structure de graphe supplémentaire.`);
}

// ════════════════════════════════════════════════════════════════════════════
// SLIDE 9 — PLANIFICATEUR DE JOURNÉE
// ════════════════════════════════════════════════════════════════════════════
{
  const s = pres.addSlide();
  contentBg(s);
  sectionTitle(s, "5c. Planificateur de journée");

  const planSteps = [
    { t: "Sélection des activités", d: "L'utilisateur choisit ses activités (musée, site, parc, restaurant) et leur ordre via les cartes glissantes." },
    { t: "Calcul Dijkstra en chaîne", d: "Pour chaque activité, Dijkstra calcule le plus court chemin depuis l'étape précédente (ou le point de départ)." },
    { t: "Restaurant automatique", d: "Si restaurant sélectionné, l'algorithme choisit le plus proche du lieu adjacent (distance Haversine)." },
    { t: "Contrainte toilette", d: "Après chaque activité ≥ 60 min (musée, site, parc), la toilette la plus proche dans un rayon de 600 m est suggérée." },
  ];

  planSteps.forEach((st, i) => {
    const y = 1.12 + i * 0.95;
    card(s, 0.45, y, 8.8, 0.82);
    badge(s, i + 1, 0.84, y + 0.41);
    s.addText(st.t, {
      x: 1.25, y: y + 0.06, w: 7.8, h: 0.33,
      fontSize: 13, bold: true, color: C.AMBER, fontFace: "Calibri", margin: 0,
    });
    s.addText(st.d, {
      x: 1.25, y: y + 0.38, w: 7.8, h: 0.35,
      fontSize: 12, color: C.INK, fontFace: "Calibri", margin: 0,
    });
  });

  // Résultat encadré
  s.addShape(pres.shapes.RECTANGLE, {
    x: 0.45, y: 5.05, w: 8.8, h: 0.42,
    fill: { color: C.AMBER }, line: { color: C.AMBER, width: 0 },
  });
  s.addText("Résultat : planning horaire complet  ·  Itinéraire coloré sur la carte  ·  Toilettes géolocalisées", {
    x: 0.5, y: 5.05, w: 8.8, h: 0.42,
    fontSize: 12.5, bold: true, color: C.WHITE, fontFace: "Calibri",
    align: "center", valign: "middle",
  });
  s.addNotes(`Le planificateur de journée repose sur un chaînage de plusieurs appels à Dijkstra. L'utilisateur sélectionne ses activités et leur ordre grâce à des cartes réordonnables : musée, site touristique, parc, restaurant. Pour chaque activité, Dijkstra calcule le plus court chemin depuis l'étape précédente ou depuis le point de départ initial. Si un restaurant est inclus, il est sélectionné automatiquement comme le plus proche du lieu adjacent grâce à Haversine. Et après chaque activité longue d'au moins 60 minutes, l'application identifie et affiche la toilette publique la plus proche dans un rayon de 600 mètres. Le résultat final est un planning horaire complet avec les heures d'arrivée et de départ, et l'itinéraire est directement tracé sur la carte avec des marqueurs colorés.`);
}

// ════════════════════════════════════════════════════════════════════════════
// SLIDE 10 — PIPELINE DE DONNÉES
// ════════════════════════════════════════════════════════════════════════════
{
  const s = pres.addSlide();
  contentBg(s);
  sectionTitle(s, "Pipeline de traitement des données");

  const stages = [
    {
      title: "1. Collecte",
      color: "166534",
      lines: [
        "OSM + Overpass API",
        "→ fetch_osm_museums.py",
        "→ fetch_osm_parks.py",
        "→ fetch_osm_toilets.py",
        "",
        "GTFS IDFM",
        "→ build_transport_graph.py",
        "",
        "data/raw/  (JSON bruts)",
      ],
    },
    {
      title: "2. Nettoyage",
      color: C.AMBER,
      lines: [
        "prepare_osm_museums.py",
        "prepare_osm_parks.py",
        "prepare_osm_toilets.py",
        "",
        "Opérations :",
        "• Filtrage intra-muros Paris",
        "• Déduplication",
        "• Estimation durées visite",
        "",
        "data/processed/  (CSV)",
      ],
    },
    {
      title: "3. Génération",
      color: "0891B2",
      lines: [
        "generate_interactive_paris_map.py",
        "",
        "Lecture des CSV",
        "→ sérialisation JSON",
        "→ template HTML+JS+CSS",
        "",
        "exports/paris_tourism_map.html",
        "~3 Mo · autonome",
      ],
    },
  ];

  const stageW = 2.75, stageH = 4.1, stageY = 1.1;
  const xs = [0.45, 3.6, 6.75];

  stages.forEach((st, i) => {
    const x = xs[i];
    card(s, x, stageY, stageW, stageH, C.CARD);
    // En-tête coloré
    s.addShape(pres.shapes.RECTANGLE, {
      x, y: stageY, w: stageW, h: 0.52,
      fill: { color: st.color }, line: { color: st.color, width: 0 },
    });
    s.addText(st.title, {
      x, y: stageY, w: stageW, h: 0.52,
      fontSize: 13, bold: true, color: C.WHITE, fontFace: "Calibri",
      align: "center", valign: "middle",
    });
    // Contenu
    const content = st.lines.join("\n");
    s.addText(content, {
      x: x + 0.12, y: stageY + 0.6, w: stageW - 0.24, h: stageH - 0.72,
      fontSize: 10.5, color: C.INK, fontFace: "Calibri",
      valign: "top",
    });

    // Flèche entre stages (texte simple)
    if (i < stages.length - 1) {
      const arrowX = x + stageW + 0.04;
      const arrowY = stageY + stageH / 2 - 0.22;
      s.addText("→", {
        x: arrowX, y: arrowY, w: 0.55, h: 0.44,
        fontSize: 22, bold: true, color: C.AMBER, fontFace: "Calibri",
        align: "center", valign: "middle", margin: 0,
      });
    }
  });
  s.addNotes(`Pour comprendre comment les données arrivent dans l'application, voici le pipeline complet. La première étape est la collecte : des scripts Python interrogent l'API Overpass et téléchargent les données GTFS pour stocker les résultats bruts en JSON local. La deuxième étape est le nettoyage : d'autres scripts normalisent, filtrent les données hors de Paris, dédupliquent et estiment les durées de visite pour produire des fichiers CSV propres. La troisième étape est la génération : un unique script Python lit tous les CSV et génère le fichier HTML autonome final, où données, algorithmes et interface sont tous embarqués.`);
}

// ════════════════════════════════════════════════════════════════════════════
// SLIDE 11 — DÉMONSTRATION
// ════════════════════════════════════════════════════════════════════════════
{
  const s = pres.addSlide();
  contentBg(s);
  sectionTitle(s, "Démonstration live");

  const checks = [
    "Carte interactive avec réseau métro coloré et clusters de lieux",
    "Saisie d'une adresse → géolocalisation + calcul d'itinéraire métro",
    "Clic sur un musée → trajet détaillé par ligne",
    "Planificateur : musée + site touristique + restaurant → planning horaire complet",
    "Suggestion automatique de toilette après visite (≥ 60 min)",
    "Couche toilettes : affichage de 920 points sur la carte",
  ];

  checks.forEach((c, i) => {
    const y = 1.2 + i * 0.68;
    card(s, 0.45, y, 9, 0.56);
    // Coche verte
    s.addShape(pres.shapes.OVAL, {
      x: 0.62, y: y + 0.1, w: 0.34, h: 0.34,
      fill: { color: "166534" }, line: { color: "166534", width: 0 },
    });
    s.addText("✓", {
      x: 0.62, y: y + 0.1, w: 0.34, h: 0.34,
      fontSize: 13, bold: true, color: C.WHITE, fontFace: "Calibri",
      align: "center", valign: "middle", margin: 0,
    });
    s.addText(c, {
      x: 1.1, y: y + 0.04, w: 8.1, h: 0.48,
      fontSize: 13.5, color: C.INK, fontFace: "Calibri", margin: 0, valign: "middle",
    });
  });
  s.addNotes(`Passons maintenant à la démonstration. Je vais vous montrer la carte avec le réseau métro coloré, calculer un itinéraire depuis une adresse parisienne, utiliser le planificateur pour générer une journée avec un musée et un restaurant, observer la suggestion automatique de toilette dans le planning, et enfin activer la couche des 920 toilettes publiques sur la carte.`);
}

// ════════════════════════════════════════════════════════════════════════════
// SLIDE 12 — CONCLUSION & PERSPECTIVES
// ════════════════════════════════════════════════════════════════════════════
{
  const s = pres.addSlide();
  s.background = { color: C.DARK };

  // Bande ambrée à gauche (symétrie avec slide 1)
  s.addShape(pres.shapes.RECTANGLE, {
    x: 0, y: 0, w: 0.18, h: H,
    fill: { color: C.AMBER }, line: { color: C.AMBER, width: 0 },
  });

  s.addText("Conclusion & Perspectives", {
    x: 0.4, y: 0.2, w: 9.2, h: 0.65,
    fontSize: 30, bold: true, color: C.AMBER2,
    fontFace: "Calibri", margin: 0,
  });

  // ── Colonne gauche — Ce qu'on a fait + Pourquoi c'est utile ────────────
  s.addShape(pres.shapes.RECTANGLE, {
    x: 0.4, y: 1.0, w: 4.2, h: 3.55,
    fill: { color: "2C1A0E" }, line: { color: C.AMBER, width: 1 },
  });

  // Sous-section 1 : Ce qu'on a réalisé
  s.addText("Ce qu'on a réalisé", {
    x: 0.55, y: 1.05, w: 3.9, h: 0.38,
    fontSize: 13, bold: true, color: C.AMBER2, fontFace: "Calibri", margin: 0,
  });
  const done = [
    "Application 100% Open Data · HTML autonome",
    "Dijkstra sur réseau GTFS — 324 stations",
    "~10 700 lieux + 920 nœuds de contrainte (toilettes)",
    "Planificateur multi-activités — chaînage Dijkstra",
  ];
  done.forEach((d, i) => {
    s.addText([
      { text: "✅ ", options: { color: "4ADE80" } },
      { text: d, options: { color: C.WHITE } },
    ], {
      x: 0.55, y: 1.50 + i * 0.45, w: 3.9, h: 0.38,
      fontSize: 11, fontFace: "Calibri", margin: 0, valign: "middle",
    });
  });

  // Séparateur interne
  s.addShape(pres.shapes.RECTANGLE, {
    x: 0.55, y: 3.35, w: 3.9, h: 0.02,
    fill: { color: C.AMBER }, line: { color: C.AMBER, width: 0 },
  });

  // Sous-section 2 : Pourquoi c'est utile
  s.addText("Pourquoi c'est utile", {
    x: 0.55, y: 3.42, w: 3.9, h: 0.36,
    fontSize: 13, bold: true, color: C.AMBER2, fontFace: "Calibri", margin: 0,
  });
  const utile = [
    "Un touriste planifie sa journée en quelques clics",
    "Aucune installation — fonctionne dans le navigateur",
  ];
  utile.forEach((u, i) => {
    s.addText([
      { text: "💡 ", options: { color: "FCD34D" } },
      { text: u, options: { color: C.WHITE } },
    ], {
      x: 0.55, y: 3.83 + i * 0.42, w: 3.9, h: 0.36,
      fontSize: 11, fontFace: "Calibri", margin: 0, valign: "middle",
    });
  });

  // ── Colonne droite — deux boîtes empilées ──────────────────────────────

  // Boîte haute : Ce que j'aurais voulu ajouter
  s.addShape(pres.shapes.RECTANGLE, {
    x: 5.0, y: 1.0, w: 4.55, h: 1.72,
    fill: { color: "2C1A0E" }, line: { color: "A78BFA", width: 1 },
  });
  s.addText("Ce que j'aurais voulu ajouter", {
    x: 5.10, y: 1.05, w: 4.25, h: 0.38,
    fontSize: 13, bold: true, color: "C4B5FD", fontFace: "Calibri", margin: 0,
  });
  const ajouts = [
    { icon: "🚲", txt: "Vélib' — 1 450 stations de vélos en libre-service" },
    { icon: "🚊", txt: "RER — lignes A, B, C, D, E via GTFS IDFM" },
    { icon: "🚌", txt: "Bus — réseau RATP complet (351 lignes)" },
  ];
  ajouts.forEach((a, i) => {
    s.addText([
      { text: a.icon + " ", options: {} },
      { text: a.txt, options: { color: C.WHITE } },
    ], {
      x: 5.10, y: 1.48 + i * 0.40, w: 4.25, h: 0.35,
      fontSize: 11, fontFace: "Calibri", margin: 0, valign: "middle",
    });
  });

  // Boîte basse : Extension nationale
  s.addShape(pres.shapes.RECTANGLE, {
    x: 5.0, y: 2.83, w: 4.55, h: 1.72,
    fill: { color: "2C1A0E" }, line: { color: "0891B2", width: 1 },
  });
  s.addText("Extension nationale", {
    x: 5.10, y: 2.88, w: 4.25, h: 0.38,
    fontSize: 13, bold: true, color: "67E8F9", fontFace: "Calibri", margin: 0,
  });
  const national = [
    { icon: "🗺️", txt: "Même approche : Lyon, Marseille, Bordeaux…" },
    { icon: "📡", txt: "GTFS disponible pour toutes les grandes villes FR" },
    { icon: "🌐", txt: "OSM couvre 100 % du territoire national" },
  ];
  national.forEach((n, i) => {
    s.addText([
      { text: n.icon + " ", options: {} },
      { text: n.txt, options: { color: C.WHITE } },
    ], {
      x: 5.10, y: 3.31 + i * 0.40, w: 4.25, h: 0.35,
      fontSize: 11, fontFace: "Calibri", margin: 0, valign: "middle",
    });
  });

  // Merci
  s.addText("Merci pour votre attention  🗼", {
    x: 0.5, y: 4.88, w: 9, h: 0.55,
    fontSize: 18, bold: true, color: C.AMBER2, fontFace: "Calibri",
    align: "center", valign: "middle", italic: true,
  });

  s.addNotes(`Pour conclure, nous avons construit une application 100% Open Data intégrant Dijkstra sur le réseau GTFS, un planificateur multi-activités et plus de 10 700 lieux. Elle est utile parce qu'un touriste peut planifier toute sa journée directement dans le navigateur, sans aucune installation. Ce que j'aurais aimé ajouter : les stations Vélib', le RER et le réseau de bus RATP, qui sont tous disponibles dans le GTFS IDFM. Et à plus grande échelle, cette même approche — OSM et GTFS — est directement applicable à Lyon, Marseille, Bordeaux et toutes les grandes villes françaises. Merci pour votre attention.`);
}

// ════════════════════════════════════════════════════════════════════════════
// SAUVEGARDE
// ════════════════════════════════════════════════════════════════════════════
const OUTPUT = "C:\\Users\\SARAH\\Desktop\\MIASHS\\S6\\GRAPHE ET OPEN DATA\\exports\\presentation_paris_tourism_graph.pptx";

pres.writeFile({ fileName: OUTPUT })
  .then(() => console.log("PowerPoint genere : " + OUTPUT))
  .catch(err => { console.error("Erreur :", err); process.exit(1); });
