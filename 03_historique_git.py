"""
Section 2.1 - Historique du logiciel (analyse Git)
Génère 4 graphiques :
  1. Activité du projet par année (barres) + tendance
  2. Activité mensuelle sur les 3 dernières années (courbe)
  3. Concentration des contributeurs (top 5 vs reste, empilé par année)
  4. Branches et stratégie de versioning (schéma)
"""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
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
# Graphique 1 : Commits par année (projet entier)
# =================================================================
fig, ax = plt.subplots(figsize=(14, 6))

years = [2013, 2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025]
commits = [1128, 2728, 2863, 3450, 4493, 5293, 4482, 5735, 5191, 5543, 5865, 5443, 6915]

bars = ax.bar(years, commits, color=C_PRIMARY, edgecolor='white', width=0.7)

# Tendance
z = np.polyfit(years, commits, 1)
p = np.poly1d(z)
ax.plot(years, p(years), '--', color=C_SECONDARY, linewidth=2, label=f'Tendance (+{z[0]:.0f} commits/an)')

# Annotations
for y, c in zip(years, commits):
    ax.text(y, c + 100, f'{c:,}'.replace(',', ' '), ha='center', fontsize=8, fontweight='bold')

ax.set_xlabel("Année", fontsize=11)
ax.set_ylabel("Nombre de commits", fontsize=11)
ax.set_title("Activité du projet Spring Boot par année (2013-2025)",
             fontsize=14, fontweight='bold')
ax.legend(fontsize=10)
ax.set_xticks(years)
ax.set_xlim(2012.3, 2025.7)
ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda x, _: f'{int(x):,}'.replace(',', ' ')))

plt.tight_layout()
plt.savefig(os.path.join(OUT, "07_commits_par_annee.png"), dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 07_commits_par_annee.png")


# =================================================================
# Graphique 2 : Activité mensuelle 2023-2026
# =================================================================
fig, ax = plt.subplots(figsize=(16, 5))

monthly_data = {
    "2023-01": 331, "2023-02": 350, "2023-03": 394, "2023-04": 436,
    "2023-05": 599, "2023-06": 550, "2023-07": 562, "2023-08": 610,
    "2023-09": 649, "2023-10": 683, "2023-11": 476, "2023-12": 225,
    "2024-01": 456, "2024-02": 463, "2024-03": 397, "2024-04": 522,
    "2024-05": 427, "2024-06": 376, "2024-07": 453, "2024-08": 482,
    "2024-09": 538, "2024-10": 613, "2024-11": 420, "2024-12": 296,
    "2025-01": 483, "2025-02": 615, "2025-03": 592, "2025-04": 546,
    "2025-05": 656, "2025-06": 628, "2025-07": 518, "2025-08": 663,
    "2025-09": 516, "2025-10": 872, "2025-11": 504, "2025-12": 322,
    "2026-01": 433, "2026-02": 303,
}

months = list(monthly_data.keys())
values = list(monthly_data.values())

ax.fill_between(range(len(months)), values, alpha=0.3, color=C_PRIMARY)
ax.plot(range(len(months)), values, color=C_PRIMARY, linewidth=2, marker='o', markersize=3)

# Moyenne glissante 3 mois
rolling = [sum(values[max(0,i-2):i+1])/min(3, i+1) for i in range(len(values))]
ax.plot(range(len(months)), rolling, color=C_SECONDARY, linewidth=2, linestyle='--',
        label='Moyenne glissante (3 mois)')

# Annotations décembre (creux)
for i, m in enumerate(months):
    if m.endswith("-12"):
        ax.annotate("déc.", xy=(i, values[i]), fontsize=8, color='gray',
                     ha='center', va='bottom')

ax.set_xticks(range(0, len(months), 3))
ax.set_xticklabels([months[i] for i in range(0, len(months), 3)], rotation=45, fontsize=8)
ax.set_ylabel("Commits / mois", fontsize=10)
ax.set_title("Activité mensuelle du projet (2023 — fév. 2026)",
             fontsize=13, fontweight='bold')
ax.legend(fontsize=9)
ax.set_ylim(0, 950)

plt.tight_layout()
plt.savefig(os.path.join(OUT, "08_activite_mensuelle.png"), dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 08_activite_mensuelle.png")


# =================================================================
# Graphique 3 : Concentration — Top 4 contributeurs vs reste
# =================================================================
fig, ax = plt.subplots(figsize=(14, 7))

yearly_contrib = {
    2016: {"Andy Wilkinson": 1250, "Stephane Nicoll": 1072, "Phillip Webb": 609, "Moritz Halbritter": 0, "Autres": 519},
    2017: {"Andy Wilkinson": 1709, "Stephane Nicoll": 1498, "Phillip Webb": 482, "Moritz Halbritter": 0, "Autres": 804},
    2018: {"Andy Wilkinson": 1799, "Stephane Nicoll": 1658, "Phillip Webb": 624, "Moritz Halbritter": 0, "Autres": 1212},
    2019: {"Andy Wilkinson": 1434, "Stephane Nicoll": 1505, "Phillip Webb": 511, "Moritz Halbritter": 0, "Autres": 1032},
    2020: {"Andy Wilkinson": 1809, "Stephane Nicoll": 2104, "Phillip Webb": 689, "Moritz Halbritter": 0, "Autres": 1133},
    2021: {"Andy Wilkinson": 1695, "Stephane Nicoll": 2220, "Phillip Webb": 526, "Moritz Halbritter": 0, "Autres": 750},
    2022: {"Andy Wilkinson": 1917, "Stephane Nicoll": 2064, "Phillip Webb": 572, "Moritz Halbritter": 273, "Autres": 717},
    2023: {"Andy Wilkinson": 2682, "Stephane Nicoll": 1045, "Phillip Webb": 647, "Moritz Halbritter": 765, "Autres": 726},
    2024: {"Andy Wilkinson": 2461, "Stephane Nicoll": 938, "Phillip Webb": 763, "Moritz Halbritter": 644, "Autres": 637},
    2025: {"Andy Wilkinson": 1518, "Stephane Nicoll": 2927, "Phillip Webb": 975, "Moritz Halbritter": 1016, "Autres": 479},
}

yrs = sorted(yearly_contrib.keys())
contribs = ["Andy Wilkinson", "Stephane Nicoll", "Phillip Webb", "Moritz Halbritter", "Autres"]
colors = [C_PRIMARY, C_SECONDARY, C_ACCENT, C_ORANGE, C_LIGHT]

bottoms = np.zeros(len(yrs))
for name, color in zip(contribs, colors):
    vals = [yearly_contrib[y][name] for y in yrs]
    ax.bar(yrs, vals, bottom=bottoms, label=name, color=color, edgecolor='white', width=0.7)
    bottoms += np.array(vals)

# Pourcentage top4 annoté
for i, y in enumerate(yrs):
    total = sum(yearly_contrib[y].values())
    top4 = total - yearly_contrib[y]["Autres"]
    pct = top4 * 100 // total
    ax.text(y, total + 80, f"{pct}%", ha='center', fontsize=9, fontweight='bold', color='#333')

ax.set_xlabel("Année", fontsize=11)
ax.set_ylabel("Nombre de commits", fontsize=11)
ax.set_title("Concentration des contributions — Top 4 contributeurs vs reste\n(% = part du top 4 dans le total annuel)",
             fontsize=13, fontweight='bold')
ax.legend(loc='upper left', fontsize=9)
ax.set_xticks(yrs)
ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda x, _: f'{int(x):,}'.replace(',', ' ')))

plt.tight_layout()
plt.savefig(os.path.join(OUT, "09_concentration_contributeurs.png"), dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 09_concentration_contributeurs.png")


# =================================================================
# Graphique 4 : Branches — stratégie de maintenance
# =================================================================
fig, ax = plt.subplots(figsize=(14, 6))

branches = [
    ("1.0.x", 2014, 2015, False),
    ("1.5.x", 2016, 2019, False),
    ("2.0.x", 2018, 2019, False),
    ("2.7.x", 2021, 2023, False),
    ("3.0.x", 2022, 2023, False),
    ("3.2.x", 2023, 2024, False),
    ("3.3.x", 2024, 2025, False),
    ("3.4.x", 2024, 2025.95, True),
    ("3.5.x", 2025, 2026.15, True),
    ("4.0.x", 2025, 2026.15, True),
    ("main",  2013, 2026.15, True),
]

colors_br = []
for _, _, _, active in branches:
    colors_br.append(C_ACCENT if active else C_LIGHT)

for i, (name, start, end, active) in enumerate(branches):
    ax.barh(i, end - start, left=start, height=0.5,
            color=C_ACCENT if active else C_LIGHT,
            edgecolor='white', linewidth=1)
    if active:
        ax.plot(end, i, '>', color=C_ACCENT, markersize=8)

ax.set_yticks(range(len(branches)))
ax.set_yticklabels([b[0] for b in branches], fontsize=10, fontfamily='monospace')
ax.invert_yaxis()
ax.set_xlabel("Année", fontsize=11)
ax.set_title("Stratégie de branches — Spring Boot (sélection)",
             fontsize=14, fontweight='bold')
ax.axvline(x=2026.15, color='gray', linestyle=':', alpha=0.5)
ax.text(2026.15, -0.6, "Aujourd'hui\n(fév. 2026)", ha='center', fontsize=8, color='gray')

from matplotlib.patches import Patch
legend_el = [Patch(color=C_ACCENT, label='Branche active'),
             Patch(color=C_LIGHT, label='Branche archivée (maintenance terminée)')]
ax.legend(handles=legend_el, loc='upper left', fontsize=9)

ax.set_xlim(2013, 2027)
plt.tight_layout()
plt.savefig(os.path.join(OUT, "10_branches.png"), dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 10_branches.png")


print("\n=== Tous les graphiques section 2.1 générés ===")
