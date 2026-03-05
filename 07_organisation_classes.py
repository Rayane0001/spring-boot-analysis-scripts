"""
Section 3.4 — Organisation des classes
Graphiques : DIT, NOC, stabilité/couplage, hiérarchie dominante
"""
import os, re, statistics
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from collections import Counter

SRC = os.path.join(os.path.dirname(__file__), '../core/spring-boot/src/main/java/org/springframework/boot')
OUT = os.path.join(os.path.dirname(__file__), 'graphiques')
os.makedirs(OUT, exist_ok=True)

# ── Collecte ────────────────────────────────────────────────────────────────
classes_info = {}  # name -> {parent, file, interfaces}

for root, dirs, files in os.walk(SRC):
    for f in files:
        if not f.endswith('.java'): continue
        content = open(os.path.join(root, f)).read()
        m = re.search(
            r'\b(?:class|interface|enum|record)\s+(\w+)(?:\s*<[^{]*>)?\s*'
            r'(?:extends\s+([\w.]+)(?:<[^{>]*>)?)?\s*'
            r'(?:implements\s+([\w.,\s<>]+?))?(?:\s*\{|\s*$)',
            content)
        if m:
            cname = m.group(1)
            parent = m.group(2).split('.')[-1] if m.group(2) else None
            impl   = [i.strip().split('<')[0].split('.')[-1]
                      for i in m.group(3).split(',')] if m.group(3) else []
            classes_info[cname] = {'parent': parent, 'file': f, 'interfaces': impl}

all_names = set(classes_info)
children = {n: [] for n in all_names}
for cname, info in classes_info.items():
    if info['parent'] in all_names:
        children[info['parent']].append(cname)

def get_dit(name, visited=None):
    if visited is None: visited = set()
    if name in visited: return 0
    visited.add(name)
    parent = classes_info.get(name, {}).get('parent')
    if parent in all_names:
        return 1 + get_dit(parent, visited)
    return 1 if parent else 0  # 1 if extends external class

dit = {n: get_dit(n) for n in all_names}
noc = {n: len(children[n]) for n in all_names}

# Parent type classification (for hierarchy chart)
parent_types = Counter()
for cname, info in classes_info.items():
    p = info['parent']
    if not p: parent_types['Aucune hiérarchie (leaf)'] += 1
    elif 'Exception' in p or 'Error' in p: parent_types['Exception / Error'] += 1
    elif 'Event' in p: parent_types['Event'] += 1
    elif p.startswith('Abstract') or 'Abstract' in p: parent_types['Classe abstraite'] += 1
    else: parent_types['Autre classe concrète'] += 1

# Coupling data
file_class = {}
for root, dirs, files in os.walk(SRC):
    for f in files:
        if not f.endswith('.java'): continue
        content = open(os.path.join(root, f)).read()
        m = re.search(r'\b(?:class|interface|enum|record)\s+(\w+)', content)
        if m: file_class[f] = m.group(1)

file_imports = {}
for root, dirs, files in os.walk(SRC):
    for f in files:
        if not f.endswith('.java'): continue
        content = open(os.path.join(root, f)).read()
        simple = set()
        for cls in all_names:
            if cls != file_class.get(f) and re.search(r'\b' + cls + r'\b', content):
                simple.add(cls)
        file_imports[f] = simple

ca = {f: 0 for f in file_class}
ce = {}
for f, imports in file_imports.items():
    my = file_class.get(f)
    ce[f] = len(imports - {my})
    for of, oc in file_class.items():
        if of != f and oc in imports:
            ca[of] = ca.get(of, 0) + 1

instability = {}
for f in file_class:
    tot = ca.get(f,0) + ce.get(f,0)
    instability[f] = ce.get(f,0) / tot if tot > 0 else 0.5

# ── Graphique 1 : Distribution DIT ─────────────────────────────────────────
fig, ax = plt.subplots(figsize=(8, 5))
dit_values = list(dit.values())
dit_counts = Counter(dit_values)
bars = ax.bar(dit_counts.keys(), dit_counts.values(),
              color=['#2196F3','#4CAF50','#FF9800','#F44336'][:len(dit_counts)],
              edgecolor='white', linewidth=0.5)
for bar in bars:
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 3,
            str(int(bar.get_height())), ha='center', va='bottom', fontsize=10, fontweight='bold')
ax.set_xlabel("Profondeur DIT", fontsize=12)
ax.set_ylabel("Nombre de classes", fontsize=12)
ax.set_title("Distribution de la profondeur d'héritage (DIT)", fontsize=13, fontweight='bold')
ax.set_xticks(list(dit_counts.keys()))
ax.set_xticklabels([f"DIT={k}" for k in dit_counts.keys()])
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
plt.tight_layout()
plt.savefig(f'{OUT}/22_distribution_dit.png', dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 22_distribution_dit.png")

# ── Graphique 2 : Types de hiérarchie (parent type) ────────────────────────
fig, ax = plt.subplots(figsize=(8, 5))
labels = list(parent_types.keys())
values = list(parent_types.values())
colors = ['#90CAF9','#A5D6A7','#FFCC80','#EF9A9A','#CE93D8']
wedges, texts, autotexts = ax.pie(values, labels=None, autopct='%1.1f%%',
                                   colors=colors[:len(labels)],
                                   startangle=140, pctdistance=0.75)
for at in autotexts:
    at.set_fontsize(10)
ax.legend(wedges, [f"{l} ({v})" for l, v in zip(labels, values)],
          loc='lower left', bbox_to_anchor=(-0.1, -0.15), fontsize=9)
ax.set_title("Types de parent dans la hiérarchie des classes", fontsize=13, fontweight='bold')
plt.tight_layout()
plt.savefig(f'{OUT}/23_types_hierarchie.png', dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 23_types_hierarchie.png")

# ── Graphique 3 : Stabilité des classes (Ce vs Ca) ─────────────────────────
fig, ax = plt.subplots(figsize=(9, 6))
ca_vals = [ca.get(f, 0) for f in file_class]
ce_vals = [ce.get(f, 0) for f in file_class]
inst_vals = [instability.get(f, 0.5) for f in file_class]

sc = ax.scatter(ce_vals, ca_vals, c=inst_vals, cmap='RdYlGn_r',
                alpha=0.6, s=40, edgecolors='none')
plt.colorbar(sc, ax=ax, label='Instabilité (0=stable, 1=instable)')

# Annotate extremes
labeled = set()
for f in file_class:
    cname = file_class[f]
    ca_v = ca.get(f, 0)
    ce_v = ce.get(f, 0)
    inst = instability.get(f, 0.5)
    if (ca_v > 30 or ce_v > 30) and cname not in labeled:
        ax.annotate(cname, (ce_v, ca_v), fontsize=7, alpha=0.8,
                    xytext=(5, 5), textcoords='offset points')
        labeled.add(cname)

ax.set_xlabel("Couplage efférent Ce (dépendances sortantes)", fontsize=11)
ax.set_ylabel("Couplage afférent Ca (dépendances entrantes)", fontsize=11)
ax.set_title("Stabilité des classes (couplage Ca vs Ce)", fontsize=13, fontweight='bold')
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
plt.tight_layout()
plt.savefig(f'{OUT}/24_stabilite_couplage.png', dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 24_stabilite_couplage.png")

# ── Graphique 4 : Top hiérarchies (abstract parents + children count) ───────
fig, ax = plt.subplots(figsize=(9, 6))
# Show classes that have children (NOC > 0)
top_parents = [(n, noc[n]) for n in all_names if noc[n] > 0]
top_parents.sort(key=lambda x: -x[1])
names_p = [x[0] for x in top_parents[:20]]
noc_p   = [x[1] for x in top_parents[:20]]

colors = ['#1565C0' if noc[n] >= 3 else '#42A5F5' for n in names_p]
bars = ax.barh(range(len(names_p)), noc_p, color=colors)
ax.set_yticks(range(len(names_p)))
ax.set_yticklabels(names_p, fontsize=9)
ax.set_xlabel("Nombre de sous-classes directes (NOC)", fontsize=11)
ax.set_title("Classes avec des sous-classes (NOC ≥ 1)", fontsize=13, fontweight='bold')
for bar in bars:
    ax.text(bar.get_width() + 0.05, bar.get_y() + bar.get_height()/2,
            str(int(bar.get_width())), va='center', fontsize=9)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
plt.tight_layout()
plt.savefig(f'{OUT}/25_noc_hierarchy.png', dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 25_noc_hierarchy.png")

print("\n=== Tous les graphiques section 3.4 générés ===")
