"""
Section 1.2 - Description et documentation du projet
Génère 3 graphiques :
  1. Inventaire des fichiers de documentation à la racine (présence/absence)
  2. Répartition de la doc Antora par catégorie (pages)
  3. Couverture Javadoc dans core/spring-boot (classes vs méthodes)
"""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import os

OUT = os.path.join(os.path.dirname(__file__), "graphiques")
os.makedirs(OUT, exist_ok=True)

# Couleurs
C_OK       = "#50B86C"
C_MISSING  = "#D94A4A"
C_PARTIAL  = "#F5A623"
C_PRIMARY  = "#4A90D9"
C_LIGHT    = "#A0C4E8"

# =================================================================
# Graphique 1 : Inventaire documentation racine du projet
# =================================================================
fig, ax = plt.subplots(figsize=(12, 5))

docs = [
    ("README.adoc",       "Présent", 119, "À jour (déc. 2025), concis, avec exemple de code"),
    ("CONTRIBUTING.adoc", "Présent", 63,  "À jour (DCO 2025), conventions de code, outils"),
    ("LICENSE.txt",       "Présent", 201, "Apache 2.0 — licence standard"),
    ("SUPPORT.adoc",      "Présent", 29,  "Canaux de support (SO, GitHub, VMware)"),
    ("CHANGELOG",         "Absent",  0,   "Pas de changelog — release notes sur GitHub Wiki"),
    ("SECURITY.md",       "Absent",  0,   "Pas de fichier dédié — mentionné dans CONTRIBUTING"),
    ("CODE_OF_CONDUCT",   "Absent",  0,   "Pas de fichier dédié — lien dans CONTRIBUTING"),
]

names  = [d[0] for d in docs]
status = [d[1] for d in docs]
lines  = [d[2] for d in docs]
notes  = [d[3] for d in docs]
colors = [C_OK if s == "Présent" else C_MISSING for s in status]

y_pos = range(len(names))
bars = ax.barh(y_pos, lines, color=colors, edgecolor='white', height=0.6)

ax.set_yticks(y_pos)
ax.set_yticklabels(names, fontsize=11, fontfamily='monospace')
ax.invert_yaxis()
ax.set_xlabel("Nombre de lignes", fontsize=10)
ax.set_title("Fichiers de documentation à la racine du projet",
             fontsize=14, fontweight='bold')

# Annotations à droite de chaque barre
for i, (v, note, s) in enumerate(zip(lines, notes, status)):
    label = f"  {v} lignes — {note}" if v > 0 else f"  {note}"
    ax.text(max(v, 5), i, label, va='center', fontsize=8.5, color='#333')

legend = [mpatches.Patch(color=C_OK, label='Présent'),
          mpatches.Patch(color=C_MISSING, label='Absent')]
ax.legend(handles=legend, loc='lower right', fontsize=10)

ax.set_xlim(0, 350)
plt.tight_layout()
plt.savefig(os.path.join(OUT, "04_inventaire_docs_racine.png"), dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 04_inventaire_docs_racine.png")


# =================================================================
# Graphique 2 : Documentation Antora — répartition par catégorie
# =================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
fig.suptitle("Documentation officielle (module documentation/spring-boot-docs)",
             fontsize=14, fontweight='bold', y=1.02)

# Camembert : répartition des 159 pages .adoc
categories = {
    "Référence (features, config...)": 86,
    "How-to (guides pratiques)":       29,
    "Annexes (propriétés, deps...)":   9,
    "Tutoriels":                       3,
    "Navigation / Redirects / Autres": 32,
}

labels = list(categories.keys())
sizes  = list(categories.values())
colors_pie = ["#4A90D9", "#50B86C", "#F5A623", "#9B59B6", "#BDC3C7"]
explode = (0.03, 0.03, 0.03, 0.08, 0.03)

wedges, texts, autotexts = ax1.pie(sizes, labels=None, autopct='%1.0f%%',
                                    colors=colors_pie, explode=explode,
                                    startangle=90, pctdistance=0.8)
for t in autotexts:
    t.set_fontsize(10)
    t.set_fontweight('bold')

ax1.legend(labels, loc='center left', bbox_to_anchor=(-0.15, -0.25),
           fontsize=9, ncol=2)
ax1.set_title(f"Répartition des 159 pages .adoc", fontsize=11)

# Barres : top pages les plus longues
top_pages = [
    ("redirect.adoc\n(redirections)", 2306),
    ("external-config.adoc\n(config externe)", 1391),
    ("endpoints.adoc\n(actuator endpoints)", 1345),
    ("metrics.adoc\n(métriques)", 1239),
    ("spring-boot-applications.adoc\n(testing)", 937),
    ("logging.adoc\n(logging)", 870),
    ("nosql.adoc\n(NoSQL)", 755),
    ("servlet.adoc\n(web servlet)", 749),
    ("webserver.adoc\n(how-to serveur)", 586),
]

page_names = [p[0] for p in reversed(top_pages)]
page_lines = [p[1] for p in reversed(top_pages)]

ax2.barh(range(len(page_names)), page_lines, color=C_PRIMARY, edgecolor='white', height=0.7)
ax2.set_yticks(range(len(page_names)))
ax2.set_yticklabels(page_names, fontsize=8)
ax2.set_xlabel("Lignes", fontsize=10)
ax2.set_title("Top 9 des pages les plus longues", fontsize=11)
for i, v in enumerate(page_lines):
    ax2.text(v + 20, i, str(v), va='center', fontsize=9)

plt.tight_layout()
plt.savefig(os.path.join(OUT, "05_documentation_antora.png"), dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 05_documentation_antora.png")


# =================================================================
# Graphique 3 : Couverture Javadoc dans core/spring-boot
# =================================================================
fig, ax = plt.subplots(figsize=(10, 5))

javadoc_data = {
    "Fichiers avec\nau moins 1 Javadoc":    (531, 531),   # (avec, total)
    "Classes/interfaces\npubliques":         (320, 320),
    "Méthodes\npubliques":                   (780, 1754),
}

labels = list(javadoc_data.keys())
with_jd = [v[0] for v in javadoc_data.values()]
total   = [v[1] for v in javadoc_data.values()]
without = [t - w for t, w in zip(total, with_jd)]

x = np.arange(len(labels))
width = 0.45

bars1 = ax.bar(x, with_jd, width, label='Avec Javadoc', color=C_OK, edgecolor='white')
bars2 = ax.bar(x, without, width, bottom=with_jd, label='Sans Javadoc', color=C_MISSING, edgecolor='white', alpha=0.7)

ax.set_xticks(x)
ax.set_xticklabels(labels, fontsize=10)
ax.set_ylabel("Nombre", fontsize=11)
ax.set_title("Couverture Javadoc — module core/spring-boot (src/main)",
             fontsize=14, fontweight='bold')
ax.legend(fontsize=11)

# Étiquettes de pourcentage
for i, (w, t) in enumerate(zip(with_jd, total)):
    pct = w * 100 // t
    ax.text(i, t + 20, f"{pct}%\n({w}/{t})", ha='center', fontsize=10, fontweight='bold',
            color=C_OK if pct >= 80 else (C_PARTIAL if pct >= 50 else C_MISSING))

plt.tight_layout()
plt.savefig(os.path.join(OUT, "06_couverture_javadoc.png"), dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 06_couverture_javadoc.png")


print("\n=== Tous les graphiques section 1.2 générés ===")
