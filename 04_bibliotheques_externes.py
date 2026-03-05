"""
Section 3.1 - Utilisation de bibliothèques extérieures
Génère 3 graphiques :
  1. Carte des dépendances déclarées (api vs optional) avec usage réel
  2. Répartition des imports par origine (Java std / Spring / Externe)
  3. Zoom sur le cas des bibliothèques de logging et JSON (doublons justifiés ?)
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
C_YELLOW    = "#F5A623"

# =================================================================
# Graphique 1 : Dépendances déclarées — type et usage réel
# =================================================================
fig, ax = plt.subplots(figsize=(16, 8))

deps = [
    # (nom, type, nb_imports, nb_fichiers, catégorie)
    ("spring-core",           "api",      611, 200, "Spring"),
    ("spring-context",        "api",      183, 95,  "Spring"),
    ("jspecify (annotations)", "transitive", 371, 318, "Qualité"),
    ("logback-classic",       "optional", 136, 28,  "Logging"),
    ("log4j-api + core + jul","optional", 114, 17,  "Logging"),
    ("commons-logging",       "transitive", 75, 44, "Logging"),
    ("jakarta.servlet-api",   "optional", 58,  16,  "Web"),
    ("spring-web",            "optional", 22,  11,  "Spring"),
    ("snakeyaml",             "optional", 15,  1,   "Config"),
    ("slf4j (jul-to-slf4j)",  "optional", 13,  6,   "Logging"),
    ("jakarta.validation-api","optional", 6,   3,   "Validation"),
    ("kotlin-reflect/stdlib", "optional", 5,   3,   "Kotlin"),
    ("gson",                  "optional", 3,   2,   "JSON"),
    ("jackson-databind",      "optional", 2,   2,   "JSON"),
    ("reactor-core",          "optional", 1,   1,   "Reactive"),
    ("groovy",                "optional", 1,   1,   "Script"),
    ("crac",                  "optional", 1,   1,   "Checkpoint"),
    ("spring-test",           "optional", 0,   0,   "Spring"),
]

cat_colors = {
    "Spring": C_PRIMARY, "Logging": C_ORANGE, "Web": C_PURPLE,
    "Config": C_YELLOW, "Qualité": C_ACCENT, "JSON": "#E74C3C",
    "Validation": "#1ABC9C", "Kotlin": "#8E44AD", "Reactive": "#2980B9",
    "Script": "#7F8C8D", "Checkpoint": "#95A5A6",
}

names = [d[0] for d in deps]
types = [d[1] for d in deps]
n_imports = [d[2] for d in deps]
n_files = [d[3] for d in deps]
cats = [d[4] for d in deps]
colors = [cat_colors[c] for c in cats]

y_pos = range(len(names))
bars = ax.barh(y_pos, n_imports, color=colors, edgecolor='white', height=0.65)

# Marquer le type de dépendance
for i, (t, ni, nf) in enumerate(zip(types, n_imports, n_files)):
    badge_color = {"api": C_SECONDARY, "optional": C_ACCENT, "transitive": C_LIGHT}[t]
    ax.text(-15, i, t, ha='right', va='center', fontsize=7.5,
            bbox=dict(boxstyle='round,pad=0.2', facecolor=badge_color, alpha=0.8, edgecolor='none'),
            color='white' if t != 'transitive' else '#333', fontweight='bold')
    label = f" {ni} imports / {nf} fichiers" if ni > 0 else " NON UTILISÉE"
    color = '#333' if ni > 0 else C_SECONDARY
    ax.text(ni + 3, i, label, va='center', fontsize=8.5, color=color,
            fontweight='bold' if ni == 0 else 'normal')

ax.set_yticks(y_pos)
ax.set_yticklabels(names, fontsize=9)
ax.invert_yaxis()
ax.set_xlabel("Nombre d'imports dans le code source", fontsize=10)
ax.set_title("Dépendances déclarées — type (api/optional/transitive) et usage réel",
             fontsize=13, fontweight='bold')
ax.set_xlim(-80, 750)

# Légende catégories
legend_cats = [mpatches.Patch(color=c, label=n) for n, c in cat_colors.items() if n in cats]
ax.legend(handles=legend_cats, loc='lower right', fontsize=8, title="Catégorie", ncol=3)

plt.tight_layout()
plt.savefig(os.path.join(OUT, "11_dependances_declarees.png"), dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 11_dependances_declarees.png")


# =================================================================
# Graphique 2 : Répartition des imports par origine
# =================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

# Camembert global
origins = {
    "Java standard\n(java.*, javax.*)": 1522,
    "Spring Framework\n(org.springframework.*)": 2186,
    "Bibliothèques externes": 804,
}
colors_pie = [C_LIGHT, C_PRIMARY, C_SECONDARY]

wedges, texts, autotexts = ax1.pie(
    origins.values(), labels=origins.keys(), autopct='%1.0f%%',
    colors=colors_pie, startangle=90, pctdistance=0.75,
    wedgeprops=dict(edgecolor='white', linewidth=2)
)
for t in autotexts:
    t.set_fontsize(12)
    t.set_fontweight('bold')
for t in texts:
    t.set_fontsize(9)

ax1.set_title(f"Origine des {sum(origins.values()):,} imports".replace(',', ' '),
              fontsize=12, fontweight='bold')

# Détail des externes
ext_detail = {
    "jspecify\n(@Nullable)": 371,
    "Logback": 136,
    "Log4J2": 114,
    "Commons\nLogging": 75,
    "Jakarta\nServlet": 58,
    "SnakeYAML": 15,
    "SLF4J": 13,
    "Autres\n(7 libs)": 22,
}
colors_ext = [C_ACCENT, C_ORANGE, "#E67E22", "#F39C12",
              C_PURPLE, C_YELLOW, "#3498DB", C_LIGHT]

wedges2, texts2, autotexts2 = ax2.pie(
    ext_detail.values(), labels=ext_detail.keys(), autopct='%1.0f%%',
    colors=colors_ext, startangle=90, pctdistance=0.78,
    wedgeprops=dict(edgecolor='white', linewidth=2)
)
for t in autotexts2:
    t.set_fontsize(9)
    t.set_fontweight('bold')
for t in texts2:
    t.set_fontsize(8)

ax2.set_title(f"Détail des 804 imports externes\n(17 bibliothèques)",
              fontsize=12, fontweight='bold')

plt.tight_layout()
plt.savefig(os.path.join(OUT, "12_repartition_imports.png"), dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 12_repartition_imports.png")


# =================================================================
# Graphique 3 : Bibliothèques multiples — logging et JSON
# =================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))

# --- Logging ---
log_libs = ["Logback", "Log4J2", "SLF4J", "Commons\nLogging"]
log_files = [28, 17, 8, 45]
log_colors = ["#E67E22", "#D35400", "#3498DB", "#2C3E50"]
log_packages = [
    "logging/logback\nlogging/structured",
    "logging/log4j2",
    "logging/log4j2\nlogging/logback",
    "(partout —\nfaçade interne)"
]

bars1 = ax1.bar(range(len(log_libs)), log_files, color=log_colors, edgecolor='white', width=0.6)
ax1.set_xticks(range(len(log_libs)))
ax1.set_xticklabels(log_libs, fontsize=10)
ax1.set_ylabel("Nombre de fichiers utilisant la lib", fontsize=10)
ax1.set_title("4 bibliothèques de logging\n(pas de doublon — chacune dans son package dédié)",
              fontsize=11, fontweight='bold')

for i, (v, pkg) in enumerate(zip(log_files, log_packages)):
    ax1.text(i, v + 1, f"{v} fichiers", ha='center', fontsize=9, fontweight='bold')
    ax1.text(i, -5, pkg, ha='center', fontsize=7.5, color='gray', style='italic')

ax1.set_ylim(-12, 55)

# Annotation "0 overlap"
ax1.annotate("0 overlap\nentre Logback\net Log4J2",
             xy=(0.5, 0.7), xycoords='axes fraction',
             fontsize=10, ha='center', color=C_ACCENT, fontweight='bold',
             bbox=dict(boxstyle='round,pad=0.4', facecolor='#E8F8E8', edgecolor=C_ACCENT))

# --- JSON ---
json_libs = ["Jackson", "Gson", "BasicJsonParser\n(interne)"]
json_files = [3, 2, 1]
json_colors = ["#E74C3C", "#F39C12", C_LIGHT]
json_roles = [
    "Priorité 1\n(si sur classpath)",
    "Priorité 2\n(fallback)",
    "Priorité 3\n(aucune dépendance)"
]

bars2 = ax2.bar(range(len(json_libs)), json_files, color=json_colors, edgecolor='white', width=0.6)
ax2.set_xticks(range(len(json_libs)))
ax2.set_xticklabels(json_libs, fontsize=10)
ax2.set_ylabel("Nombre de fichiers", fontsize=10)
ax2.set_title("3 parseurs JSON\n(stratégie de fallback via Factory)",
              fontsize=11, fontweight='bold')

for i, (v, role) in enumerate(zip(json_files, json_roles)):
    ax2.text(i, v + 0.1, f"{v} fichiers", ha='center', fontsize=9, fontweight='bold')
    ax2.text(i, -0.6, role, ha='center', fontsize=8, color='gray', style='italic')

ax2.set_ylim(-1.2, 5)

# Flèche de priorité
ax2.annotate("", xy=(2.3, 3.5), xytext=(-0.3, 3.5),
             arrowprops=dict(arrowstyle='->', color='gray', lw=1.5))
ax2.text(1, 3.7, "Ordre de priorité (classpath detection)", ha='center', fontsize=8, color='gray')

plt.tight_layout()
plt.savefig(os.path.join(OUT, "13_logging_json_doublons.png"), dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 13_logging_json_doublons.png")


print("\n=== Tous les graphiques section 3.1 générés ===")
