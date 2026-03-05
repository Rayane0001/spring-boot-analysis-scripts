"""
Section 4.3 — Dépréciation
Graphiques : éléments dépréciés, appelants du code déprécié
"""
import os, re
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

SRC = os.path.join(os.path.dirname(__file__), '../core/spring-boot/src/main/java/org/springframework/boot')
OUT = os.path.join(os.path.dirname(__file__), 'graphiques')
os.makedirs(OUT, exist_ok=True)

# ── Collecte ────────────────────────────────────────────────────────────────
deprecated_classes  = []
deprecated_methods  = []
callers_of_depr     = []  # non-deprecated files that reference deprecated elements

depr_element_names = set()  # simple names of deprecated elements

for root, dirs, files in os.walk(SRC):
    for f in files:
        if not f.endswith('.java'): continue
        path = os.path.join(root, f)
        content = open(path).read()
        lines = content.splitlines()

        i = 0
        while i < len(lines):
            s = lines[i].strip()
            if '@Deprecated' in s:
                window = '\n'.join(lines[i:min(i+6,len(lines))])
                if re.search(r'\b(?:class|interface|enum|record)\b', window):
                    m = re.search(r'\b(?:class|interface|enum|record)\s+(\w+)', window)
                    if m:
                        deprecated_classes.append({'file': f, 'name': m.group(1), 'line': i+1})
                        depr_element_names.add(m.group(1))
                else:
                    for j in range(i+1, min(i+5,len(lines))):
                        sig = lines[j].strip()
                        if sig and not sig.startswith('@') and not sig.startswith('//') and not sig.startswith('*'):
                            mname = re.search(r'\s(\w+)\s*\(', sig)
                            if mname:
                                deprecated_methods.append({'file': f, 'method': mname.group(1), 'line': j+1})
                                depr_element_names.add(mname.group(1))
                            break
            i += 1

# Find callers from non-deprecated files
for root, dirs, files in os.walk(SRC):
    for f in files:
        if not f.endswith('.java'): continue
        path = os.path.join(root, f)
        content = open(path).read()
        if '@Deprecated' in content: continue  # skip deprecated files

        for name in depr_element_names:
            if re.search(r'\b' + name + r'\b', content):
                callers_of_depr.append({'file': f, 'uses': name})
                break

# ── Graphique 1 : Vue d'ensemble ─────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(9, 5))

categories = ['Classes\ndépréciées', 'Méthodes\ndépréciées', 'Fichiers non-dépr.\nqui les utilisent']
values     = [len(deprecated_classes), len(deprecated_methods), len(callers_of_depr)]
colors     = ['#B71C1C', '#EF5350', '#FF8A65']

bars = ax.bar(categories, values, color=colors, edgecolor='white', width=0.5)
for bar, val in zip(bars, values):
    ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.05,
            str(val), ha='center', va='bottom', fontsize=13, fontweight='bold')

ax.set_ylabel("Nombre", fontsize=12)
ax.set_title("État du code déprécié dans core/spring-boot", fontsize=13, fontweight='bold')
ax.set_ylim(0, max(values) + 3)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)

# Annotation
ax.text(0.98, 0.95,
        f"Seul 1 élément déprécié :\nEnvironmentPostProcessor\n(since 4.0.0, forRemoval=true)",
        transform=ax.transAxes, ha='right', va='top', fontsize=9,
        bbox=dict(boxstyle='round', facecolor='#FFEBEE', alpha=0.9))

plt.tight_layout()
plt.savefig(f'{OUT}/33_depreciation_overview.png', dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 33_depreciation_overview.png")

# ── Graphique 2 : Appelants de EnvironmentPostProcessor ─────────────────────
caller_files = [c['file'].replace('.java','') for c in callers_of_depr]

fig, ax = plt.subplots(figsize=(10, 5))

# Show caller list as horizontal bar (count = 1 per file)
caller_counts = {}
for f in caller_files:
    caller_counts[f] = caller_counts.get(f, 0) + 1

# Sort by name
items = sorted(caller_counts.items())
names = [i[0] for i in items]
vals  = [i[1] for i in items]

y = range(len(names))
bars = ax.barh(list(y), vals, color='#EF5350', alpha=0.8)
ax.set_yticks(list(y))
ax.set_yticklabels(names, fontsize=9)
ax.set_xlabel("Nombre de références", fontsize=11)
ax.set_title("Fichiers non-dépréciés référençant EnvironmentPostProcessor\n(interface dépréciée since 4.0.0)", fontsize=12, fontweight='bold')
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
plt.tight_layout()
plt.savefig(f'{OUT}/34_appelants_deprecie.png', dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 34_appelants_deprecie.png")

print("\n=== Tous les graphiques section 4.3 générés ===")
