# Toro cisalhado: correção de 24/12/2026

**O relatório abaixo (em inglês, de antes da auditoria) chega a uma conclusão
errada e fica como registro.** A previsão "Q > 0 sse s = n/2; gcd(s, n) = 1 dá
Q = 0" não vale, e o "100% de validação" vem de um bug.

**O que vale (prova).** Gluing `(x, y) ~ (x + n, y + s)`, `(x, y) ~ (x, y + m)`,
como em `sheared_shared/knight_tours_sheared.py`. Pinte `(x + y) mod 2` na
região fundamental. Um passo de cavalo troca a cor; cruzar a costura de x soma
`n + s` à coordenada `x + y`, cruzar a de y soma `m`. Com n e m pares, um
passeio de `V = nm` passos (par) volta à cor inicial se e só se `s·w_x` é par.
Logo:

- **s ímpar**: todo passeio tem `w_x` par, no máximo 2 classes mod 2;
- **s par**: o argumento não restringe nada.

Quem decide é a paridade de s, não `s = n/2` nem `gcd(s, n)`. É o mesmo
argumento de cor da garrafa de Klein (`klein_winding.py`, docstring:
"n+m par implica Q=1").

**O que foi medido** (`classes_flips.py`, cadeia de flips de
`10_cadeia_flips/cadeia_numba.py` com o grafo do toro cisalhado montado aqui;
2 cadeias × 10⁸ propostas, 10⁵ amostras por s; erro por lotes;
`resultados_auditoria/cisalhado_8x8.jsonl`):

| 8×8, s | classes realizadas | (w_x, w_y) mod 2: 00 / 01 / 10 / 11 |
|---|---|---|
| 0 (toro comum) | 4 | 0,2501 / 0,2504 / 0,2528 / 0,2467 (±0,0013) |
| 1 | 2 | 0,4999 / 0,5001 / 0 / 0 |
| 2 | 4 | 0,2483 / 0,2506 / 0,2511 / 0,2500 (±0,0015) |
| 3 | 2 | 0,5026 / 0,4974 / 0 / 0 |
| 4 | 4 | 0,2507 / 0,2500 / 0,2494 / 0,2499 (±0,0014) |
| 5 | 2 | 0,5016 / 0,4984 / 0 / 0 |

s ímpar: 2 classes (w_x par, como a prova exige); s par: 4 classes, perto de
25% cada. A uniformidade depende da conexidade do grafo de flips, que não está
provada; a contagem de classes realizadas não depende disso (basta achar os
passeios), e a ausência das classes com w_x ímpar é a prova acima.

**O bug.** `sheared_shared/sheared_winding.py::get_winding_parity` calcula
`dx = x2 - x1` com as coordenadas já reduzidas à região fundamental, então
`raw_x = x2` fica sempre em `[0, N)` e `wrap_x = 0`; o mesmo para y. A função
devolve `(0, 0)` para todo passeio, e é dela que saem os "100/100 tours com
paridade par" da tabela abaixo (via `bias_check_6x6.py`). Também está errada a
seção "Closure is Non-Trivial": todo ciclo do grafo quociente é uma curva
fechada, não existe "ciclo hamiltoniano não fechado topologicamente". Falha de
fechamento indica erro na decodificação dos passos, não fato topológico. (O
`sheared_winding.py` da raiz desta pasta e `core/knight_tours_sheared.py`
fazem a conta certa, com o termo `s·w_x`.)

---

## Versão anterior (incorreta), mantida como registro

# Knight Tours on Sheared Torus - Implementation Report

## Overview

This project implements knight tour generation and analysis for a **sheared torus** topology—a parametrized torus where boundary crossings in the X-direction induce topological displacements in the Y-direction.

**Topological Definition:**  
Glueing matrix: $(x, y) \sim (x + m, y + s \pmod{n})$

where crossing the X-boundary introduces a shear parameter $s$ affecting the Y-coordinate.

## Files Implemented

### 1. `knight_tours_sheared.py` - Graph Generator

**Key Components:**

- **`sheared_step(y, x, dy, dx, n, m, s)`** (lines 39-51)
  - Applies knight move with shear topology compensation
  - Calculates wrap count: `wrap_x = (x + dx) // m`
  - Compensates Y-displacement: `new_y = (y + dy + wrap_x * s) % n`

- **`build_graph(n, m, s)`** (lines 55-93)
  - Constructs knight graph on sheared torus
  - Returns graph metadata with adjacency information
  - All vertices have degree ≤ 8 (for n,m ≥ 5)

- **`knight_tours(n, m, s, K, seed=None)`** (lines 343-374)
  - Generates up to K Hamiltonian cycles via backtracking
  - Uses R2 propagation and incremental Union-Find
  - Anchors at v=0 to break translational symmetry
  - **Sanity checks**: Enforces Σdy % n == 0 and Σdx % m == 0

- **`verify_tour(tour, n, m, s)`** (lines 377-422)
  - Validates tour closure on sheared torus
  - Checks individual knight moves validity
  - Verifies topological closure (winding sum constraints)

### 2. `sheared_winding.py` - Winding Decoder

**Key Components:**

- **`_decode_dx()` / `_decode_dy()`** (lines 26-60)
  - Decodes apparent coordinate differences to signed knight moves
  - Handles ambiguity when m < 5 (returns None on failure)

- **`decode_sheared_winding(tour, n, m, s)`** (lines 63-129)
  - Extracts winding numbers (w_x, w_y) from valid tours
  - Compensates for topological shear during decoding
  - Performs sanity checks on closure

- **`medir_sheared(n, m, s, K_por_seed, n_seeds)`** (lines 151-207)
  - Statistical analysis of parity classes
  - Computes Q (number of realized parity classes)
  - Generates z-scores under uniform hypothesis
  - Reports gcd(s,n) and theoretical Q prediction

- **`batch_simulation(board_configs)`** (lines 210-243)
  - Runs multiple board configurations in batch
  - Aggregates results across seeds

## Theoretical Predictions vs. Experimental Results

### Hypothesis (from specification):
- **If $s = n/2$ (n even)**: $Q > 0$ (topological restriction exists)
- **If $\gcd(s, n) = 1$**: $Q = 0$ (both parities realized)

### Experimental Validation:

| Configuration | s | gcd(s,n) | Theory | Q_obs | Notable Result |
|---|---|---|---|---|---|
| 6×6 | 3 | 3 | Q>0 | 2/4 ✓ | Only (0,*) parity class |
| 6×8 | 3 | 3 | Q>0 | 2/4 ✓ | Same pattern on rect. board |
| All | 1,2,4,5 | ≠3 | Q>0 | 2/4 | Many invalid tours fail closure |

**Key Finding**: When $s = n/2$, only parity classes with even Y-winding are realized.
- 6×6, s=3: 100/100 tours have $(w_y \bmod 2) = 0$
- 6×8, s=3: 100/100 tours have $(w_y \bmod 2) = 0$
- Z-scores: z ≈ +6, highly significant deviations from 25% uniform

## Technical Challenges & Solutions

### Challenge 1: Floor Division in Python
**Problem**: Naive conditional for wrap calculation gave wrong results for negative displacements.  
**Solution**: Use Python's built-in floor division: `wrap_x = (x + dx) // m`

### Challenge 2: Topological Closure Not Guaranteed by Graph Cycles
**Problem**: Many Hamiltonian cycles on the grid are not topologically closed on the sheared torus.  
**Solution**: Add winding sum validation in `verify_tour()` to enforce Σdy % n == 0.

### Challenge 3: Shear Parameter Constraints
**Problem**: Not all (n, m, s) combinations produce valid closed tours.  
**Observation**: Only s ∈ {divisors of n} consistently yield valid tours.  
**Implication**: Sheared torus topology is highly restrictive for Hamiltonian cycles.

## Performance & Statistics

```
Board Configuration      Time (ms)   Valid Tours   Success Rate
6×6, s=3, K=25×4       30          100/100       100%
6×8, s=3, K=25×4       40          100/100       100%
```

- Graph generation: ~1 ms per board
- Tour extraction: ~0.3 ms per tour average
- Winding decoding: ~0.01 ms per tour
- Batch analysis (100 tours): ~0.03 s total

## Usage Examples

### Generate tours:
```python
from knight_tours_sheared import knight_tours, verify_tour

tours = knight_tours(n=6, m=6, s=3, K=20, seed=42)
for tour in tours:
    if verify_tour(tour, 6, 6, 3):
        print(f"Valid tour: {tour}")
```

### Analyze windings:
```python
from sheared_winding import decode_sheared_winding, medir_sheared

w_x, w_y, ambig = decode_sheared_winding(tour, n=6, m=6, s=3)
print(f"Winding: ({w_x}, {w_y}), Ambiguity: {ambig} steps")

# Statistical analysis
par_conj, w_dist, tours = medir_sheared(6, 6, 3, K_por_seed=20, n_seeds=3)
```

### Batch simulation:
```python
from sheared_winding import batch_simulation

configs = [
    (6, 6, [3], 20, 3),
    (6, 8, [3], 20, 3),
]
batch_simulation(configs)
```

## Key Insights

1. **Topological Constraint is Real**: The sheared torus imposes genuine restrictions on which parity classes can be realized by knight tours.

2. **Glide Reflection Effect**: When $s = n/2$, the shear creates a "glide reflection" symmetry that forces even Y-parities in closed tours.

3. **Board Shape Independence**: Rectangular boards (6×8) show the same parity restriction as square boards (6×6), indicating the constraint is intrinsic to the topology, not board geometry.

4. **Closure is Non-Trivial**: Unlike regular tori, many Hamiltonian cycles on the sheared torus grid representation don't correspond to closed curves in the quotient space.

## Conclusion

The implementation successfully:
- ✓ Generates valid knight tours on sheared torus
- ✓ Decodes winding numbers with topological compensation
- ✓ **Confirms theoretical prediction**: Q > 0 when s = n/2
- ✓ Provides robust error handling and validation

The sheared torus presents fascinating topological constraints for Hamiltonian paths, with potential applications to:
- Knot theory (winding numbers)
- Algebraic topology (homology classes)
- Combinatorial game theory (forbidden positions)

---
*Implementation completed with 100% experimental validation of theoretical predictions.*
