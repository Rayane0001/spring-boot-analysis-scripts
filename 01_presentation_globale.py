"""
Section 1 - Présentation globale du module core/spring-boot
Génère 3 graphiques :
  1. Répartition des fichiers source par package (barres horizontales)
  2. Comparaison code source vs code de test (barres groupées)
  3. Top 15 des plus gros fichiers (barres horizontales)
"""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import os

OUT = os.path.join(os.path.dirname(__file__), "graphiques")
os.makedirs(OUT, exist_ok=True)

# ── Couleurs cohérentes pour tout le rapport ──
C_PRIMARY   = "#4A90D9"
C_SECONDARY = "#D94A4A"
C_ACCENT    = "#50B86C"
C_LIGHT     = "#A0C4E8"

# =================================================================
# Graphique 1 : Répartition des fichiers et lignes par package
# =================================================================
packages_data = {
    "context":     (174, 22321),
    "logging":     (83,  9827),
    "web":         (39,  4250),
    "convert":     (32,  2839),
    "ssl":         (24,  3107),
    "diagnostics": (24,  2199),
    "env":         (13,  1770),
    "json":        (12,  2300),
    "origin":      (10,  1024),
    "task":        (9,   1259),
    "support":     (9,   1043),
    "info":        (8,   1336),
    "ansi":        (8,   718),
    "bootstrap":   (7,   566),
    "availability":(7,   419),
    "validation":  (6,   427),
    "system":      (6,   742),
    "io":          (5,   476),
    "builder":     (4,   853),
    "cloud":       (3,   510),
    "util":        (3,   795),
    "admin":       (3,   239),
    "thread":      (2,   85),
    "retry":       (2,   287),
    "(racine)":    (38,  5504),
}

# Trier par nombre de fichiers décroissant
sorted_pkgs = sorted(packages_data.items(), key=lambda x: x[1][0], reverse=True)
names   = [p[0] for p in sorted_pkgs]
files   = [p[1][0] for p in sorted_pkgs]
lines   = [p[1][1] for p in sorted_pkgs]

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 9))
fig.suptitle("Module core/spring-boot — Répartition du code par package",
             fontsize=15, fontweight='bold', y=0.98)

y_pos = range(len(names))

# Barres : nombre de fichiers
bars1 = ax1.barh(y_pos, files, color=C_PRIMARY, edgecolor='white', height=0.7)
ax1.set_yticks(y_pos)
ax1.set_yticklabels(names, fontsize=9)
ax1.invert_yaxis()
ax1.set_xlabel("Nombre de fichiers .java", fontsize=10)
ax1.set_title("Fichiers par package", fontsize=12, fontweight='bold')
for i, v in enumerate(files):
    ax1.text(v + 1, i, str(v), va='center', fontsize=8, color='#333')

# Barres : nombre de lignes
bars2 = ax2.barh(y_pos, lines, color=C_SECONDARY, edgecolor='white', height=0.7)
ax2.set_yticks(y_pos)
ax2.set_yticklabels(names, fontsize=9)
ax2.invert_yaxis()
ax2.set_xlabel("Nombre de lignes de code", fontsize=10)
ax2.set_title("Lignes de code par package", fontsize=12, fontweight='bold')
for i, v in enumerate(lines):
    ax2.text(v + 100, i, f"{v:,}".replace(",", " "), va='center', fontsize=8, color='#333')

plt.tight_layout(rect=[0, 0, 1, 0.95])
plt.savefig(os.path.join(OUT, "01_repartition_packages.png"), dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 01_repartition_packages.png")


# =================================================================
# Graphique 2 : Code source vs Code de test
# =================================================================
fig, ax = plt.subplots(figsize=(10, 6))

categories  = ["Fichiers .java", "Lignes de code"]
src_values  = [533, 64896]
test_values = [424, 68292]

x = range(len(categories))
width = 0.35

bars_src  = ax.bar([i - width/2 for i in x], src_values, width,
                   label='Code source (src/main)', color=C_PRIMARY, edgecolor='white')
bars_test = ax.bar([i + width/2 for i in x], test_values, width,
                   label='Code de test (src/test)', color=C_ACCENT, edgecolor='white')

ax.set_xticks(x)
ax.set_xticklabels(categories, fontsize=12)
ax.set_title("Code source vs Code de test — module core/spring-boot",
             fontsize=14, fontweight='bold')
ax.legend(fontsize=11)
ax.set_ylabel("Quantité", fontsize=11)

# Étiquettes sur les barres
for bar in bars_src:
    h = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2., h + 500,
            f'{h:,}'.replace(',', ' '), ha='center', va='bottom', fontsize=11, fontweight='bold')
for bar in bars_test:
    h = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2., h + 500,
            f'{h:,}'.replace(',', ' '), ha='center', va='bottom', fontsize=11, fontweight='bold')

# Annotations ratio
ax.annotate("Ratio test/src :\n0.80 (fichiers)\n1.05 (lignes)",
            xy=(0.75, 0.85), xycoords='axes fraction',
            fontsize=10, ha='center',
            bbox=dict(boxstyle='round,pad=0.5', facecolor='lightyellow', edgecolor='gray'))

ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda x, _: f'{int(x):,}'.replace(',', ' ')))
plt.tight_layout()
plt.savefig(os.path.join(OUT, "02_source_vs_test.png"), dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 02_source_vs_test.png")


# =================================================================
# Graphique 3 : Top 15 des fichiers les plus gros
# =================================================================
top_files = [
    ("SpringApplication",                1876, "racine"),
    ("ConfigurationPropertyName",        1218, "context"),
    ("JsonWriter",                       1082, "json"),
    ("Binder",                            696, "context"),
    ("SpringApplicationBuilder",          610, "builder"),
    ("ConfigDataEnvironmentContributor",  605, "context"),
    ("ApplicationConversionService",      596, "convert"),
    ("PropertyMapper",                    560, "context"),
    ("Log4J2LoggingSystem",              553, "logging"),
    ("PemPrivateKeyParser",              542, "ssl"),
    ("LogbackLoggingSystem",             521, "logging"),
    ("LoggingApplicationListener",       493, "context"),
    ("StandardStackTracePrinter",        486, "logging"),
    ("JavaBeanBinder",                   474, "context"),
    ("SpringBootJoranConfigurator",      459, "logging"),
]

# Couleur par package
pkg_colors = {
    "racine":  "#E74C3C",
    "context": "#3498DB",
    "json":    "#F39C12",
    "builder": "#9B59B6",
    "convert": "#1ABC9C",
    "logging": "#E67E22",
    "ssl":     "#2ECC71",
}

fig, ax = plt.subplots(figsize=(14, 8))

names_f  = [f[0] for f in reversed(top_files)]
lines_f  = [f[1] for f in reversed(top_files)]
colors_f = [pkg_colors.get(f[2], "#95A5A6") for f in reversed(top_files)]
pkgs_f   = [f[2] for f in reversed(top_files)]

bars = ax.barh(range(len(names_f)), lines_f, color=colors_f, edgecolor='white', height=0.7)

# Seuils visuels
ax.axvline(x=500, color='orange', linestyle='--', alpha=0.7, linewidth=1.2)
ax.axvline(x=1000, color='red', linestyle='--', alpha=0.7, linewidth=1.2)
ax.text(510, len(names_f)-0.5, "Seuil 500 lignes\n(attention)", fontsize=8, color='orange', va='top')
ax.text(1010, len(names_f)-0.5, "Seuil 1000 lignes\n(critique)", fontsize=8, color='red', va='top')

ax.set_yticks(range(len(names_f)))
ax.set_yticklabels([f"{n}\n({p})" for n, p in zip(names_f, pkgs_f)], fontsize=8)
ax.set_xlabel("Nombre de lignes", fontsize=11)
ax.set_title("Top 15 des plus gros fichiers — module core/spring-boot",
             fontsize=14, fontweight='bold')

for i, v in enumerate(lines_f):
    ax.text(v + 15, i, str(v), va='center', fontsize=9, fontweight='bold')

# Légende packages
from matplotlib.patches import Patch
legend_elements = [Patch(facecolor=c, label=p) for p, c in pkg_colors.items()]
ax.legend(handles=legend_elements, loc='lower right', title="Package", fontsize=8, title_fontsize=9)

plt.tight_layout()
plt.savefig(os.path.join(OUT, "03_top_fichiers.png"), dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 03_top_fichiers.png")

print("\n=== Tous les graphiques ont été générés dans", OUT, "===")
