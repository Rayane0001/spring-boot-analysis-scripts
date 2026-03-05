"""
Section 5.2 — Nombres magiques
Graphiques : distribution des magic numbers, catégories, top fichiers
"""
import os, re
import matplotlib.pyplot as plt
from collections import Counter

SRC = os.path.join(os.path.dirname(__file__), '../core/spring-boot/src/main/java/org/springframework/boot')
OUT = os.path.join(os.path.dirname(__file__), 'graphiques')
os.makedirs(OUT, exist_ok=True)

SKIP = {0, 1, -1, 2, 100, 1000}

magic = []

for root, dirs, files in os.walk(SRC):
    for f in files:
        if not f.endswith('.java'): continue
        content = open(os.path.join(root, f)).read()
        lines = content.splitlines()
        for i, line in enumerate(lines):
            s = line.strip()
            if (s.startswith('//') or s.startswith('*') or s.startswith('import')
                    or s.startswith('package') or 'static final' in line
                    or s.startswith('@')):
                continue
            for n in re.findall(r'(?<!["\w.\-])(-?\d+\.?\d*)(?![\w"])', line):
                try:
                    val = float(n)
                    if val in SKIP or abs(val) <= 1: continue
                    # Categorize
                    if val == 31:
                        cat = 'hashCode × 31'
                    elif val in {255,256,128,64,32,16,8}:
                        cat = 'Puissance 2 / octet'
                    elif 'order' in s.lower() or 'priority' in s.lower() or 'ORDER' in line:
                        cat = 'Priorité / ordre'
                    elif any(w in s.lower() for w in ['timeout','millis','second','minute']):
                        cat = 'Timeout / durée'
                    elif 'port' in s.lower():
                        cat = 'Port réseau'
                    elif val in {3,4,5,6,7,8,9,10,1024}:
                        cat = 'Index / taille tableau'
                    else:
                        cat = 'Autre'
                    magic.append({'file': f, 'line': i+1, 'val': n, 'cat': cat, 'ctx': s[:80]})
                except:
                    pass

print(f"Magic numbers: {len(magic)}")
cats = Counter(m['cat'] for m in magic)
files_count = Counter(m['file'] for m in magic)
print("Categories:", dict(cats))

# ── Graphique 1 : Catégories de nombres magiques ─────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(13, 5))

colors_cat = ['#B71C1C','#E65100','#F57F17','#1565C0','#388E3C','#6A1B9A','#37474F']
cat_items = cats.most_common()
c_labels = [x[0] for x in cat_items]
c_vals   = [x[1] for x in cat_items]
bars = axes[0].bar(c_labels, c_vals, color=colors_cat[:len(c_labels)], edgecolor='white')
for bar, v in zip(bars, c_vals):
    axes[0].text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.2,
                 str(v), ha='center', va='bottom', fontweight='bold', fontsize=10)
axes[0].set_xticklabels(c_labels, rotation=25, ha='right', fontsize=9)
axes[0].set_ylabel("Nombre d'occurrences", fontsize=11)
axes[0].set_title(f"Catégories de nombres magiques\n(total : {len(magic)})", fontsize=11, fontweight='bold')
axes[0].spines['top'].set_visible(False)
axes[0].spines['right'].set_visible(False)

# Top files with magic numbers
top_files = files_count.most_common(10)
fnames = [x[0].replace('.java','') for x in top_files]
fvals  = [x[1] for x in top_files]
colors_f = ['#B71C1C' if v >= 5 else '#FF9800' if v >= 3 else '#FFF9C4' for v in fvals]
bars2 = axes[1].barh(range(len(fnames)), fvals, color=colors_f)
axes[1].set_yticks(range(len(fnames)))
axes[1].set_yticklabels(fnames, fontsize=9)
for bar, v in zip(bars2, fvals):
    axes[1].text(bar.get_width()+0.1, bar.get_y()+bar.get_height()/2,
                 str(v), va='center', fontsize=9)
axes[1].set_xlabel("Nombre de magic numbers", fontsize=11)
axes[1].set_title("Top fichiers concernés", fontsize=11, fontweight='bold')
axes[1].spines['top'].set_visible(False)
axes[1].spines['right'].set_visible(False)

plt.tight_layout()
plt.savefig(f'{OUT}/46_magic_numbers.png', dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 46_magic_numbers.png")

print("\n=== Tous les graphiques section 5.2 générés ===")
