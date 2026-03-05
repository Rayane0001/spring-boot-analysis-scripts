"""
Section 4.5 — God Classes
Graphiques : méthodes/classe, variables/classe, LOC/classe, scatter god class
"""
import os, re, statistics
import matplotlib.pyplot as plt
import numpy as np

SRC = os.path.join(os.path.dirname(__file__), '../core/spring-boot/src/main/java/org/springframework/boot')
OUT = os.path.join(os.path.dirname(__file__), 'graphiques')
os.makedirs(OUT, exist_ok=True)

# ── Collecte ────────────────────────────────────────────────────────────────
class_stats = []

METHOD_PAT = re.compile(
    r'(?:(?:public|protected|private|static|final|synchronized|abstract|native|default)\s+)+'
    r'(?!(?:class|interface|enum|record)\b)'
    r'(?:[\w<>\[\],\s]+?)\s+(\w+)\s*\([^)]*\)\s*(?:throws\s+[\w,\s]+)?\s*\{',
    re.MULTILINE
)

FIELD_PAT = re.compile(
    r'^\s*(?:private|protected|public)\s+(?!static\s+final\b)(?:final\s+)?'
    r'(?:[\w<>\[\]]+)\s+(\w+)\s*[;=]',
    re.MULTILINE
)

for root, dirs, files in os.walk(SRC):
    for f in files:
        if not f.endswith('.java'): continue
        path = os.path.join(root, f)
        content = open(path).read()
        lines = content.splitlines()

        # LOC (code only)
        loc = sum(1 for l in lines if l.strip()
                  and not l.strip().startswith('//')
                  and not l.strip().startswith('*')
                  and not l.strip().startswith('/*'))

        methods = len(METHOD_PAT.findall(content))
        fields  = len(FIELD_PAT.findall(content))

        # Package
        rel = os.path.relpath(root, SRC)
        parts = rel.split(os.sep)
        pkg = parts[0] if parts and parts[0] != '.' else 'root'

        class_stats.append({'file': f, 'loc': loc, 'methods': methods,
                            'fields': fields, 'pkg': pkg})

methods_list = [s['methods'] for s in class_stats]
fields_list  = [s['fields']  for s in class_stats]
loc_list     = [s['loc']     for s in class_stats]

def stats_str(lst):
    return (f"min={min(lst)}, max={max(lst)}, "
            f"moy={statistics.mean(lst):.1f}, méd={statistics.median(lst):.0f}")

print("Méthodes:", stats_str(methods_list))
print("Champs  :", stats_str(fields_list))
print("LOC     :", stats_str(loc_list))

# God class threshold: methods > Q3 + 1.5*IQR or LOC > 500
q75_m = np.percentile(methods_list, 75)
q25_m = np.percentile(methods_list, 25)
iqr_m = q75_m - q25_m
god_thresh_methods = q75_m + 1.5 * iqr_m

q75_l = np.percentile(loc_list, 75)
q25_l = np.percentile(loc_list, 25)
iqr_l = q75_l - q25_l
god_thresh_loc = q75_l + 1.5 * iqr_l

god_classes = [s for s in class_stats
               if s['methods'] > god_thresh_methods or s['loc'] > god_thresh_loc]

print(f"\nSeuil god class: méthodes > {god_thresh_methods:.0f} OR LOC > {god_thresh_loc:.0f}")
print(f"God classes candidates: {len(god_classes)}")
for g in sorted(god_classes, key=lambda x: -x['methods'])[:10]:
    print(f"  {g['file']}: m={g['methods']}, f={g['fields']}, loc={g['loc']}")

# ── Graphique 1 : Distribution méthodes ─────────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(12, 5))

axes[0].hist(methods_list, bins=30, color='#1565C0', edgecolor='white', alpha=0.85)
axes[0].axvline(statistics.median(methods_list), color='#F57F17', linestyle='--',
                label=f'Médiane ({statistics.median(methods_list):.0f})')
axes[0].axvline(statistics.mean(methods_list), color='#B71C1C', linestyle='-.',
                label=f'Moyenne ({statistics.mean(methods_list):.1f})')
axes[0].set_xlabel("Méthodes par classe", fontsize=11)
axes[0].set_ylabel("Nombre de classes", fontsize=11)
axes[0].set_title("Distribution du nombre de méthodes", fontsize=11, fontweight='bold')
axes[0].legend(fontsize=9)
axes[0].spines['top'].set_visible(False)
axes[0].spines['right'].set_visible(False)

axes[1].hist(loc_list, bins=30, color='#388E3C', edgecolor='white', alpha=0.85)
axes[1].axvline(statistics.median(loc_list), color='#F57F17', linestyle='--',
                label=f'Médiane ({statistics.median(loc_list):.0f})')
axes[1].axvline(statistics.mean(loc_list), color='#B71C1C', linestyle='-.',
                label=f'Moyenne ({statistics.mean(loc_list):.1f})')
axes[1].set_xlabel("LOC par classe", fontsize=11)
axes[1].set_ylabel("Nombre de classes", fontsize=11)
axes[1].set_title("Distribution des lignes de code", fontsize=11, fontweight='bold')
axes[1].legend(fontsize=9)
axes[1].spines['top'].set_visible(False)
axes[1].spines['right'].set_visible(False)

plt.suptitle("Distributions méthodes et LOC par classe", fontsize=13, fontweight='bold')
plt.tight_layout()
plt.savefig(f'{OUT}/37_distribution_methodes_loc.png', dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 37_distribution_methodes_loc.png")

# ── Graphique 2 : Distribution champs d'instance ────────────────────────────
fig, ax = plt.subplots(figsize=(9, 5))
ax.hist(fields_list, bins=20, color='#7B1FA2', edgecolor='white', alpha=0.85)
ax.axvline(statistics.median(fields_list), color='#F57F17', linestyle='--',
           label=f'Médiane ({statistics.median(fields_list):.0f})')
ax.axvline(statistics.mean(fields_list), color='#B71C1C', linestyle='-.',
           label=f'Moyenne ({statistics.mean(fields_list):.1f})')
ax.set_xlabel("Variables d'instance par classe", fontsize=12)
ax.set_ylabel("Nombre de classes", fontsize=12)
ax.set_title("Distribution des variables d'instance par classe", fontsize=13, fontweight='bold')
ax.legend(fontsize=10)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
plt.tight_layout()
plt.savefig(f'{OUT}/38_distribution_champs.png', dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 38_distribution_champs.png")

# ── Graphique 3 : Scatter God Class (méthodes vs LOC) ───────────────────────
fig, ax = plt.subplots(figsize=(10, 7))

normal_m  = [s['methods'] for s in class_stats if s['methods'] <= god_thresh_methods and s['loc'] <= god_thresh_loc]
normal_l  = [s['loc']     for s in class_stats if s['methods'] <= god_thresh_methods and s['loc'] <= god_thresh_loc]
god_m     = [s['methods'] for s in god_classes]
god_l     = [s['loc']     for s in god_classes]

ax.scatter(normal_m, normal_l, alpha=0.4, s=25, color='#90CAF9', label='Classes normales')
ax.scatter(god_m, god_l, alpha=0.8, s=80, color='#B71C1C', label=f'God class candidates ({len(god_classes)})', zorder=5)

# Label god classes
for s in sorted(god_classes, key=lambda x: -x['methods'])[:12]:
    ax.annotate(s['file'].replace('.java',''), (s['methods'], s['loc']),
                fontsize=7, xytext=(5,3), textcoords='offset points', color='#B71C1C')

ax.axvline(god_thresh_methods, color='#FF9800', linestyle='--', alpha=0.6,
           label=f'Seuil méthodes ({god_thresh_methods:.0f})')
ax.axhline(god_thresh_loc, color='#FF9800', linestyle=':', alpha=0.6,
           label=f'Seuil LOC ({god_thresh_loc:.0f})')
ax.set_xlabel("Nombre de méthodes", fontsize=12)
ax.set_ylabel("Lignes de code (LOC)", fontsize=12)
ax.set_title("Identification des God Classes (méthodes vs LOC)", fontsize=13, fontweight='bold')
ax.legend(fontsize=9)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
plt.tight_layout()
plt.savefig(f'{OUT}/39_god_classes_scatter.png', dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 39_god_classes_scatter.png")

print("\n=== Tous les graphiques section 4.5 générés ===")
