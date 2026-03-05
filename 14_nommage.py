"""
Section 5.1 — Règles de nommage
Graphiques : qualité globale des noms, catégories de problèmes, longueur des noms
"""
import os, re, statistics
import matplotlib.pyplot as plt
from collections import Counter

SRC = os.path.join(os.path.dirname(__file__), '../core/spring-boot/src/main/java/org/springframework/boot')
OUT = os.path.join(os.path.dirname(__file__), 'graphiques')
os.makedirs(OUT, exist_ok=True)

NON_DESC = {'data','temp','tmp','obj','val','result','res','ret','flag',
            'info','item','elem','buf','num'}
ABBREV_BAD = {'cfg','mgr','svc','hlpr','proc','idx','cnt','sz','ptr','dlg'}

all_class_names = []
all_method_names = []
all_field_names  = []
issues_by_cat = Counter()

for root, dirs, files in os.walk(SRC):
    for f in files:
        if not f.endswith('.java'): continue
        content = open(os.path.join(root, f)).read()

        # Class names
        for m in re.finditer(r'\b(?:class|interface|enum|record)\s+(\w+)', content):
            all_class_names.append(m.group(1))

        # Method names
        for m in re.finditer(r'(?:public|protected|private)\s+\w[\w<>]*\s+(\w+)\s*\(', content):
            n = m.group(1)
            if n in ('if','while','for','switch','new','return'): continue
            all_method_names.append(n)
            parts = re.findall(r'[a-z]+|[A-Z][a-z]+', n)
            for p in parts:
                if p.lower() in ABBREV_BAD:
                    issues_by_cat['Abréviation suspecte'] += 1

        # Field names
        for m in re.finditer(r'(?:private|protected|public)\s+(?:final\s+)?[\w<>\[\]]+\s+(\w+)\s*[;=]', content):
            n = m.group(1)
            all_field_names.append(n)
            if len(n) == 1 and n not in ('i','j','k','e','x','y','n'):
                issues_by_cat['Nom trop court (1 char)'] += 1
            if n.lower() in NON_DESC:
                issues_by_cat['Nom non descriptif'] += 1
            if len(n) > 40:
                issues_by_cat['Nom trop long (>40)'] += 1
            # Hungarian notation
            if re.match(r'^(?:str|int|bool|lst|arr|obj|dbl|flt)[A-Z]', n):
                issues_by_cat['Notation hongroise'] += 1

# Naming convention: should be camelCase for methods/fields, PascalCase for classes
convention_issues = 0
for n in all_method_names + all_field_names:
    if re.match(r'[A-Z]', n) and not n.isupper():
        convention_issues += 1
        issues_by_cat['Casse incorrecte'] += 1
for n in all_class_names:
    if re.match(r'[a-z]', n):
        issues_by_cat['Casse incorrecte'] += 1

# Add the "good" category
total_names = len(all_class_names) + len(all_method_names) + len(all_field_names)
total_issues = sum(issues_by_cat.values())
issues_by_cat['Sans problème détecté'] = total_names - total_issues

# Name lengths
name_lengths_methods = [len(n) for n in all_method_names]
name_lengths_fields  = [len(n) for n in all_field_names]
name_lengths_classes = [len(n) for n in all_class_names]

print(f"Total names: {total_names}")
print(f"Issues: {total_issues}")
print("By cat:", dict(issues_by_cat))
print(f"Method name len: mean={statistics.mean(name_lengths_methods):.1f}, median={statistics.median(name_lengths_methods)}")
print(f"Class name len:  mean={statistics.mean(name_lengths_classes):.1f}, median={statistics.median(name_lengths_classes)}")

# ── Graphique 1 : Qualité globale des noms ──────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(13, 5))

# Pie: good vs issues
good = issues_by_cat.get('Sans problème détecté', 0)
bad  = total_issues
axes[0].pie([good, bad],
            labels=[f'Sans problème ({good:,})', f'Problèmes ({bad})'],
            autopct='%1.1f%%', colors=['#C8E6C9','#FFCDD2'], startangle=90)
axes[0].set_title(f"Qualité globale du nommage\n({total_names:,} identifiants analysés)",
                  fontsize=11, fontweight='bold')

# Bar: issues by category (excluding "good")
cats = {k:v for k,v in issues_by_cat.items() if k != 'Sans problème détecté'}
colors_c = ['#E65100','#B71C1C','#F57F17','#1565C0','#6A1B9A']
if cats:
    bars = axes[1].bar(list(cats.keys()), list(cats.values()),
                       color=colors_c[:len(cats)], edgecolor='white')
    for bar, v in zip(bars, cats.values()):
        axes[1].text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.2,
                     str(v), ha='center', va='bottom', fontweight='bold', fontsize=10)
axes[1].set_ylabel("Nombre d'occurrences", fontsize=11)
axes[1].set_title("Détail des problèmes de nommage", fontsize=11, fontweight='bold')
axes[1].set_xticklabels(list(cats.keys()), rotation=20, ha='right', fontsize=9)
axes[1].spines['top'].set_visible(False)
axes[1].spines['right'].set_visible(False)

plt.tight_layout()
plt.savefig(f'{OUT}/44_qualite_nommage.png', dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 44_qualite_nommage.png")

# ── Graphique 2 : Distribution longueur des noms ────────────────────────────
fig, ax = plt.subplots(figsize=(10, 5))
ax.hist(name_lengths_methods, bins=25, alpha=0.7, label=f'Méthodes (moy={statistics.mean(name_lengths_methods):.1f})',
        color='#1565C0', edgecolor='white')
ax.hist(name_lengths_classes, bins=20, alpha=0.7, label=f'Classes (moy={statistics.mean(name_lengths_classes):.1f})',
        color='#388E3C', edgecolor='white')
ax.hist(name_lengths_fields,  bins=20, alpha=0.6, label=f'Champs (moy={statistics.mean(name_lengths_fields):.1f})',
        color='#F57F17', edgecolor='white')
ax.axvline(7,  color='gray', linestyle=':', alpha=0.6, label='Min recommandé (7)')
ax.axvline(25, color='red',  linestyle=':', alpha=0.6, label='Max raisonnable (25)')
ax.set_xlabel("Longueur du nom (caractères)", fontsize=12)
ax.set_ylabel("Nombre d'identifiants", fontsize=12)
ax.set_title("Distribution de la longueur des identifiants", fontsize=13, fontweight='bold')
ax.legend(fontsize=9)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
plt.tight_layout()
plt.savefig(f'{OUT}/45_longueur_noms.png', dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 45_longueur_noms.png")

print("\n=== Tous les graphiques section 5.1 générés ===")
