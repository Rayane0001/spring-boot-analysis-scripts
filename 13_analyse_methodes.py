"""
Section 4.6 — Analyse des méthodes
Graphiques : complexité cyclomatique, LOC/méthode, arguments, méthodes à risque
"""
import os, re, statistics
import matplotlib.pyplot as plt
import numpy as np
from collections import Counter, defaultdict

SRC = os.path.join(os.path.dirname(__file__), '../core/spring-boot/src/main/java/org/springframework/boot')
OUT = os.path.join(os.path.dirname(__file__), 'graphiques')
os.makedirs(OUT, exist_ok=True)

DECISION_PAT = re.compile(r'\b(?:if|else\s+if|for|while|do\b|switch|catch|case\s+\w)\b|&&|\|\||\?(?!:)')

# ── Collecte ────────────────────────────────────────────────────────────────
METHOD_PAT = re.compile(
    r'(?:(?:public|protected|private|static|final|synchronized|abstract|native|default)\s+)+'
    r'(?!(?:class|interface|enum|record)\b)'
    r'([\w<>\[\],\s]+?)\s+(\w+)\s*\(([^)]*)\)\s*(?:throws\s+[\w,\s]+)?\s*\{',
    re.MULTILINE
)

all_methods = []  # list of dicts

for root, dirs, files in os.walk(SRC):
    for f in files:
        if not f.endswith('.java'): continue
        path = os.path.join(root, f)
        content = open(path).read()

        for m in METHOD_PAT.finditer(content):
            ret_type = m.group(1).strip()
            mname    = m.group(2)
            args_str = m.group(3).strip()

            # Extract body
            try:
                brace_start = content.index('{', m.start())
            except ValueError:
                continue
            depth = 0
            i = brace_start
            while i < len(content) and i < brace_start + 5000:
                if content[i] == '{': depth += 1
                elif content[i] == '}':
                    depth -= 1
                    if depth == 0: break
                i += 1
            body = content[brace_start:i+1]

            # Cyclomatic complexity
            cc = 1 + len(DECISION_PAT.findall(body))

            # LOC in method
            body_lines = [l for l in body.splitlines()
                          if l.strip() and not l.strip().startswith('//')
                          and not l.strip().startswith('*')]
            loc = len(body_lines)

            # Args
            n_args = 0 if not args_str else len(args_str.split(','))

            # Javadoc before this method?
            pre = content[max(0, m.start()-300):m.start()]
            has_javadoc = '/**' in pre and '*/' in pre

            # Modifies state AND returns non-void?
            modifies = ('this.' in body or re.search(r'\b\w+ =\s*', body))
            returns_info = ret_type not in ('void', 'Void', '') and not ret_type.startswith('@')

            # Returns error code?
            returns_error_code = bool(re.search(r'\breturn\s+(?:-1|0|1|false|null|Optional\.empty)\b', body))

            all_methods.append({
                'file': f, 'name': mname, 'cc': cc, 'loc': loc,
                'n_args': n_args, 'has_javadoc': has_javadoc,
                'modifies_and_returns': bool(modifies and returns_info),
                'returns_error': returns_error_code,
                'ret_type': ret_type
            })

cc_list   = [m['cc']     for m in all_methods]
loc_list  = [m['loc']    for m in all_methods]
args_list = [m['n_args'] for m in all_methods]

print(f"Méthodes analysées : {len(all_methods)}")
print(f"CC  : min={min(cc_list)}, max={max(cc_list)}, moy={statistics.mean(cc_list):.2f}, méd={statistics.median(cc_list)}")
print(f"LOC : min={min(loc_list)}, max={max(loc_list)}, moy={statistics.mean(loc_list):.2f}, méd={statistics.median(loc_list)}")
print(f"Args: min={min(args_list)}, max={max(args_list)}, moy={statistics.mean(args_list):.2f}, méd={statistics.median(args_list)}")
print(f"CC > 10 : {sum(1 for c in cc_list if c>10)}")
print(f"CC > 20 : {sum(1 for c in cc_list if c>20)}")
print(f"Args >= 5: {sum(1 for a in args_list if a>=5)}")
print(f"Modifie ET retourne : {sum(1 for m in all_methods if m['modifies_and_returns'])}")
print(f"Retourne code erreur : {sum(1 for m in all_methods if m['returns_error'])}")

# ── Graphique 1 : Distribution CC + LOC ─────────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(13, 5))

cc_bins = [1,2,3,4,5,6,8,10,15,20,30]
axes[0].hist(cc_list, bins=cc_bins, color='#1565C0', edgecolor='white', alpha=0.85)
axes[0].axvline(10, color='#FF9800', linestyle='--', label='Seuil modéré (10)')
axes[0].axvline(20, color='#B71C1C', linestyle='--', label='Seuil critique (20)')
for x, label in [(10,'modéré'),(20,'critique')]:
    n = sum(1 for c in cc_list if c >= x)
    axes[0].annotate(f'{n} méthodes\n(CC≥{x})',
                     xy=(x, axes[0].get_ylim()[1] * 0.5 if axes[0].get_ylim()[1] else 100),
                     xytext=(x+2, 200), fontsize=8, color='#B71C1C' if x==20 else '#E65100',
                     arrowprops=dict(arrowstyle='->', color='gray'))
axes[0].set_xlabel("Complexité cyclomatique (CC)", fontsize=11)
axes[0].set_ylabel("Nombre de méthodes", fontsize=11)
axes[0].set_title(f"Distribution de la CC\n(moy={statistics.mean(cc_list):.1f}, méd={statistics.median(cc_list):.0f})",
                  fontsize=11, fontweight='bold')
axes[0].legend(fontsize=9)
axes[0].spines['top'].set_visible(False)
axes[0].spines['right'].set_visible(False)

axes[1].hist(loc_list, bins=30, color='#388E3C', edgecolor='white', alpha=0.85)
axes[1].axvline(20, color='#FF9800', linestyle='--', label='Seuil long (20 LOC)')
axes[1].axvline(50, color='#B71C1C', linestyle='--', label='Seuil très long (50 LOC)')
axes[1].set_xlabel("LOC par méthode", fontsize=11)
axes[1].set_ylabel("Nombre de méthodes", fontsize=11)
axes[1].set_title(f"Distribution LOC/méthode\n(moy={statistics.mean(loc_list):.1f}, méd={statistics.median(loc_list):.0f})",
                  fontsize=11, fontweight='bold')
axes[1].legend(fontsize=9)
axes[1].spines['top'].set_visible(False)
axes[1].spines['right'].set_visible(False)

plt.suptitle("Complexité et taille des méthodes", fontsize=13, fontweight='bold')
plt.tight_layout()
plt.savefig(f'{OUT}/40_cc_loc_methodes.png', dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 40_cc_loc_methodes.png")

# ── Graphique 2 : Distribution des arguments ────────────────────────────────
fig, ax = plt.subplots(figsize=(9, 5))
args_counter = Counter(args_list)
xs = sorted(args_counter.keys())
colors_a = ['#1B5E20' if x <= 2 else '#FF9800' if x <= 4 else '#B71C1C' for x in xs]
bars = ax.bar(xs, [args_counter[x] for x in xs], color=colors_a, edgecolor='white')
for bar, x in zip(bars, xs):
    v = args_counter[x]
    ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+5,
            f'{v}', ha='center', va='bottom', fontsize=9, fontweight='bold')
ax.set_xlabel("Nombre d'arguments", fontsize=12)
ax.set_ylabel("Nombre de méthodes", fontsize=12)
ax.set_title(f"Distribution du nombre d'arguments par méthode\n(moy={statistics.mean(args_list):.1f}, max={max(args_list)})",
             fontsize=13, fontweight='bold')
ax.set_xticks(xs)

import matplotlib.patches as mpatches
p1 = mpatches.Patch(color='#1B5E20', label='≤ 2 args (bon)')
p2 = mpatches.Patch(color='#FF9800', label='3-4 args (acceptable)')
p3 = mpatches.Patch(color='#B71C1C', label='≥ 5 args (smell)')
ax.legend(handles=[p1,p2,p3], fontsize=9)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
plt.tight_layout()
plt.savefig(f'{OUT}/41_arguments_methodes.png', dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 41_arguments_methodes.png")

# ── Graphique 3 : CC vs commentaires ────────────────────────────────────────
fig, ax = plt.subplots(figsize=(9, 6))
# Group by CC bracket
brackets = {1: [], 2: [], '3-5': [], '6-10': [], '>10': []}
for m in all_methods:
    cc = m['cc']
    if   cc == 1:   brackets[1].append(m['has_javadoc'])
    elif cc == 2:   brackets[2].append(m['has_javadoc'])
    elif cc <= 5:   brackets['3-5'].append(m['has_javadoc'])
    elif cc <= 10:  brackets['6-10'].append(m['has_javadoc'])
    else:           brackets['>10'].append(m['has_javadoc'])

brk_labels = [str(k) for k in brackets.keys()]
pct_doc = [sum(v)/max(len(v),1)*100 for v in brackets.values()]
count   = [len(v) for v in brackets.values()]

ax2 = ax.twinx()
ax.bar(brk_labels, pct_doc, color='#1565C0', alpha=0.7, label='% avec Javadoc')
ax2.plot(brk_labels, count, 'o--', color='#FF9800', label='Nb méthodes', linewidth=2)

ax.set_xlabel("Plage de complexité cyclomatique", fontsize=12)
ax.set_ylabel("% méthodes avec Javadoc", fontsize=12, color='#1565C0')
ax2.set_ylabel("Nombre de méthodes", fontsize=12, color='#FF9800')
ax.set_title("Javadoc selon la complexité cyclomatique", fontsize=13, fontweight='bold')
lines1, labels1 = ax.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax.legend(lines1+lines2, labels1+labels2, fontsize=9, loc='upper right')
ax.spines['top'].set_visible(False)
plt.tight_layout()
plt.savefig(f'{OUT}/42_cc_vs_javadoc.png', dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 42_cc_vs_javadoc.png")

# ── Graphique 4 : Méthodes à risque ─────────────────────────────────────────
fig, ax = plt.subplots(figsize=(9, 5))
risk_labels = [
    'CC ≥ 10\n(complexes)',
    'LOC ≥ 20\n(longues)',
    '≥ 5 args\n(trop d\'args)',
    'Modifie état\n+ retourne info',
    'Retourne\ncode erreur'
]
risk_vals = [
    sum(1 for m in all_methods if m['cc'] >= 10),
    sum(1 for m in all_methods if m['loc'] >= 20),
    sum(1 for m in all_methods if m['n_args'] >= 5),
    sum(1 for m in all_methods if m['modifies_and_returns']),
    sum(1 for m in all_methods if m['returns_error'])
]
risk_colors = ['#B71C1C','#E65100','#F57F17','#827717','#4A148C']
bars = ax.bar(risk_labels, risk_vals, color=risk_colors, edgecolor='white')
for bar, v in zip(bars, risk_vals):
    pct = v / len(all_methods) * 100
    ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+1,
            f'{v}\n({pct:.1f}%)', ha='center', va='bottom', fontsize=9, fontweight='bold')
ax.set_ylabel("Nombre de méthodes", fontsize=12)
ax.set_title(f"Méthodes présentant des code smells\n(total : {len(all_methods)} méthodes analysées)",
             fontsize=13, fontweight='bold')
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
plt.tight_layout()
plt.savefig(f'{OUT}/43_methodes_risque.png', dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 43_methodes_risque.png")

print("\n=== Tous les graphiques section 4.6 générés ===")
