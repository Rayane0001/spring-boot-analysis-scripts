"""
Section 4.4 — Duplication de code
Approche : hachage de blocs de N lignes normalisées (type-2 clones)
Graphiques : volume de duplication, top patterns dupliqués
"""
import os, re, hashlib, statistics
import matplotlib.pyplot as plt
from collections import defaultdict, Counter

SRC = os.path.join(os.path.dirname(__file__), '../core/spring-boot/src/main/java/org/springframework/boot')
OUT = os.path.join(os.path.dirname(__file__), 'graphiques')
os.makedirs(OUT, exist_ok=True)

BLOCK_SIZE = 6  # lignes consécutives

def normalize(line):
    """Normalise une ligne : supprime variables locales, espaces, strings littéraux."""
    s = line.strip()
    # Retire strings
    s = re.sub(r'"[^"]*"', '"STR"', s)
    s = re.sub(r"'[^']*'", "'C'", s)
    # Retire noms de variables (remplace par VAR)
    s = re.sub(r'\b[a-z]\w*', 'VAR', s)
    # Réduit espaces
    s = re.sub(r'\s+', ' ', s)
    return s

# Collecte de tous les blocs normalisés
block_hash_to_locations = defaultdict(list)  # hash -> [(file, line_start)]
file_lines = {}

for root, dirs, files in os.walk(SRC):
    for f in files:
        if not f.endswith('.java'): continue
        path = os.path.join(root, f)
        content = open(path).read()
        raw_lines = content.splitlines()
        # Filtre lignes vides, commentaires, imports, package
        code_lines = []
        for l in raw_lines:
            s = l.strip()
            if not s: continue
            if s.startswith('//') or s.startswith('*') or s.startswith('/*') or s.startswith('*/'):
                continue
            if s.startswith('import ') or s.startswith('package '):
                continue
            code_lines.append(s)
        file_lines[f] = code_lines

        # Slide window
        for i in range(len(code_lines) - BLOCK_SIZE + 1):
            block = code_lines[i:i+BLOCK_SIZE]
            normalized = tuple(normalize(l) for l in block)
            # Skip trivial blocks (all closing braces etc.)
            if sum(1 for l in normalized if len(l) > 5) < 3:
                continue
            h = hashlib.md5('\n'.join(normalized).encode()).hexdigest()
            block_hash_to_locations[h].append((f, i+1, block))

# Only keep hashes with 2+ occurrences
duplicate_blocks = {h: locs for h, locs in block_hash_to_locations.items() if len(locs) >= 2}

# Stats
total_dup_blocks = sum(len(locs) for locs in duplicate_blocks.values())
unique_patterns  = len(duplicate_blocks)

# File-level duplication
file_dup_count = Counter()
for h, locs in duplicate_blocks.items():
    seen_files = set()
    for f, line, block in locs:
        if f not in seen_files:
            file_dup_count[f] += 1
            seen_files.add(f)

files_with_dups = len(file_dup_count)
total_files = sum(1 for root,dirs,files in os.walk(SRC) for f in files if f.endswith('.java'))

# ── Graphique 1 : Vue d'ensemble duplication ────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(11, 5))

# Left: summary stats
labels = ['Patterns dupliqués\n(blocs uniques)', 'Occurrences totales\nde ces blocs',
          'Fichiers concernés\n(au moins 1 doublon)', 'Fichiers sans\nduplication']
vals   = [unique_patterns, total_dup_blocks, files_with_dups, total_files - files_with_dups]
colors = ['#E65100','#FF9800','#FFC107','#C8E6C9']
bars   = axes[0].bar(labels, vals, color=colors, edgecolor='white')
for bar, v in zip(bars, vals):
    axes[0].text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.5,
                 str(v), ha='center', va='bottom', fontweight='bold', fontsize=10)
axes[0].set_title("Bilan de la duplication de code\n(blocs de 6 lignes)", fontsize=11, fontweight='bold')
axes[0].set_xticklabels(labels, fontsize=8)
axes[0].spines['top'].set_visible(False)
axes[0].spines['right'].set_visible(False)

# Right: % files with vs without
wedges, texts, autotexts = axes[1].pie(
    [files_with_dups, total_files - files_with_dups],
    labels=[f'Avec doublons\n({files_with_dups})', f'Sans doublons\n({total_files-files_with_dups})'],
    autopct='%1.1f%%',
    colors=['#FF9800','#C8E6C9'],
    startangle=90)
for at in autotexts: at.set_fontsize(11)
axes[1].set_title(f"Part des fichiers affectés\n(total : {total_files} fichiers)", fontsize=11, fontweight='bold')

plt.tight_layout()
plt.savefig(f'{OUT}/35_duplication_overview.png', dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 35_duplication_overview.png")

# ── Graphique 2 : Top fichiers dupliqués ────────────────────────────────────
fig, ax = plt.subplots(figsize=(10, 6))
top_dup_files = file_dup_count.most_common(15)
fnames = [x[0].replace('.java','') for x in top_dup_files]
fvals  = [x[1] for x in top_dup_files]

colors_f = ['#B71C1C' if v >= 5 else '#FF9800' if v >= 3 else '#FFF9C4' for v in fvals]
bars = ax.barh(range(len(fnames)), fvals, color=colors_f)
ax.set_yticks(range(len(fnames)))
ax.set_yticklabels(fnames, fontsize=9)
ax.set_xlabel("Nombre de patterns dupliqués détectés", fontsize=11)
ax.set_title("Top 15 fichiers avec le plus de blocs dupliqués", fontsize=13, fontweight='bold')
for bar, v in zip(bars, fvals):
    ax.text(bar.get_width()+0.1, bar.get_y()+bar.get_height()/2,
            str(v), va='center', fontsize=9)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
plt.tight_layout()
plt.savefig(f'{OUT}/36_top_fichiers_dupliques.png', dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 36_top_fichiers_dupliques.png")

# Print top duplicate patterns for reference
print("\nTop 5 patterns les plus dupliqués :")
for h, locs in sorted(duplicate_blocks.items(), key=lambda x: -len(x[1]))[:5]:
    print(f"  {len(locs)} occurrences dans {len(set(f for f,_,_ in locs))} fichiers")
    print("  Exemple:", locs[0][2][0][:70])

print("\n=== Tous les graphiques section 4.4 générés ===")
