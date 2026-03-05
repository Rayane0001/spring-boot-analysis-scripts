"""
Section 4.1 — Tests
Graphiques : vue d'ensemble, distribution par package, types de tests, ratio src/test
"""
import os, re, statistics
import matplotlib.pyplot as plt
from collections import defaultdict

SRC  = os.path.join(os.path.dirname(__file__), '../core/spring-boot/src/main/java/org/springframework/boot')
TEST = os.path.join(os.path.dirname(__file__), '../core/spring-boot/src/test/java/org/springframework/boot')
OUT  = os.path.join(os.path.dirname(__file__), 'graphiques')
os.makedirs(OUT, exist_ok=True)

# ── Collecte ────────────────────────────────────────────────────────────────
ASSERT_PATS = ['assertEquals','assertThat','assertNotNull','assertNull',
               'assertTrue','assertFalse','assertThrows','assertArrayEquals',
               'assertSame','assertDoesNotThrow','assertIterableEquals',
               'assertInstanceOf','fail(']

test_classes = 0
test_methods = 0
assertions_total = 0
pkg_data = defaultdict(lambda: {'classes':0,'methods':0,'assertions':0})
test_type_counts = defaultdict(int)

for root, dirs, files in os.walk(TEST):
    for f in files:
        if not f.endswith('.java'): continue
        path = os.path.join(root, f)
        content = open(path).read()
        if '@Test' not in content: continue

        test_classes += 1
        n_tests  = len(re.findall(r'@Test\b', content))
        n_assert = sum(content.count(p) for p in ASSERT_PATS)
        test_methods    += n_tests
        assertions_total += n_assert

        # Package (relative from TEST root)
        rel = os.path.relpath(root, TEST)
        parts = rel.split(os.sep)
        pkg = parts[0] if parts and parts[0] != '.' else 'root'
        pkg_data[pkg]['classes']    += 1
        pkg_data[pkg]['methods']    += n_tests
        pkg_data[pkg]['assertions'] += n_assert

        # Test type
        if '@SpringBootTest' in content:
            test_type_counts['@SpringBootTest\n(intégration)'] += 1
        elif '@ParameterizedTest' in content:
            test_type_counts['@ParameterizedTest\n(paramétré)'] += 1
        elif '@ExtendWith' in content:
            test_type_counts['@ExtendWith\n(extension JUnit5)'] += 1
        elif '@TempDir' in content:
            test_type_counts['@TempDir\n(fichiers tmp)'] += 1
        else:
            test_type_counts['JUnit5 pur\n(unitaire)'] += 1

# ── Graphique 1 : Vue d'ensemble ─────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(8, 5))
labels = ['Classes de test', 'Méthodes @Test', 'Assertions']
values = [test_classes, test_methods, assertions_total]
colors = ['#1565C0','#388E3C','#F57F17']
bars = ax.bar(labels, values, color=colors, edgecolor='white')
for bar, val in zip(bars, values):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 20,
            f'{val:,}', ha='center', va='bottom', fontweight='bold', fontsize=12)
ax.set_ylabel("Nombre", fontsize=12)
ax.set_title("Vue d'ensemble de la couverture de tests", fontsize=13, fontweight='bold')
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)

# Ratio annotations
ax.text(0.98, 0.95, f"Ratio moy. assert/test : {assertions_total/test_methods:.1f}",
        transform=ax.transAxes, ha='right', va='top', fontsize=10,
        bbox=dict(boxstyle='round', facecolor='#E3F2FD', alpha=0.8))
plt.tight_layout()
plt.savefig(f'{OUT}/26_tests_overview.png', dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 26_tests_overview.png")

# ── Graphique 2 : Distribution par package (top 15) ─────────────────────────
top_pkgs = sorted(pkg_data.items(), key=lambda x: -x[1]['methods'])[:15]
pkgs  = [p for p,_ in top_pkgs]
meths = [d['methods'] for _,d in top_pkgs]
clss  = [d['classes'] for _,d in top_pkgs]

x = range(len(pkgs))
fig, ax = plt.subplots(figsize=(12, 5))
w = 0.4
ax.bar([i-w/2 for i in x], meths, w, label='Méthodes @Test', color='#1565C0', alpha=0.85)
ax.bar([i+w/2 for i in x], clss,  w, label='Classes de test',color='#42A5F5', alpha=0.85)
ax.set_xticks(list(x))
ax.set_xticklabels(pkgs, rotation=40, ha='right', fontsize=8)
ax.set_ylabel("Nombre", fontsize=11)
ax.set_title("Distribution des tests par package (top 15)", fontsize=13, fontweight='bold')
ax.legend(fontsize=10)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
plt.tight_layout()
plt.savefig(f'{OUT}/27_tests_par_package.png', dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 27_tests_par_package.png")

# ── Graphique 3 : Types de tests ─────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(8, 5))
tc_items = sorted(test_type_counts.items(), key=lambda x: -x[1])
tc_labels = [k for k,_ in tc_items]
tc_vals   = [v for _,v in tc_items]
colors_t  = ['#1565C0','#388E3C','#F57F17','#B71C1C','#6A1B9A']
bars = ax.bar(tc_labels, tc_vals, color=colors_t[:len(tc_labels)], edgecolor='white')
for bar, val in zip(bars, tc_vals):
    ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+2,
            f'{val}\n({val/test_classes*100:.0f}%)', ha='center', va='bottom', fontsize=9, fontweight='bold')
ax.set_ylabel("Nombre de classes de test", fontsize=11)
ax.set_title("Répartition des types de tests", fontsize=13, fontweight='bold')
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
plt.tight_layout()
plt.savefig(f'{OUT}/28_types_tests.png', dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 28_types_tests.png")

# ── Graphique 4 : Ratio assertions / méthode par package ────────────────────
fig, ax = plt.subplots(figsize=(10, 5))
top15_ratio = [(p, d['assertions']/max(d['methods'],1))
               for p,d in sorted(pkg_data.items(), key=lambda x: -x[1]['methods'])[:15]]
top15_ratio.sort(key=lambda x: -x[1])
pnames = [x[0] for x in top15_ratio]
ratios = [x[1] for x in top15_ratio]
colors_r = ['#1B5E20' if r >= 2 else '#4CAF50' if r >= 1 else '#FFCDD2' for r in ratios]
bars = ax.bar(pnames, ratios, color=colors_r, edgecolor='white')
ax.axhline(y=sum(ratios)/len(ratios), color='black', linestyle='--', alpha=0.5, label=f'Moyenne ({sum(ratios)/len(ratios):.1f})')
for bar, r in zip(bars, ratios):
    ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.02,
            f'{r:.1f}', ha='center', va='bottom', fontsize=8)
ax.set_xticklabels(pnames, rotation=40, ha='right', fontsize=8)
ax.set_ylabel("Assertions / méthode @Test", fontsize=11)
ax.set_title("Ratio assertions/test par package", fontsize=13, fontweight='bold')
ax.legend(fontsize=10)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
plt.tight_layout()
plt.savefig(f'{OUT}/29_ratio_assertions.png', dpi=150, bbox_inches='tight')
plt.close()
print("[OK] 29_ratio_assertions.png")

print("\n=== Tous les graphiques section 4.1 générés ===")
