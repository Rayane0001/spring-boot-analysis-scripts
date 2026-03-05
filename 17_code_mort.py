"""
Section 5.4 — Code mort
Graphiques : méthodes privées non appelées, classes sans tests associés
"""
import os, re
import matplotlib.pyplot as plt
from collections import Counter

SRC  = os.path.join(os.path.dirname(__file__), '../core/spring-boot/src/main/java/org/springframework/boot')
TEST = os.path.join(os.path.dirname(__file__), '../core/spring-boot/src/test/java/org/springframework/boot')
OUT  = os.path.join(os.path.dirname(__file__), 'graphiques')
os.makedirs(OUT, exist_ok=True)

# Build combined source text
all_content = {}
for root, dirs, files in os.walk(SRC):
    for f in files:
        if not f.endswith('.java'): continue
        all_content[f] = open(os.path.join(root, f)).read()

combined_src = '\n'.join(all_content.values())

# Find private methods and check if called anywhere
unused_private = []
used_private   = []

for f, content in all_content.items():
    priv_methods = re.findall(
        r'private\s+(?:static\s+)?(?:final\s+)?[\w<>\[\]]+\s+(\w+)\s*\([^)]*\)\s*(?:throws[^{]*)?\{',
        content)
    for m in priv_methods:
        if m in ('toString','equals','hashCode','clone','finalize','main'): continue
        # Count calls in ALL source files
        count = len(re.findall(r'\b' + re.escape(m) + r'\s*\(', combined_src))
        # count includes the definition itself; if ==1, it's only defined, never called
        if count <= 1:
            unused_private.append({'file': f, 'method': m})
        else:
            used_private.append(m)

# Classes without any test file
src_classes = set()
for root, dirs, files in os.walk(SRC):
    for f in files:
        if f.endswith('.java'):
            src_classes.add(f.replace('.java',''))

test_classes = set()
for root, dirs, files in os.walk(TEST):
    for f in files:
        if f.endswith('.java'):
            # Test file often named ClassTest or TestClass
            base = f.replace('.java','').replace('Tests','').replace('Test','')
            test_classes.add(base)
            test_classes.add(f.replace('.java',''))

untested = src_classes - test_classes
tested   = src_classes & test_classes

print(f"Private methods potentially unused: {len(unused_private)}")
for u in unused_private:
    print(f"  {u['file']}::{u['method']}")

print(f"\nSource classes: {len(src_classes)}")
print(f"Classes with test counterpart: {len(tested)}")
print(f"Classes without test: {len(untested)}")

# ── Graphique 1 : Méthodes privées potentiellement mortes ───────────────────
fig, axes = plt.subplots(1, 2, figsize=(13, 5))

# Pie: used vs unused private methods
total_priv = len(unused_private) + len(used_private)
axes[0].pie([len(used_private), len(unused_private)],
            labels=[f'Méthodes privées utilisées ({len(used_private)})',
                    f'Potentiellement mortes ({len(unused_private)})'],
            autopct='%1.1f%%', colors=['#C8E6C9','#FFCDD2'],
            startangle=90, wedgeprops={'edgecolor':'white'})
axes[0].set_title(f"Méthodes privées : utilisées vs mortes\n(total : {total_priv})",
                  fontsize=11, fontweight='bold')

# Bar: unused methods list (if <= 20, show names; else aggregate by file)
if len(unused_private) <= 20:
    names = [f"{u['file'].replace('.java','')}\n::{u['method']}" for u in unused_private]
    vals  = [1]*len(names)
else:
    file_counts = Counter(u['file'] for u in unused_private)
    top = file_counts.most_common(15)
    names = [x[0].replace('.java','') for x in top]
    vals  = [x[1] for x in top]

colors_u = ['#EF5350']*len(names)
bars = axes[1].barh(range(len(names)), vals, color=colors_u, alpha=0.8)
axes[1].set_yticks(range(len(names)))
axes[1].set_yticklabels(names, fontsize=8)
axes[1].set_xlabel("Méthodes mortes", fontsize=11)
axes[1].set_title("Méthodes privées non appelées", fontsize=11, fontweight='bold')
axes[1].spines['top'].set_visible(False)
axes[1].spines['right'].set_visible(False)

plt.tight_layout()
plt.savefig(f'{OUT}/48_code_mort.png', dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 48_code_mort.png")

# ── Graphique 2 : Classes source sans fichier test associé ──────────────────
fig, ax = plt.subplots(figsize=(9, 5))
ax.pie([len(tested), len(untested)],
       labels=[f'Classes avec test ({len(tested)})', f'Sans test associé ({len(untested)})'],
       autopct='%1.1f%%', colors=['#C8E6C9','#FFECB3'],
       startangle=90, wedgeprops={'edgecolor':'white'})
ax.set_title(f"Classes source avec/sans fichier test\n({len(src_classes)} classes au total)",
             fontsize=12, fontweight='bold')
plt.tight_layout()
plt.savefig(f'{OUT}/49_classes_sans_test.png', dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 49_classes_sans_test.png")

print("\n=== Tous les graphiques section 5.4 générés ===")
