"""
Section 3.2 - Organisation en paquetages
Génère 4 graphiques :
  1. Graphe de dépendances inter-packages (top-level) avec cycles mis en évidence
  2. Hiérarchie : profondeur et taille par package (treemap-like)
  3. Miroir src/test — couverture de la hiérarchie de test
  4. Analyse sémantique des noms de packages (ce qu'ils révèlent)
"""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.lines as mlines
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
# Graphique 1 : Graphe de dépendances inter-packages
# =================================================================
fig, ax = plt.subplots(figsize=(16, 14))

# Node positions (manually laid out for clarity)
positions = {
    "(root)":       (0.50, 0.92),
    "context":      (0.30, 0.65),
    "logging":      (0.70, 0.65),
    "bootstrap":    (0.15, 0.82),
    "env":          (0.15, 0.55),
    "diagnostics":  (0.45, 0.50),
    "convert":      (0.60, 0.45),
    "origin":       (0.38, 0.35),
    "support":      (0.85, 0.85),
    "web":          (0.85, 0.55),
    "builder":      (0.30, 0.92),
    "ssl":          (0.75, 0.30),
    "json":         (0.85, 0.45),
    "ansi":         (0.55, 0.80),
    "system":       (0.65, 0.30),
    "io":           (0.75, 0.15),
    "util":         (0.90, 0.30),
    "cloud":        (0.10, 0.70),
    "availability": (0.10, 0.45),
    "validation":   (0.25, 0.40),
    "admin":        (0.05, 0.85),
    "info":         (0.90, 0.15),
    "task":         (0.50, 0.35),
    "retry":        (0.40, 0.20),
    "thread":       (0.55, 0.15),
}

# File counts per package for node sizing
pkg_sizes = {
    "(root)": 38, "context": 174, "logging": 83, "web": 39, "convert": 32,
    "ssl": 24, "diagnostics": 24, "env": 13, "json": 12, "origin": 10,
    "task": 9, "support": 9, "info": 8, "ansi": 8, "bootstrap": 7,
    "availability": 7, "validation": 6, "system": 6, "io": 5, "builder": 4,
    "util": 3, "cloud": 3, "admin": 3, "thread": 2, "retry": 2,
}

# Dependencies with weights
deps = [
    # (src, dst, weight)  — only significant ones (weight >= 2)
    ("(root)", "bootstrap", 8), ("(root)", "context", 5), ("(root)", "ansi", 4),
    ("(root)", "system", 3),
    ("context", "origin", 29), ("context", "bootstrap", 23), ("context", "(root)", 17),
    ("context", "logging", 16), ("context", "env", 12), ("context", "diagnostics", 6),
    ("context", "convert", 4), ("context", "availability", 3), ("context", "system", 2),
    ("context", "cloud", 2), ("context", "validation", 2),
    ("logging", "json", 26), ("logging", "ansi", 11), ("logging", "context", 11),
    ("logging", "util", 10), ("logging", "io", 3),
    ("diagnostics", "context", 13), ("diagnostics", "origin", 6), ("diagnostics", "(root)", 2),
    ("env", "origin", 16), ("env", "bootstrap", 3),
    ("support", "(root)", 12), ("support", "bootstrap", 8), ("support", "origin", 6),
    ("support", "context", 5), ("support", "logging", 5), ("support", "ansi", 2),
    ("support", "env", 2), ("support", "json", 2),
    ("builder", "(root)", 4), ("builder", "bootstrap", 2),
    ("web", "io", 4), ("web", "(root)", 4), ("web", "context", 3), ("web", "builder", 2),
    ("cloud", "(root)", 2), ("cloud", "context", 2), ("cloud", "json", 2),
    ("task", "context", 4), ("info", "ssl", 3), ("ssl", "io", 2),
]

# Cycles to highlight
cycles = [("(root)", "context"), ("context", "logging"), ("context", "diagnostics"), ("context", "cloud")]

ax.set_xlim(-0.05, 1.05)
ax.set_ylim(0.05, 1.0)
ax.set_aspect('equal')
ax.axis('off')

# Draw edges
for src, dst, w in deps:
    if src in positions and dst in positions:
        x1, y1 = positions[src]
        x2, y2 = positions[dst]
        # Check if part of a cycle
        is_cycle = (src, dst) in cycles or (dst, src) in cycles
        color = C_SECONDARY if is_cycle else '#CCC'
        alpha = 0.8 if is_cycle else 0.4
        lw = max(0.5, min(w / 8, 3))
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                     arrowprops=dict(arrowstyle='->', color=color, lw=lw, alpha=alpha))

# Draw nodes
for pkg, (x, y) in positions.items():
    size = pkg_sizes.get(pkg, 2)
    radius = max(0.02, min(0.05, size / 800))
    circle = plt.Circle((x, y), radius, color=C_PRIMARY, alpha=0.8, zorder=5)
    ax.add_patch(circle)

    fontsize = 8 if size < 10 else (9 if size < 30 else 10)
    label = pkg if pkg != "(root)" else "boot\n(racine)"
    ax.text(x, y - radius - 0.02, label, ha='center', va='top',
            fontsize=fontsize, fontweight='bold' if size > 20 else 'normal')
    ax.text(x, y, str(size), ha='center', va='center', fontsize=7,
            color='white', fontweight='bold', zorder=6)

ax.set_title("Graphe de dépendances inter-packages (top-level)\nLes flèches rouges indiquent les 4 cycles détectés",
             fontsize=14, fontweight='bold', pad=10)

# Légende
legend_items = [
    mlines.Line2D([], [], color=C_SECONDARY, linewidth=2, label='Dépendance cyclique'),
    mlines.Line2D([], [], color='#CCC', linewidth=1.5, label='Dépendance normale'),
    mlines.Line2D([], [], marker='o', color=C_PRIMARY, markersize=10, linestyle='None', label='Package (taille = nb fichiers)'),
]
ax.legend(handles=legend_items, loc='lower left', fontsize=9)

plt.tight_layout()
plt.savefig(os.path.join(OUT, "14_graphe_dependances.png"), dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 14_graphe_dependances.png")


# =================================================================
# Graphique 2 : Hiérarchie et profondeur des packages
# =================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7))

# Left: depth distribution
depths = {
    0: ["(root)"],
    1: ["admin", "ansi", "availability", "bootstrap", "builder", "cloud", "context",
        "convert", "diagnostics", "env", "info", "io", "json", "logging", "origin",
        "retry", "ssl", "support", "system", "task", "thread", "util", "validation", "web"],
    2: ["context/annotation", "context/config", "context/event", "context/logging",
        "context/metrics", "context/properties", "diagnostics/analyzer", "logging/java",
        "logging/log4j2", "logging/logback", "logging/structured", "ssl/jks", "ssl/pem",
        "validation/beanvalidation", "web/context", "web/error", "web/servlet"],
    3: ["context/metrics/buffering", "context/properties/bind", "context/properties/source",
        "web/context/reactive", "web/context/servlet", "web/servlet/support"],
    4: ["context/properties/bind/handler", "context/properties/bind/validation"],
}

depth_counts = {d: len(pkgs) for d, pkgs in depths.items()}
bars = ax1.bar(depth_counts.keys(), depth_counts.values(), color=C_PRIMARY, edgecolor='white')
for d, c in depth_counts.items():
    ax1.text(d, c + 0.3, str(c), ha='center', fontsize=11, fontweight='bold')

ax1.set_xlabel("Profondeur (niveaux sous org.springframework.boot)", fontsize=10)
ax1.set_ylabel("Nombre de packages", fontsize=10)
ax1.set_title("Distribution de la profondeur\ndes packages", fontsize=12, fontweight='bold')
ax1.set_xticks(range(5))
ax1.set_xticklabels(["Niveau 0\n(racine)", "Niveau 1", "Niveau 2", "Niveau 3", "Niveau 4"])

# Right: packages by size with depth coloring
all_pkgs_data = []
depth_colors = {0: C_SECONDARY, 1: C_PRIMARY, 2: C_ACCENT, 3: C_ORANGE, 4: C_PURPLE}

for d, pkgs in depths.items():
    for p in pkgs:
        # Get file count
        size = pkg_sizes.get(p.split('/')[0], 2)
        if '/' in p:
            size = 5  # approximate for sub-packages
        all_pkgs_data.append((p, size, d))

# Only top 20 by size
top_pkgs_sorted = [
    ("context (total)", 174, 1), ("logging (total)", 83, 1),
    ("(root)", 38, 0), ("web (total)", 39, 1), ("convert", 32, 1),
    ("ssl (total)", 24, 1), ("diagnostics (total)", 24, 1),
    ("env", 13, 1), ("json", 12, 1), ("origin", 10, 1),
    ("task", 9, 1), ("support", 9, 1), ("info", 8, 1), ("ansi", 8, 1),
    ("bootstrap", 7, 1), ("availability", 7, 1), ("validation", 6, 1),
    ("system", 6, 1), ("io", 5, 1), ("builder", 4, 1),
]

names_p = [p[0] for p in reversed(top_pkgs_sorted)]
sizes_p = [p[1] for p in reversed(top_pkgs_sorted)]
colors_p = [depth_colors[p[2]] for p in reversed(top_pkgs_sorted)]

ax2.barh(range(len(names_p)), sizes_p, color=colors_p, edgecolor='white', height=0.7)
ax2.set_yticks(range(len(names_p)))
ax2.set_yticklabels(names_p, fontsize=8)
ax2.set_xlabel("Nombre de fichiers", fontsize=10)
ax2.set_title("Taille des packages\n(fichiers .java)", fontsize=12, fontweight='bold')

for i, v in enumerate(sizes_p):
    ax2.text(v + 1, i, str(v), va='center', fontsize=8)

plt.tight_layout()
plt.savefig(os.path.join(OUT, "15_hierarchie_packages.png"), dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 15_hierarchie_packages.png")


# =================================================================
# Graphique 3 : Miroir src/test
# =================================================================
fig, ax = plt.subplots(figsize=(12, 7))

# Data
src_total = 47
test_total = 60
common = 46
src_only = 1    # thread
test_only = 14  # test-specific packages

categories = ["Packages\ncommuns\n(src ∩ test)", "Packages\nseulement\nen src", "Packages\nseulement\nen test"]
values = [common, src_only, test_only]
colors_bar = [C_ACCENT, C_SECONDARY, C_ORANGE]

bars = ax.bar(range(3), values, color=colors_bar, edgecolor='white', width=0.5)

for i, v in enumerate(values):
    ax.text(i, v + 0.5, str(v), ha='center', fontsize=14, fontweight='bold')

ax.set_xticks(range(3))
ax.set_xticklabels(categories, fontsize=10)
ax.set_ylabel("Nombre de packages", fontsize=11)
ax.set_title("Miroir src/test — La hiérarchie de test suit-elle celle du source ?",
             fontsize=13, fontweight='bold')

# Annotation
ax.annotate("97% des packages source\nont un équivalent en test",
            xy=(0, 46), xytext=(1.2, 40),
            fontsize=11, fontweight='bold', color=C_ACCENT,
            arrowprops=dict(arrowstyle='->', color=C_ACCENT, lw=1.5),
            bbox=dict(boxstyle='round,pad=0.4', facecolor='#E8F8E8', edgecolor=C_ACCENT))

ax.annotate("Seul 'thread' n'a pas\nde tests dédiés",
            xy=(1, 1), xytext=(1.6, 12),
            fontsize=9, color=C_SECONDARY,
            arrowprops=dict(arrowstyle='->', color=C_SECONDARY, lw=1),
            bbox=dict(boxstyle='round,pad=0.3', facecolor='#FCE4E4', edgecolor=C_SECONDARY))

ax.annotate("14 packages de test\nsupplémentaires\n(données de test, configs\nde test, scénarios de scan)",
            xy=(2, 14), xytext=(2.3, 25),
            fontsize=9, color=C_ORANGE,
            arrowprops=dict(arrowstyle='->', color=C_ORANGE, lw=1),
            bbox=dict(boxstyle='round,pad=0.3', facecolor='#FEF3E2', edgecolor=C_ORANGE))

ax.set_ylim(0, 55)
plt.tight_layout()
plt.savefig(os.path.join(OUT, "16_miroir_src_test.png"), dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 16_miroir_src_test.png")


# =================================================================
# Graphique 4 : Analyse sémantique des noms de packages
# =================================================================
fig, ax = plt.subplots(figsize=(14, 8))

semantic_groups = {
    "Cycle de vie\n& Bootstrap": {
        "pkgs": ["(root)", "bootstrap", "builder", "availability"],
        "color": "#E74C3C",
        "desc": "Démarrage, arrêt,\ncycle de vie de l'app"
    },
    "Configuration\n& Binding": {
        "pkgs": ["context", "context/config", "context/properties", "env", "convert"],
        "color": C_PRIMARY,
        "desc": "Chargement config,\nbinding de propriétés"
    },
    "Logging\n& Diagnostics": {
        "pkgs": ["logging", "diagnostics", "ansi"],
        "color": C_ORANGE,
        "desc": "Logging multi-framework,\nanalyse d'erreurs, couleurs"
    },
    "Web &\nServlet": {
        "pkgs": ["web", "web/servlet", "web/context"],
        "color": C_PURPLE,
        "desc": "Serveurs embarqués,\ncontexte web"
    },
    "Sécurité\n& I/O": {
        "pkgs": ["ssl", "io", "json"],
        "color": C_ACCENT,
        "desc": "SSL/TLS, ressources,\nparsing JSON"
    },
    "Utilitaires\n& Support": {
        "pkgs": ["util", "support", "origin", "info", "system"],
        "color": C_LIGHT,
        "desc": "Helpers, métadonnées,\ninfos système"
    },
    "Intégrations\n& Divers": {
        "pkgs": ["cloud", "retry", "admin", "task", "thread", "validation"],
        "color": C_YELLOW,
        "desc": "Cloud, retry, admin,\ntâches async, validation"
    }
}

y = 0
yticks = []
yticklabels = []
for group_name, info in semantic_groups.items():
    pkgs = info["pkgs"]
    color = info["color"]
    desc = info["desc"]

    for p in pkgs:
        size = pkg_sizes.get(p.split('/')[0], 3)
        ax.barh(y, size, color=color, edgecolor='white', height=0.6, alpha=0.85)
        ax.text(size + 1, y, p, va='center', fontsize=8, fontfamily='monospace')
        y += 1

    # Group label
    mid_y = y - len(pkgs)/2 - 0.5
    ax.text(-35, mid_y, group_name, ha='center', va='center', fontsize=9,
            fontweight='bold', color=color,
            bbox=dict(boxstyle='round,pad=0.4', facecolor='white', edgecolor=color, linewidth=1.5))

    y += 0.5  # spacing between groups

ax.set_xlabel("Nombre de fichiers", fontsize=10)
ax.set_title("Analyse sémantique — les noms de packages révèlent l'architecture",
             fontsize=13, fontweight='bold')
ax.set_yticks([])
ax.set_xlim(-55, 200)

# Annotation
ax.text(0.98, 0.02, "Pas de MVC, pas de DAO, pas de Repository →\nArchitecture en couches techniques,\npas en couches métier (normal pour un framework)",
        transform=ax.transAxes, fontsize=9, va='bottom', ha='right',
        bbox=dict(boxstyle='round,pad=0.5', facecolor='lightyellow', edgecolor='gray'))

plt.tight_layout()
plt.savefig(os.path.join(OUT, "17_semantique_packages.png"), dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 17_semantique_packages.png")


print("\n=== Tous les graphiques section 3.2 générés ===")
