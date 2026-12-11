"""Génère rapport.html (graphiques SVG intégrés) à partir des résultats réels du pipeline."""
import sys

OUT = sys.argv[1]

# ---------- Résultats (exécution du 11/12/2026, GitHub Codespace, evidence/logs/) ----------
cities = [  # ville, chaleur P1, chaleur P2, nuits P1, nuits P2
    ("Montpellier", 19.46, 42.62, 21.08, 34.08),
    ("Lyon", 18.00, 29.08, 6.08, 10.62),
    ("Toulouse", 25.38, 36.23, 11.38, 16.23),
    ("Nice", 7.85, 16.77, 42.54, 58.85),
    ("Strasbourg", 8.08, 16.15, 2.77, 4.46),
    ("Paris", 5.85, 11.85, 1.69, 2.85),
    ("Nantes", 5.23, 10.92, 1.85, 3.38),
    ("Marseille", 11.92, 15.38, 37.31, 45.85),
    ("Lille", 2.69, 5.15, 0.46, 1.15),
    ("Bordeaux", 23.69, 25.85, 6.15, 8.08),
]
years = [(2000, 80), (2001, 118), (2002, 63), (2003, 331), (2004, 103), (2005, 140), (2006, 216),
         (2007, 36), (2008, 64), (2009, 139), (2010, 121), (2011, 99), (2012, 156), (2013, 128),
         (2014, 49), (2015, 216), (2016, 168), (2017, 220), (2018, 231), (2019, 259), (2020, 222),
         (2021, 115), (2022, 363), (2023, 263), (2024, 183), (2025, 313)]
bench = [(1, "94 970", 0.77, 0.007, 0.579), (10, "949 700", 1.85, 0.031, 0.613),
         (100, "9 497 000", 8.86, 0.170, 1.381)]
offsets = [("Paris", 6.0), ("Nice", 5.8), ("Nantes", 4.9), ("Montpellier", 4.5), ("Strasbourg", 4.3),
           ("Toulouse", 4.1), ("Lyon", 4.0), ("Marseille", 3.2), ("Bordeaux", 3.1), ("Lille", 2.9)]

BLUE, ORANGE = "#257de0", "#f47230"
TXT, TXT2, GRID = "#191919", "#666666", "#e4e4e4"
FONT = "font-family:'Helvetica Neue',Arial,sans-serif"


def fr(x, d=1):
    # arrondi « au plus proche, 0,5 vers le haut » (5,85 -> 5,9), comme dans le texte
    from decimal import Decimal, ROUND_HALF_UP
    q = Decimal(1).scaleb(-d)
    return str(Decimal(repr(round(x, 6))).quantize(q, rounding=ROUND_HALF_UP)).replace(".", ",")


# ---------- Figure 2 : jours de chaleur par ville, P1 vs P2 (barres horizontales groupées) ----------
def fig_cities():
    W, rowh, left, right, top = 640, 22, 92, 40, 24
    H = top + rowh * len(cities) + 26
    xmax = 45
    sx = lambda v: left + (W - left - right) * v / xmax
    o = [f'<svg viewBox="0 0 {W} {H}" width="100%" style="{FONT}" role="img" '
         f'aria-label="Jours de chaleur par ville, 2000-2012 contre 2013-2025">']
    for t in range(0, 46, 10):
        o.append(f'<line x1="{sx(t)}" x2="{sx(t)}" y1="{top-4}" y2="{H-22}" stroke="{GRID}" stroke-width="1"/>')
        o.append(f'<text x="{sx(t)}" y="{H-8}" font-size="10" fill="{TXT2}" text-anchor="middle">{t}</text>')
    o.append(f'<text x="{W-right}" y="{H-8}" font-size="10" fill="{TXT2}" text-anchor="end" dx="36">j/an</text>')
    # légende
    o.append(f'<rect x="{left}" y="4" width="10" height="10" rx="2" fill="{BLUE}"/>'
             f'<text x="{left+15}" y="13" font-size="10.5" fill="{TXT}">2000–2012</text>'
             f'<rect x="{left+90}" y="4" width="10" height="10" rx="2" fill="{ORANGE}"/>'
             f'<text x="{left+105}" y="13" font-size="10.5" fill="{TXT}">2013–2025</text>')
    bh = 9
    for i, (c, h1, h2, *_r) in enumerate(cities):
        y = top + i * rowh
        o.append(f'<text x="{left-8}" y="{y+bh+5}" font-size="10.5" fill="{TXT}" text-anchor="end">{c}</text>')
        for j, (v, col) in enumerate(((h1, BLUE), (h2, ORANGE))):
            yy = y + j * (bh + 2)
            o.append(f'<rect x="{left}" y="{yy}" width="{sx(v)-left}" height="{bh}" rx="2" fill="{col}"/>')
        o.append(f'<text x="{sx(h2)+5}" y="{y+bh+bh/2+3}" font-size="9.5" fill="{TXT2}">+{fr(h2-h1)}</text>')
    o.append("</svg>")
    return "".join(o)


# ---------- Figure 3 : total annuel des jours de chaleur (10 villes) ----------
def fig_years():
    W, H, left, right, top, bot = 640, 150, 36, 12, 12, 24
    ymax = 400
    sx = lambda yr: left + (W - left - right) * (yr - 2000) / 25
    sy = lambda v: top + (H - top - bot) * (1 - v / ymax)
    o = [f'<svg viewBox="0 0 {W} {H}" width="100%" style="{FONT}" role="img" '
         f'aria-label="Total annuel des jours de chaleur des 10 villes, 2000-2025">']
    for t in range(0, 401, 100):
        o.append(f'<line x1="{left}" x2="{W-right}" y1="{sy(t)}" y2="{sy(t)}" stroke="{GRID}"/>'
                 f'<text x="{left-6}" y="{sy(t)+3.5}" font-size="10" fill="{TXT2}" text-anchor="end">{t}</text>')
    for yr in range(2000, 2026, 5):
        o.append(f'<text x="{sx(yr)}" y="{H-6}" font-size="10" fill="{TXT2}" text-anchor="middle">{yr}</text>')
    m1 = sum(v for y, v in years if y <= 2012) / 13
    m2 = sum(v for y, v in years if y >= 2013) / 13
    for (a, b, m) in ((2000, 2012, m1), (2013, 2025, m2)):
        o.append(f'<line x1="{sx(a)}" x2="{sx(b)}" y1="{sy(m)}" y2="{sy(m)}" stroke="{TXT2}" stroke-width="1.5" stroke-dasharray="4 3"/>')
        o.append(f'<line x1="{sx(a)+2}" x2="{sx(a)+20}" y1="{sy(388)}" y2="{sy(388)}" stroke="{TXT2}" stroke-width="1.5" stroke-dasharray="4 3"/>'
                 f'<text x="{sx(a)+25}" y="{sy(388)+3.5}" font-size="9.5" fill="{TXT}">moyenne {a}–{b} : {fr(m,0)} j/an</text>')
    pts = " ".join(f"{sx(y)},{sy(v)}" for y, v in years)
    o.append(f'<polyline points="{pts}" fill="none" stroke="{BLUE}" stroke-width="2" stroke-linejoin="round"/>')
    for y, v in years:
        o.append(f'<circle cx="{sx(y)}" cy="{sy(v)}" r="3" fill="{BLUE}" stroke="#fff" stroke-width="1.5"/>')
    o.append(f'<text x="{sx(2003)+7}" y="{sy(331)+4}" font-size="9.5" fill="{TXT}">2003 : 331</text>')
    o.append(f'<text x="{sx(2022)-7}" y="{sy(363)+4}" font-size="9.5" fill="{TXT}" text-anchor="end">2022 : 363</text>')
    o.append("</svg>")
    return "".join(o)


# ---------- Figure 1 : schéma du pipeline ----------
def fig_pipeline():
    boxes = [
        ("Open-Meteo API", "10 villes · 2000–2025", "01_download.py"),
        ("Stockage brut", "raw/ · 10 JSON · 3,52 Mo", "02_upload_s3.sh"),
        ("Spark", "qualité · nettoyage · agrégats", "03_spark_pipeline.py"),
        ("Stockage traité", "processed/ · Parquet + CSV", "Parquet / CSV"),
    ]
    W, H, bw, bh, gap, y0 = 640, 150, 134, 62, 28, 8
    o = [f'<svg viewBox="0 0 {W} {H}" width="100%" style="{FONT}" role="img" aria-label="Schéma du pipeline">',
         '<defs><marker id="ar" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">'
         f'<path d="M0,0 L8,4 L0,8 z" fill="{TXT2}"/></marker></defs>']
    for i, (t, s, f) in enumerate(boxes):
        x = 6 + i * (bw + gap)
        o.append(f'<rect x="{x}" y="{y0}" width="{bw}" height="{bh}" rx="6" fill="#f3f7fd" stroke="{BLUE}" stroke-width="1.2"/>'
                 f'<text x="{x+bw/2}" y="{y0+20}" font-size="11.5" fill="{TXT}" text-anchor="middle">{t}</text>'
                 f'<text x="{x+bw/2}" y="{y0+36}" font-size="9.5" fill="{TXT}" text-anchor="middle">{s}</text>'
                 f'<text x="{x+bw/2}" y="{y0+51}" font-size="9" fill="{TXT2}" text-anchor="middle">{f}</text>')
        if i:
            o.append(f'<line x1="{x-gap+2}" x2="{x-3}" y1="{y0+bh/2}" y2="{y0+bh/2}" stroke="{TXT2}" stroke-width="1.5" marker-end="url(#ar)"/>')
    # DuckDB : vérification indépendante depuis le brut + comparaison au résultat Spark
    dx, dy = 6 + 1 * (bw + gap) + (bw + gap) / 2, y0 + bh + 26
    o.append(f'<rect x="{dx}" y="{dy}" width="{bw+gap+bw/2}" height="44" rx="6" fill="#fff4ee" stroke="{ORANGE}" stroke-width="1.2"/>'
             f'<text x="{dx+(bw+gap+bw/2)/2}" y="{dy+18}" font-size="11" fill="{TXT}" text-anchor="middle">DuckDB — vérification indépendante</text>'
             f'<text x="{dx+(bw+gap+bw/2)/2}" y="{dy+33}" font-size="9" fill="{TXT2}" text-anchor="middle">04_duckdb_verify.py · 05_benchmark.py</text>')
    rawx = 6 + 1 * (bw + gap) + bw / 2
    outx = 6 + 3 * (bw + gap) + bw / 2
    o.append(f'<path d="M{rawx},{y0+bh} L{rawx},{dy+22} L{dx-2},{dy+22}" fill="none" stroke="{TXT2}" stroke-width="1.5" marker-end="url(#ar)"/>')
    o.append(f'<path d="M{outx},{y0+bh} L{outx},{dy+22} L{dx+bw+gap+bw/2+3},{dy+22}" fill="none" stroke="{TXT2}" stroke-width="1.5" marker-end="url(#ar)"/>')
    o.append(f'<text x="{rawx+6}" y="{y0+bh+16}" font-size="9" fill="{TXT2}">relit le brut</text>')
    o.append(f'<text x="{outx-6}" y="{y0+bh+16}" font-size="9" fill="{TXT2}" text-anchor="end">compare au résultat</text>')
    o.append("</svg>")
    return "".join(o)


rows_cities = "".join(
    f"<tr><td>{c}</td><td>{fr(a,1)}</td><td>{fr(b,1)}</td><td>+{fr(b-a,1)}</td>"
    f"<td>{fr(n1,1)}</td><td>{fr(n2,1)}</td><td>+{fr(n2-n1,1)}</td></tr>"
    for c, a, b, n1, n2 in cities)
rows_bench = "".join(
    f"<tr><td>×{f}</td><td>{r}</td><td>{fr(mb,2)}</td><td>{fr(d,3)}</td><td>{fr(s,3)}</td><td>{fr(s/d,0)}×</td></tr>"
    for f, r, mb, d, s in bench)
rows_off = " · ".join(f"{c} {fr(k,1)} km" for c, k in offsets)

html = f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8">
<title>Framework Big Data — Gr04 — AMANI Amine — BOUKHARTA Badr</title>
<style>
@page {{ size: A4; margin: 13mm 14mm 13mm 14mm; }}
body {{ {FONT}; font-size: 9.4pt; line-height: 1.34; color: {TXT}; margin: 0; }}
h1, h2, h3, th, strong, b {{ font-weight: normal; }}
h1 {{ font-size: 15.5pt; margin: 0 0 2px; }}
h2 {{ font-size: 11.2pt; margin: 11px 0 4px; padding-bottom: 2px; border-bottom: 1.5px solid {BLUE}; }}
h3 {{ font-size: 9.8pt; margin: 7px 0 2px; }}
p {{ margin: 3px 0 5px; text-align: justify; }}
.meta {{ color: {TXT2}; font-size: 9pt; margin-bottom: 6px; }}
ul {{ margin: 2px 0 5px 16px; padding: 0; }} li {{ margin: 1px 0; }}
table {{ border-collapse: collapse; width: 100%; font-size: 8.8pt; margin: 4px 0 6px; }}
th, td {{ border-bottom: 1px solid {GRID}; padding: 2.5px 5px; text-align: right; }}
th {{ color: {TXT2}; font-weight: normal; border-bottom: 1.5px solid #bbb; }}
th:first-child, td:first-child {{ text-align: left; }}
.q td:nth-child(3), .q th:nth-child(3) {{ text-align: left; padding-left: 18px; }}
.fig {{ margin: 4px 0 2px; break-inside: avoid; }}
.cap {{ font-size: 8.6pt; color: {TXT2}; margin: 1px 0 7px; }}
code {{ font: inherit; }}
.note {{ background: #fff8e6; border-left: 3px solid #f2a600; padding: 4px 8px; margin: 5px 0; font-size: 9pt; }}
.two {{ display: flex; gap: 14px; }} .two > div {{ flex: 1; }}
.pb {{ break-before: page; }}
</style></head><body>

<h1>Jours de forte chaleur dans 10 grandes villes françaises (2000–2025)</h1>
<div class="meta">Framework Big Data — Groupe Gr04 — AMANI Amine, BOUKHARTA Badr — décembre 2026<br>
Dépôt Git : https://github.com/amineamani7/bigdata_project</div>

<h2>1. Problématique</h2>
<p>Le nombre annuel moyen de jours de forte chaleur (Tmax ≥ 30 °C) et de nuits tropicales
(Tmin ≥ 20 °C) a-t-il augmenté entre 2000–2012 et 2013–2025 dans les 10 plus grandes villes
françaises ? Si oui, de combien de jours par an, et quelles villes sont les plus touchées ? La question est
vérifiable : chaque chiffre du résultat final est un simple comptage de jours, recalculable indépendamment.</p>

<h2>2. Jeu de données</h2>
<p>Source : Open-Meteo Historical Weather API (archive-api.open-meteo.com), réanalyse
ERA5 du Centre européen ECMWF — licence CC BY 4.0. Données publiques, différentes de celles des modules
du cours. Justification : une question climatique d'actualité, des données ouvertes et gratuites,
et un volume que l'on peut régler précisément (nombre de villes, de variables et d'années) pour rester entre 1 et 5 Mo.</p>
<p>Téléchargement : 11/12/2026 par src/01_download.py, qui écrit un fichier par ville
tel quel, sans aucune modification, et un MANIFEST.csv (URL, taille, empreinte SHA-256, date).
Taille brute : 3 519 427 octets (3,52 Mo) pour 10 fichiers JSON de 349 à 355 Ko ; le script refuse
de continuer si le total sort de l'intervalle 1–5 Mo.</p>
<p>Schéma brut (un JSON par ville, organisé « en colonnes ») : latitude,
longitude, elevation, timezone, daily_units et
daily, qui contient 6 tableaux parallèles de 9 497 valeurs : time (date),
temperature_2m_max, _min, _mean (°C), precipitation_sum (mm),
wind_speed_10m_max (km/h). Après mise à plat : 94 970 lignes (10 villes × 9 497 jours),
une ligne par couple (ville, jour).</p>

<h2>3. Chaîne de traitement et choix techniques</h2>
<div class="fig">{fig_pipeline()}</div>
<div class="cap">Figure 1 — Pipeline. Chaque étape est un script de src/, enchaîné par run_all.sh qui journalise tout dans evidence/logs/.</div>
<ul>
<li>Stockage brut / traité. Arborescence de type « data lake » : raw/ (JSON immuable + manifeste)
et processed/ (sorties). Le code est prévu pour le S3 (MinIO) d'Onyxia (BUCKET=…) ;
le service Onyxia n'ayant pas pu être utilisé, l'exécution a été faite en local dans un GitHub Codespace
(machine Linux à 2 cœurs) avec la même
arborescence sous data/lake/ (variable MODE de src/common.py).</li>
<li>Spark (PySpark 4.3, local[*]) pour le traitement principal : lecture JSON multi-lignes,
mise à plat des tableaux (posexplode), 12 contrôles qualité, nettoyage, agrégats annuels puis
pivot par période. Écriture en Parquet partitionné par ville (+ CSV lisibles).</li>
<li>DuckDB 2.0 pour la vérification indépendante : une requête SQL écrite séparément recalcule le
résultat final directement depuis le brut et le compare au résultat de Spark.</li>
<li>Mêmes règles des deux côtés : seuils, bornes de plausibilité et périodes sont définis une seule fois
dans common.py. Toutes les étapes écrasent leurs sorties : on peut relancer n'importe laquelle seule.</li>
</ul>

<h3>Alternatives envisagées, mesurées sur nos données</h3>
<p>Spark ou DuckDB ? 05_benchmark.py chronomètre la même agrégation (jours de chaleur par
ville et par an) sur le jeu propre, puis sur ce jeu répliqué 10 et 100 fois (meilleur de 3 essais, GitHub Codespace à 2 cœurs,
11/12/2026) :</p>
<table><tr><th>Volume</th><th>Lignes</th><th>Parquet (Mo)</th><th>DuckDB (s)</th><th>Spark (s)</th><th>Spark / DuckDB</th></tr>{rows_bench}</table>
<p>DuckDB est 8 à 83 fois plus rapide à tous ces volumes : Spark paie un coût fixe (planification, lancement
des tâches) d'environ 0,6 s, quelle que soit la taille. Pour 3,5 Mo, DuckDB seul suffirait. Nous avons
gardé Spark comme moteur principal parce que c'est lui qui passe à l'échelle sur plusieurs machines (section 6),
et DuckDB comme second moteur, dont l'indépendance rend la vérification crédible.</p>
<p>JSON ou Parquet en sortie ? Le brut JSON pèse 3,52 Mo ; le même contenu nettoyé en Parquet compressé
pèse 1,00 Mo (1 000 293 octets, 10 fichiers), soit 3,5 fois moins, avec une lecture par colonne.
Le CSV est conservé seulement pour les petits résultats lisibles par un humain.</p>
<p>Nombre de partitions. Avec la valeur par défaut de Spark (200 partitions après un regroupement), l'étape
d'agrégation produit des dizaines de minuscules fichiers, chacun traité par une tâche, pour seulement 10 villes et
26 ans de données. Nous l'avons fixée à 8 (spark.sql.shuffle.partitions) : dans le Codespace, l'agrégation
prend 5,9 s et le pipeline Spark complet 40,7 s (journal 03_spark_run.log).</p>

<h2>4. Qualité des données</h2>
<p>L'étape 3 de Spark compte, pour chaque contrôle, le nombre de lignes concernées et l'écrit dans
processed/quality_report/ :</p>
<table class="q"><tr><th>Contrôle</th><th>Lignes</th><th>Contrôle</th><th>Lignes</th></tr>
<tr><td>Date illisible</td><td>0</td><td>Tmax ou Tmin hors [−40 ; 50] °C</td><td>0</td></tr>
<tr><td>Doublon (ville, date)</td><td>0</td><td>Tmin &gt; Tmax</td><td>0</td></tr>
<tr><td>Tmax / Tmin / Tmoy manquante</td><td>0 / 0 / 0</td><td>Tmoy hors [Tmin ; Tmax]</td><td>0</td></tr>
<tr><td>Précipitations / vent manquants</td><td>0 / 0</td><td>Précipitations négatives</td><td>0</td></tr>
<tr><td colspan="3">Jours manquants dans le calendrier 2000-01-01 → 2025-12-31</td><td>0</td></tr>
</table>
<p>Les valeurs elles-mêmes sont donc propres : une réanalyse comme ERA5 est un jeu de données reconstruit
et complet, sans les trous d'une station de mesure. Les contrôles restent dans le pipeline, car ils
protègent contre un changement de l'API. Les problèmes réels rencontrés sont ailleurs :</p>
<ul>
<li>Décalage géographique — 94 970 lignes concernées (100 %). L'API ne renvoie pas le point demandé mais
la maille de grille la plus proche. L'écart entre le centre-ville demandé et le point renvoyé va de 2,9 à 6,0 km :
{rows_off}. Exemple : Paris est demandé en 48,857 N / 2,352 E et renvoyé en 48,893 N / 2,292 E.
Traitement : les coordonnées et l'altitude réellement renvoyées sont conservées dans les données
nettoyées et affichées dans le journal, pour que le résultat porte bien sur la maille et non sur la station
du centre-ville.</li>
<li>Structure en colonnes — 10 enregistrements bruts. Chaque fichier JSON n'est qu'un seul objet contenant
des tableaux parallèles : sans mise à plat, Spark ne voit que 10 lignes. Traitement : posexplode
sur les dates, puis lecture de chaque variable à la même position → 94 970 lignes, avec un contrôle que les
tableaux sont alignés (aucun jour manquant ni doublon).</li>
<li>Limitation de débit de l'API — 8 requêtes échouées sur 18 envoyées lors de notre exécution. L'API gratuite
a répondu « HTTP 429 Too Many Requests » à Lyon (3 fois), Nice (3) et Bordeaux (1), et une connexion a expiré
pour Montpellier (1). Traitement : nouvel essai automatique avec attente croissante (10, 20, 30, 40 s)
et pause de 2 s entre les villes ; le téléchargement complet a abouti en 5 min 44 s.</li>
<li>Valeurs extrêmes lissées. Le maximum de Tmax dans tout le jeu est 41,7 °C, alors que des
stations françaises ont dépassé 45 °C en 2019 : une maille d'environ 10 km lisse les pics locaux. Ce n'est
pas une erreur de ligne, mais un biais connu de la réanalyse, qui fait sous-estimer les jours ≥ 30 °C
(voir section 5, limites).</li>
</ul>

<h2>5. Résultats</h2>
<p>Dataset final : processed/heat_days_comparison/ (Parquet + CSV), une ligne par ville. Sur les
10 villes, la moyenne passe de 12,8 à 21,0 jours de chaleur par an (+64 %) et de 13,1 à
18,6 nuits tropicales par an (+41 %). Toutes les villes sont en hausse sur les deux indicateurs.</p>
<div class="fig">{fig_cities()}</div>
<div class="cap">Figure 2 — Moyenne annuelle des jours où Tmax ≥ 30 °C, par période ; l'écart est indiqué au bout des barres.</div>
<table><tr><th>Ville</th><th>Chaleur 2000–12</th><th>Chaleur 2013–25</th><th>Écart</th><th>Nuits 2000–12</th><th>Nuits 2013–25</th><th>Écart</th></tr>{rows_cities}</table>
<p>Les plus touchées : Montpellier (+23,2 jours, plus du double), puis Lyon (+11,1) et Toulouse (+10,9).
Pour les nuits tropicales, ce sont les villes méditerranéennes : Nice (+16,3) et Montpellier (+13,0).
En valeur relative, les villes du nord doublent presque aussi : Paris passe de 5,9 à 11,9 jours (×2,0),
Strasbourg de 8,1 à 16,2 (×2,0).</p>
<div class="fig">{fig_years()}</div>
<div class="cap">Figure 3 — Total des jours de chaleur des 10 villes, par année. Les records sont 2022 (363), 2003 (331) et 2025 (313).</div>

<h3>Vérification indépendante</h3>
<p>04_duckdb_verify.py recalcule les 4 indicateurs par période des 10 villes avec DuckDB, à partir
des fichiers JSON bruts, sans réutiliser ni le code ni les sorties intermédiaires de Spark : il refait lui-même
la lecture, le dédoublonnage, la validité et les moyennes. Il compare ensuite ses 40 valeurs au Parquet final de
Spark : écart absolu maximal 0,0, aucune ville non appariée → « VERIFICATION OK »
(journal evidence/logs/04_duckdb_verify.log).</p>

<h3>Limites</h3>
<ul>
<li>Réanalyse, pas des mesures. Le lissage spatial sous-estime les extrêmes ; les valeurs absolues sont
donc basses, mais la comparaison entre périodes reste cohérente, car le biais est le même pour les deux périodes.</li>
<li>Deux périodes de 13 ans : l'écart est sensible aux années exceptionnelles (2003 d'un côté, 2022 de
l'autre). Une tendance par régression sur les 26 années, avec un test de significativité, serait plus robuste.</li>
<li>Un point par ville, sans tenir compte de l'îlot de chaleur urbain ni des différences entre quartiers.</li>
<li>Exécution locale dans un GitHub Codespace et non sur le cluster Onyxia : les temps mesurés sont ceux
d'une petite machine virtuelle à 2 cœurs.</li>
</ul>

<h2>6. Et si les données étaient 100 fois plus grosses ?</h2>
<p>×100 correspond à environ 350 Mo de JSON et 9,5 millions de lignes, par exemple 1 000 villes, ou les
mêmes villes en données horaires sur plus de 4 ans.</p>
<ul>
<li>Calcul : c'est encore petit. Notre mesure à ×100 montre que l'agrégation prend 0,17 s avec DuckDB et
1,38 s avec Spark sur une machine à 2 cœurs : une seule machine suffit, et DuckDB resterait le choix le plus simple.
Spark ne devient indispensable qu'au-delà de ce qu'une machine peut tenir, autour de ×10 000 et plus
(dizaines de Go), où l'on passerait sur un cluster (exécuteurs Kubernetes sur Onyxia).</li>
<li>Format brut : un JSON multi-lignes ne se découpe pas, et Spark le lit avec une seule tâche par fichier.
Avec des fichiers de 35 Mo ou plus, il faudrait convertir dès l'arrivée en JSON ligne par ligne ou en Parquet,
partitionné par ville et par année.</li>
<li>Ingestion : c'est le vrai goulot. À notre taille, 7 requêtes sur 18 ont déjà reçu une erreur 429 :
×100 représenterait environ 1 000 requêtes, à étaler sur plusieurs heures, à reprendre là où elles se sont
arrêtées (manifeste) et à mettre en cache. Le traitement prendrait des secondes, le téléchargement des heures.</li>
<li>Vérification : comparer 40 valeurs resterait instantané ; on comparerait aussi un échantillon des données
nettoyées et le nombre de lignes de chaque partition.</li>
</ul>

<h2>7. Preuves d'exécution</h2>
<p>Captures numérotées dans evidence/, chacune avec le nom d'utilisateur et l'horodatage visibles
(exécution locale dans un GitHub Codespace, utilisateur codespace, 11/12/2026). Les journaux complets
d'une exécution de bout en bout par run_all.sh (11/12/2026, 22:55 UTC, hôte
codespaces-a65b34) sont dans evidence/logs/ ; les résultats y sont identiques à ceux des captures. 01 environnement (versions) · 02 téléchargement (3,52 Mo) · 03 contenu de
raw/ · 04 fin de l'exécution Spark · 05 interface Spark (onglet Jobs) · 06 contenu de
processed/ · 07 vérification DuckDB (« VERIFICATION OK ») · 08 benchmark.</p>
<p>Reproduction : git clone https://github.com/amineamani7/bigdata_project.git, puis
pip install -r requirements.txt pyspark et bash src/run_all.sh (détails dans le README).</p>
</body></html>"""

open(OUT, "w").write(html)
print("ok", OUT)
