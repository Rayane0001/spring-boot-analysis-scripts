"""
Section 4.2 — Commentaires
Graphiques : types de commentaires, densité par package, classes sans Javadoc
"""
import os, re, statistics
import matplotlib.pyplot as plt
from collections import defaultdict

SRC = os.path.join(os.path.dirname(__file__), '../core/spring-boot/src/main/java/org/springframework/boot')
OUT = os.path.join(os.path.dirname(__file__), 'graphiques')
os.makedirs(OUT, exist_ok=True)

# ── Collecte ────────────────────────────────────────────────────────────────
pkg_comments = defaultdict(lambda: {'javadoc':0,'inline':0,'block':0,'license':0,
                                     'commented_code':0,'total':0})
file_stats = []

for root, dirs, files in os.walk(SRC):
    for f in files:
        if not f.endswith('.java'): continue
        path = os.path.join(root, f)
        content = open(path).read()
        lines = content.splitlines()

        rel = os.path.relpath(root, SRC)
        parts = rel.split(os.sep)
        pkg = parts[0] if parts and parts[0] != '.' else 'root'

        javadoc = inline = block = license_l = commented_code = 0
        in_javadoc = in_block = False
        checked_license = False

        for i, line in enumerate(lines):
            s = line.strip()
            if not checked_license and i > 18:
                checked_license = True

            if s.startswith('/**'):
                if not checked_license and i < 20:
                    license_l += 1
                    in_javadoc = True
                else:
                    javadoc += 1
                    in_javadoc = True
            elif in_javadoc:
                if not checked_license and i < 20:
                    license_l += 1
                else:
                    javadoc += 1
                if '*/' in s:
                    in_javadoc = False
                    checked_license = True
            elif s.startswith('/*'):
                in_block = True
                block += 1
            elif in_block:
                block += 1
                if '*/' in s:
                    in_block = False
            elif s.startswith('//'):
                if re.search(r'[;{}()]', s) and len(s) > 8:
                    commented_code += 1
                else:
                    inline += 1

        total_comment = javadoc + inline + block + license_l + commented_code
        pkg_comments[pkg]['javadoc']        += javadoc
        pkg_comments[pkg]['inline']         += inline
        pkg_comments[pkg]['block']          += block
        pkg_comments[pkg]['license']        += license_l
        pkg_comments[pkg]['commented_code'] += commented_code
        pkg_comments[pkg]['total']          += len(lines)
        file_stats.append({'file': f, 'javadoc': javadoc, 'inline': inline,
                           'block': block, 'total': len(lines),
                           'comment_total': total_comment, 'pkg': pkg})

# ── Graphique 1 : Répartition globale des types ──────────────────────────────
global_j  = sum(d['javadoc'] for d in pkg_comments.values())
global_bl = sum(d['block'] for d in pkg_comments.values())
global_in = sum(d['inline'] for d in pkg_comments.values())
global_li = sum(d['license'] for d in pkg_comments.values())
global_cc = sum(d['commented_code'] for d in pkg_comments.values())
total_src = sum(d['total'] for d in pkg_comments.values())

fig, axes = plt.subplots(1, 2, figsize=(12, 5))

# Pie
labels_pie = ['Javadoc', 'Bloc /* */', 'Inline //', 'Licence', 'Code commenté']
vals_pie   = [global_j, global_bl, global_in, global_li, global_cc]
colors_pie = ['#1565C0','#42A5F5','#A5D6A7','#FFE082','#EF9A9A']
wedges, texts, autotexts = axes[0].pie(
    vals_pie, labels=None, autopct='%1.1f%%',
    colors=colors_pie, startangle=140, pctdistance=0.75)
for at in autotexts: at.set_fontsize(9)
axes[0].legend(wedges, [f"{l} ({v:,})" for l,v in zip(labels_pie, vals_pie)],
               loc='lower left', bbox_to_anchor=(-0.15, -0.2), fontsize=8)
axes[0].set_title(f"Répartition des types de commentaires\n(total : {sum(vals_pie):,} / {total_src:,} lignes = {sum(vals_pie)/total_src*100:.1f}%)",
                  fontsize=11, fontweight='bold')

# Bar by type
axes[1].bar(labels_pie, vals_pie, color=colors_pie, edgecolor='white')
for i, v in enumerate(vals_pie):
    axes[1].text(i, v + 30, f'{v:,}', ha='center', va='bottom', fontsize=9, fontweight='bold')
axes[1].set_ylabel("Nombre de lignes", fontsize=11)
axes[1].set_title("Volume par type de commentaire", fontsize=11, fontweight='bold')
axes[1].set_xticklabels(labels_pie, rotation=15, ha='right', fontsize=9)
axes[1].spines['top'].set_visible(False)
axes[1].spines['right'].set_visible(False)

plt.tight_layout()
plt.savefig(f'{OUT}/30_types_commentaires.png', dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 30_types_commentaires.png")

# ── Graphique 2 : Densité commentaire par package ────────────────────────────
fig, ax = plt.subplots(figsize=(11, 5))
top_pkgs = sorted(pkg_comments.items(), key=lambda x: -x[1]['total'])[:15]
pnames = [p for p,_ in top_pkgs]
densities = [d['javadoc']/max(d['total'],1)*100 for _,d in top_pkgs]
densities_inline = [d['inline']/max(d['total'],1)*100 for _,d in top_pkgs]

x = range(len(pnames))
ax.bar(x, densities, label='Javadoc %', color='#1565C0', alpha=0.85)
ax.bar(x, densities_inline, bottom=densities, label='Inline %', color='#90CAF9', alpha=0.85)
ax.set_xticks(list(x))
ax.set_xticklabels(pnames, rotation=40, ha='right', fontsize=8)
ax.set_ylabel("% lignes de commentaires", fontsize=11)
ax.set_title("Densité de commentaires par package (top 15 par taille)", fontsize=13, fontweight='bold')
ax.legend(fontsize=10)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
plt.tight_layout()
plt.savefig(f'{OUT}/31_densite_commentaires.png', dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 31_densite_commentaires.png")

# ── Graphique 3 : Fichiers avec peu/pas de Javadoc ──────────────────────────
fig, ax = plt.subplots(figsize=(9, 5))
# Buckets by javadoc lines
buckets = {'0 ligne Javadoc': 0, '1-5 lignes': 0, '6-20 lignes': 0,
           '21-50 lignes': 0, '> 50 lignes': 0}
for s in file_stats:
    j = s['javadoc']
    if j == 0:          buckets['0 ligne Javadoc'] += 1
    elif j <= 5:        buckets['1-5 lignes'] += 1
    elif j <= 20:       buckets['6-20 lignes'] += 1
    elif j <= 50:       buckets['21-50 lignes'] += 1
    else:               buckets['> 50 lignes'] += 1

colors_b = ['#B71C1C','#EF9A9A','#FFE082','#A5D6A7','#1B5E20']
bars = ax.bar(list(buckets.keys()), list(buckets.values()), color=colors_b, edgecolor='white')
for bar, val in zip(bars, buckets.values()):
    ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+1,
            f'{val}', ha='center', va='bottom', fontweight='bold', fontsize=10)
ax.set_ylabel("Nombre de fichiers", fontsize=11)
ax.set_title("Quantité de Javadoc par fichier source", fontsize=13, fontweight='bold')
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
plt.tight_layout()
plt.savefig(f'{OUT}/32_javadoc_par_fichier.png', dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 32_javadoc_par_fichier.png")

print("\n=== Tous les graphiques section 4.2 générés ===")
