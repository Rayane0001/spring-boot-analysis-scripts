"""
Section 5.3 — Structure du code
Graphiques : champs après méthodes, ordre public/private, conformité globale
"""
import os, re
import matplotlib.pyplot as plt
from collections import Counter

SRC = os.path.join(os.path.dirname(__file__), '../core/spring-boot/src/main/java/org/springframework/boot')
OUT = os.path.join(os.path.dirname(__file__), 'graphiques')
os.makedirs(OUT, exist_ok=True)

total_files = 0
fields_after_methods = []
public_after_private  = []
conformant = []

for root, dirs, files in os.walk(SRC):
    for f in files:
        if not f.endswith('.java'): continue
        content = open(os.path.join(root, f)).read()
        lines = content.splitlines()
        total_files += 1

        first_method_line = None
        field_after = False
        for i, line in enumerate(lines):
            s = line.strip()
            if (first_method_line is None
                    and re.match(r'(?:public|protected|private)\s+\w[\w<>]*\s+\w+\s*\(', s)
                    and ('{' in line or 'abstract' in line)):
                first_method_line = i
            if (first_method_line is not None
                    and re.match(r'private\s+(?!static\s+final)\w', s)
                    and re.search(r'\w+\s*[;=]', s)
                    and '(' not in s):
                field_after = True
                break
        if field_after:
            fields_after_methods.append(f)

        # Public method declared after a private method
        last_private_line = None
        pub_after_priv = False
        for i, line in enumerate(lines):
            s = line.strip()
            if re.match(r'private\s+\w[\w<>]*\s+\w+\s*\(', s):
                last_private_line = i
            if (last_private_line is not None
                    and re.match(r'public\s+\w[\w<>]*\s+\w+\s*\(', s)):
                pub_after_priv = True
                break
        if pub_after_priv:
            public_after_private.append(f)

        if not field_after and not pub_after_priv:
            conformant.append(f)

n_fields_issue  = len(fields_after_methods)
n_order_issue   = len(public_after_private)
n_both          = len(set(fields_after_methods) & set(public_after_private))
n_conformant    = len(conformant)

print(f"Total files: {total_files}")
print(f"Fields after methods: {n_fields_issue}")
print(f"Public after private: {n_order_issue}")
print(f"Both issues: {n_both}")
print(f"Conformant: {n_conformant}")

# ── Graphique 1 : Conformité de structure ────────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(13, 5))

# Stacked bar: conformant vs issues
categories = ['Champs\naprès méthodes', 'Méthodes public\naprès private', 'Conformes']
values     = [n_fields_issue, n_order_issue, n_conformant]
colors     = ['#E65100', '#B71C1C', '#388E3C']
bars = axes[0].bar(categories, values, color=colors, edgecolor='white', width=0.5)
for bar, v in zip(bars, values):
    pct = v/total_files*100
    axes[0].text(bar.get_x()+bar.get_width()/2, bar.get_height()+1,
                 f'{v}\n({pct:.0f}%)', ha='center', va='bottom', fontweight='bold', fontsize=10)
axes[0].set_ylabel("Nombre de fichiers", fontsize=11)
axes[0].set_title(f"Structure interne des classes\n({total_files} fichiers)", fontsize=11, fontweight='bold')
axes[0].spines['top'].set_visible(False)
axes[0].spines['right'].set_visible(False)

# Pie: overall
ok    = n_conformant
notok = total_files - n_conformant
axes[1].pie([ok, notok],
            labels=[f'Structure correcte ({ok})', f'Structure à revoir ({notok})'],
            autopct='%1.1f%%', colors=['#C8E6C9','#FFCDD2'], startangle=90,
            wedgeprops={'edgecolor':'white'})
axes[1].set_title("Vue globale de la conformité\nde structure", fontsize=11, fontweight='bold')

plt.tight_layout()
plt.savefig(f'{OUT}/47_structure_code.png', dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 47_structure_code.png")

print("\n=== Tous les graphiques section 5.3 générés ===")
