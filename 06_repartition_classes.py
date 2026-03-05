"""
Section 3.3 - Répartition des classes dans les paquetages
Génère 4 graphiques :
  1. Distribution du nombre de classes par package (histogramme + stats)
  2. Packages feuilles vs non-feuilles : où sont les classes ?
  3. Hiérarchies parallèles src/test — corrélation des tailles
  4. Cohésion interne de quelques packages clés
"""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import os

OUT = os.path.join(os.path.dirname(__file__), "graphiques")
os.makedirs(OUT, exist_ok=True)

C_PRIMARY   = "#4A90D9"
C_SECONDARY = "#D94A4A"
C_ACCENT    = "#50B86C"
C_ORANGE    = "#E67E22"
C_PURPLE    = "#9B59B6"
C_LIGHT     = "#BDC3C7"

# =================================================================
# Graphique 1 : Distribution du nombre de classes par package
# =================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))

# Raw class counts per package (sorted)
pkg_counts = [
    ("context/config", 46), ("(root)", 38), ("ctx/prop/bind", 32), ("convert", 32),
    ("ctx/prop/source", 31), ("ctx/properties", 29), ("log/logback", 28),
    ("logging", 20), ("log/log4j2", 19), ("diag/analyzer", 17),
    ("env", 13), ("ssl", 13), ("web/servlet", 13), ("json", 12),
    ("log/structured", 12), ("ctx/event", 10), ("origin", 10),
    ("support", 9), ("task", 9), ("web/ctx/reactive", 9),
    ("ansi", 8), ("info", 8), ("ssl/pem", 8), ("availability", 7),
    ("bootstrap", 7), ("diagnostics", 7), ("web/error", 7),
    ("context", 6), ("system", 6), ("ctx/annotation", 5), ("ctx/prop/bind/val", 5),
    ("io", 5), ("web/ctx/servlet", 5), ("web/servlet/sup", 5),
    ("builder", 4), ("ctx/metrics/buf", 4), ("ctx/prop/bind/hdl", 4),
    ("log/java", 4), ("admin", 3), ("cloud", 3), ("ssl/jks", 3),
    ("util", 3), ("validation", 3), ("val/beanval", 3),
    ("ctx/logging", 2), ("retry", 2), ("thread", 2),
]

counts = [c for _, c in pkg_counts]

# Histogram
bins = [0, 5, 10, 15, 20, 25, 30, 35, 40, 50]
ax1.hist(counts, bins=bins, color=C_PRIMARY, edgecolor='white', rwidth=0.85)
ax1.axvline(x=np.mean(counts), color=C_SECONDARY, linestyle='--', linewidth=2, label=f'Moyenne = {np.mean(counts):.1f}')
ax1.axvline(x=np.median(counts), color=C_ACCENT, linestyle='--', linewidth=2, label=f'Médiane = {np.median(counts):.0f}')
ax1.set_xlabel("Nombre de classes par package", fontsize=10)
ax1.set_ylabel("Nombre de packages", fontsize=10)
ax1.set_title("Distribution des classes par package", fontsize=12, fontweight='bold')
ax1.legend(fontsize=9)

# Stats box
stats_text = f"Total: 531 classes / 47 packages\nMin: 2  Max: 46\nMoyenne: {np.mean(counts):.1f}  Médiane: {np.median(counts):.0f}"
ax1.text(0.95, 0.95, stats_text, transform=ax1.transAxes, fontsize=9,
         va='top', ha='right',
         bbox=dict(boxstyle='round,pad=0.5', facecolor='lightyellow', edgecolor='gray'))

# Top 15 packages by size
top15 = pkg_counts[:15]
names_t = [p[0] for p in reversed(top15)]
counts_t = [p[1] for p in reversed(top15)]

bars = ax2.barh(range(len(names_t)), counts_t, color=C_PRIMARY, edgecolor='white', height=0.65)
ax2.set_yticks(range(len(names_t)))
ax2.set_yticklabels(names_t, fontsize=8.5, fontfamily='monospace')
ax2.set_xlabel("Nombre de classes", fontsize=10)
ax2.set_title("Top 15 des packages les plus peuplés", fontsize=12, fontweight='bold')

for i, v in enumerate(counts_t):
    pct = v * 100 // 531
    ax2.text(v + 0.3, i, f"{v} ({pct}%)", va='center', fontsize=8.5)

# Cumulative percentage annotation
top15_total = sum(counts_t)
ax2.annotate(f"Top 15 = {top15_total} classes\nsoit {top15_total*100//531}% du total",
             xy=(0.95, 0.05), xycoords='axes fraction', fontsize=10, ha='right',
             bbox=dict(boxstyle='round,pad=0.4', facecolor='#FCE4E4', edgecolor=C_SECONDARY))

plt.tight_layout()
plt.savefig(os.path.join(OUT, "18_distribution_classes.png"), dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 18_distribution_classes.png")


# =================================================================
# Graphique 2 : Packages feuilles vs non-feuilles
# =================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

# Pie chart : leaf vs non-leaf classes
leaf_classes = 370
nonleaf_classes = 161
ax1.pie([leaf_classes, nonleaf_classes],
        labels=[f"Packages feuilles\n({leaf_classes} classes, 38 pkgs)",
                f"Packages non-feuilles\n({nonleaf_classes} classes, 9 pkgs)"],
        colors=[C_PRIMARY, C_ORANGE], autopct='%1.0f%%',
        startangle=90, pctdistance=0.75,
        wedgeprops=dict(edgecolor='white', linewidth=2))
ax1.set_title("Où sont les classes ?\nFeuilles vs Non-feuilles", fontsize=12, fontweight='bold')

# Non-leaf packages detail
nonleaf_pkgs = [
    ("(root)", 38), ("ctx/prop/bind", 32), ("ctx/properties", 29),
    ("logging", 20), ("ssl", 13), ("web/servlet", 13),
    ("diagnostics", 7), ("context", 6), ("validation", 3),
]

names_nl = [p[0] for p in reversed(nonleaf_pkgs)]
counts_nl = [p[1] for p in reversed(nonleaf_pkgs)]

bars2 = ax2.barh(range(len(names_nl)), counts_nl, color=C_ORANGE, edgecolor='white', height=0.6)
ax2.set_yticks(range(len(names_nl)))
ax2.set_yticklabels(names_nl, fontsize=9, fontfamily='monospace')
ax2.set_xlabel("Nombre de classes", fontsize=10)
ax2.set_title("Détail des 9 packages non-feuilles\nqui contiennent des classes", fontsize=12, fontweight='bold')

for i, v in enumerate(counts_nl):
    ax2.text(v + 0.3, i, str(v), va='center', fontsize=9, fontweight='bold')

ax2.annotate("Ces packages ont des classes\nET des sous-packages →\nresponsabilités potentiellement\nmal séparées",
             xy=(0.95, 0.05), xycoords='axes fraction', fontsize=8.5, ha='right',
             color=C_ORANGE,
             bbox=dict(boxstyle='round,pad=0.4', facecolor='#FEF3E2', edgecolor=C_ORANGE))

plt.tight_layout()
plt.savefig(os.path.join(OUT, "19_feuilles_vs_nonfeuilles.png"), dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 19_feuilles_vs_nonfeuilles.png")


# =================================================================
# Graphique 3 : Corrélation src/test
# =================================================================
fig, ax = plt.subplots(figsize=(10, 8))

# Paired data: (src_count, test_count, pkg_name)
paired = [
    (46, 43, "ctx/config"), (38, 26, "(root)"), (32, 29, "convert"),
    (32, 16, "ctx/prop/bind"), (31, 30, "ctx/prop/source"), (29, 21, "ctx/properties"),
    (28, 23, "log/logback"), (20, 16, "logging"), (19, 21, "log/log4j2"),
    (17, 15, "diag/analyzer"), (13, 10, "web/servlet"), (13, 10, "ssl"),
    (13, 10, "env"), (12, 10, "log/structured"), (12, 7, "json"),
    (10, 1, "ctx/event"), (10, 9, "origin"), (9, 2, "web/ctx/reactive"),
    (9, 4, "task"), (9, 6, "support"), (8, 6, "ssl/pem"), (8, 7, "info"),
    (8, 4, "ansi"), (7, 2, "availability"), (7, 1, "bootstrap"),
    (7, 2, "web/error"), (7, 3, "diagnostics"), (6, 5, "context"),
    (6, 5, "system"), (5, 3, "ctx/annotation"), (5, 4, "ctx/prop/bind/val"),
    (5, 5, "io"), (5, 1, "web/ctx/servlet"), (5, 3, "web/servlet/sup"),
    (4, 1, "builder"), (4, 1, "ctx/metrics/buf"), (4, 3, "ctx/prop/bind/hdl"),
    (4, 2, "log/java"), (3, 2, "cloud"), (3, 3, "util"), (3, 1, "ssl/jks"),
    (3, 4, "validation"), (3, 1, "val/beanval"), (3, 1, "admin"),
    (2, 2, "ctx/logging"), (2, 1, "retry"),
]

src_vals = [p[0] for p in paired]
test_vals = [p[1] for p in paired]
names_p = [p[2] for p in paired]

ax.scatter(src_vals, test_vals, c=C_PRIMARY, s=60, alpha=0.7, edgecolors='white', zorder=5)

# Regression line
z = np.polyfit(src_vals, test_vals, 1)
p_line = np.poly1d(z)
x_fit = np.linspace(0, 50, 100)
ax.plot(x_fit, p_line(x_fit), '--', color=C_SECONDARY, linewidth=1.5,
        label=f'Régression (pente={z[0]:.2f}, R²={np.corrcoef(src_vals, test_vals)[0,1]**2:.2f})')

# Diagonal (1:1)
ax.plot([0, 50], [0, 50], ':', color=C_LIGHT, linewidth=1, label='Ratio 1:1')

# Annotate outliers
for s, t, n in paired:
    ratio = t / s if s > 0 else 0
    if (ratio < 0.3 and s > 5) or s > 25:
        ax.annotate(n, (s, t), fontsize=7, ha='left', va='bottom',
                    xytext=(3, 3), textcoords='offset points')

ax.set_xlabel("Nombre de classes source", fontsize=11)
ax.set_ylabel("Nombre de classes test", fontsize=11)
ax.set_title("Corrélation src/test — les gros packages source sont-ils bien testés ?",
             fontsize=13, fontweight='bold')
ax.legend(fontsize=9)
ax.set_xlim(0, 50)
ax.set_ylim(0, 50)

plt.tight_layout()
plt.savefig(os.path.join(OUT, "20_correlation_src_test.png"), dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 20_correlation_src_test.png")


# =================================================================
# Graphique 4 : Cohésion interne de packages clés
# =================================================================
fig, ax = plt.subplots(figsize=(14, 6))

# Cohesion data: (package, internal_imports, external_boot_imports, cohesion%)
cohesion_data = [
    ("json",              8,  1,  89),
    ("ssl/pem",           2,  2,  50),
    ("ctx/prop/bind",    29, 60,  33),
    ("web/servlet",       2, 13,  13),
    ("context/config",    9, 106,  8),
    ("env",               1, 21,   5),
    ("convert",           0,  2,   0),
    ("diag/analyzer",     0, 55,   0),
    ("log/logback",       0, 60,   0),
    ("log/log4j2",        0, 54,   0),
]

names_c = [d[0] for d in cohesion_data]
cohesions = [d[3] for d in cohesion_data]
internal = [d[1] for d in cohesion_data]
external = [d[2] for d in cohesion_data]

x = np.arange(len(names_c))
width = 0.35

bars1 = ax.bar(x - width/2, internal, width, label='Imports internes (même package)',
               color=C_ACCENT, edgecolor='white')
bars2 = ax.bar(x + width/2, external, width, label='Imports boot.* (autres packages)',
               color=C_SECONDARY, edgecolor='white', alpha=0.7)

ax.set_xticks(x)
ax.set_xticklabels(names_c, fontsize=8.5, rotation=30, ha='right', fontfamily='monospace')
ax.set_ylabel("Nombre d'imports", fontsize=10)
ax.set_title("Cohésion interne — imports internes vs imports depuis d'autres packages boot.*",
             fontsize=13, fontweight='bold')
ax.legend(fontsize=9)

# Add cohesion percentage labels
for i, coh in enumerate(cohesions):
    total = internal[i] + external[i]
    y_pos = max(internal[i], external[i]) + 3
    color = C_ACCENT if coh >= 50 else (C_ORANGE if coh >= 20 else C_SECONDARY)
    ax.text(i, y_pos, f"{coh}%", ha='center', fontsize=10, fontweight='bold', color=color)

# Annotation
ax.annotate("Cohésion = imports internes /\n(internes + externes boot.*)\n\nHaute = package autonome\nBasse = fort couplage",
            xy=(0.98, 0.95), xycoords='axes fraction', fontsize=8.5, ha='right', va='top',
            bbox=dict(boxstyle='round,pad=0.4', facecolor='lightyellow', edgecolor='gray'))

plt.tight_layout()
plt.savefig(os.path.join(OUT, "21_cohesion_packages.png"), dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 21_cohesion_packages.png")


print("\n=== Tous les graphiques section 3.3 générés ===")
