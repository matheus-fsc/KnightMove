/-
  TeoremaA/Defs.lean — a faixa de altura h, coluna por coluna.

  Casas são pares (linha, coluna) : ℕ × ℕ. Uma CONFIGURAÇÃO de largura m é um conjunto de
  arestas nas colunas 0..m−1, sem ciclo, com grau ≤ 2, e grau 2 fora das duas últimas colunas.
  O ESTADO guarda, nas duas últimas colunas, os graus e que casas de grau 1 são as pontas de
  um mesmo caminho. `T s t` conta os conjuntos de arestas novas que levam s a t.
-/
import KnightTour.TeoremaB.Teorema
import Mathlib.Combinatorics.SimpleGraph.Acyclic

namespace KnightTour.TeoremaA

open KnightTour.Gluing

abbrev Casa := ℕ × ℕ
abbrev Arestas := Finset (Sym2 Casa)

/-- Configuração parcial de largura `m` na faixa de altura `h`. -/
structure Config (h m : ℕ) (F : Arestas) : Prop where
  adj : ∀ u v : Casa, s(u, v) ∈ F → KMove u.1 u.2 v.1 v.2
  dom : ∀ u v : Casa, s(u, v) ∈ F → u.1 < h ∧ u.2 < m
  le2 : ∀ u, deg F u ≤ 2
  eq2 : ∀ r c, r < h → c + 2 < m → deg F (r, c) = 2
  acic : (SimpleGraph.fromEdgeSet (F : Set (Sym2 Casa))).IsAcyclic

/-- Estado: graus nas duas últimas colunas e pares de pontas de um mesmo caminho. -/
abbrev Estado (h : ℕ) := (Fin h × Fin 2 → Fin 3) × Finset (Sym2 (Fin h × Fin 2))

/-- Casa `x` das duas colunas do estado, com a primeira delas na coluna `m`. -/
def pos {h : ℕ} (m : ℕ) (x : Fin h × Fin 2) : Casa := (x.1.val, m + x.2.val)

/-- `F`, de largura `m + 2`, tem estado `s`. -/
def TemEstado {h : ℕ} (m : ℕ) (F : Arestas) (s : Estado h) : Prop :=
  (∀ x, deg F (pos m x) = (s.1 x).val) ∧
  ∀ x y, s(x, y) ∈ s.2 ↔
    x ≠ y ∧ (s.1 x).val = 1 ∧ (s.1 y).val = 1 ∧ Rch F (pos m x) (pos m y)

/-- Número de configurações de largura `m + 2` com estado `s`. -/
noncomputable def v (h m : ℕ) (s : Estado h) : ℕ :=
  Nat.card {F : Arestas // Config h (m + 2) F ∧ TemEstado m F s}

/-- Grau que a casa já tem, em coordenadas locais (colunas velhas = 0 e 1). -/
def grauVelho {h : ℕ} (s : Estado h) (u : Casa) : ℕ :=
  if hu : u.1 < h ∧ u.2 < 2 then (s.1 (⟨u.1, hu.1⟩, ⟨u.2, hu.2⟩)).val else 0

/-- Arestas novas: lances do cavalo nas colunas locais 0..b+1 com ponta em coluna ≥ 2. -/
def Novas (h b : ℕ) (E : Arestas) : Prop :=
  ∀ u v : Casa, s(u, v) ∈ E →
    KMove u.1 u.2 v.1 v.2 ∧ u.1 < h ∧ u.2 < 2 + b ∧ (2 ≤ u.2 ∨ 2 ≤ v.2)

/-- Grafo contraído: cada caminho velho vira uma aresta entre as suas pontas. -/
def contrai {h : ℕ} (s : Estado h) (E : Arestas) : Arestas :=
  s.2.image (Sym2.map (pos 0)) ∪ E

/-- As arestas `E` levam o estado `s` ao estado `t`, acrescentando uma coluna. -/
def Passo {h : ℕ} (s : Estado h) (E : Arestas) (t : Estado h) : Prop :=
  Novas h 1 E ∧
  (∀ u, grauVelho s u + deg E u ≤ 2) ∧
  (∀ r, r < h → grauVelho s (r, 0) + deg E (r, 0) = 2) ∧
  (SimpleGraph.fromEdgeSet (contrai s E : Set (Sym2 Casa))).IsAcyclic ∧
  (∀ x, (t.1 x).val = grauVelho s (pos 1 x) + deg E (pos 1 x)) ∧
  ∀ x y, s(x, y) ∈ t.2 ↔
    x ≠ y ∧ (t.1 x).val = 1 ∧ (t.1 y).val = 1 ∧ Rch (contrai s E) (pos 1 x) (pos 1 y)

/-- Matriz de transferência de uma coluna. -/
noncomputable def T {h : ℕ} (s t : Estado h) : ℕ := Nat.card {E : Arestas // Passo s E t}

/-- As arestas `C`, em `b` colunas novas, fecham em um único ciclo toda configuração de
    estado `s`: todo grau fica 2 e o grafo contraído é conexo (fora das casas velhas já cheias). -/
def Fecha {h : ℕ} (s : Estado h) (b : ℕ) (C : Arestas) : Prop :=
  Novas h b C ∧
  (∀ r c, r < h → c < 2 + b → grauVelho s (r, c) + deg C (r, c) = 2) ∧
  ∀ u v : Casa, u.1 < h → u.2 < 2 + b → v.1 < h → v.2 < 2 + b →
    grauVelho s u ≠ 2 → grauVelho s v ≠ 2 → Rch (contrai s C) u v

/-- Certificado de Collatz–Wielandt para a faixa de altura `h`, com μ = P/Q por duas colunas. -/
structure Certificado (h a b P Q : ℕ) where
  x : Estado h → ℕ
  /-- (a) todo estado do suporte é alcançado na largura `a + 2`. -/
  alcanca : ∀ s, x s ≠ 0 → 1 ≤ v h a s
  /-- (b) `Q · xT² ≥ P · x`. -/
  cresce : ∀ t, P * x t ≤ Q * ∑ u, (∑ s, x s * T s u) * T u t
  /-- (c) um estado do suporte fecha com `b` colunas. -/
  s₀ : Estado h
  s₀_pos : x s₀ ≠ 0
  C : Arestas
  fecha : Fecha s₀ b C

end KnightTour.TeoremaA
