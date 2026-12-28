/-
  TeoremaB/Defs.lean — definições da prova do Teorema B (moldura de escadas).

  Segue a nota v2, seção "Existence of the limit". Peças são retângulos semiabertos
  `[r0,r1) × [c0,c1)`. Uma fileira de peças é dada por um predicado de CORTES `C`;
  suas peças são os segmentos entre cortes consecutivos (`Seg C a b`).
-/
import KnightTour.Gluing

namespace KnightTour.TeoremaB

open KnightTour.Gluing

/-- Retângulo semiaberto `[r0,r1) × [c0,c1)`. -/
structure Rect where
  r0 : ℕ
  r1 : ℕ
  c0 : ℕ
  c1 : ℕ
  deriving DecidableEq

def Rect.Mem (P : Rect) (r c : ℕ) : Prop := P.r0 ≤ r ∧ r < P.r1 ∧ P.c0 ≤ c ∧ c < P.c1

/-- Dois segmentos `[a,b)` e `[a',b')`, um de cada lado de uma reta, têm um par de cortes a
    distância 2 ou 4, com ambos cobrindo o trecho entre eles (regra dos cortes). -/
def CutPair (a b a' b' : ℕ) : Prop :=
  (b = a' + 2 ∨ b = a' + 4) ∨ (b' = a + 2 ∨ b' = a + 4)

/-- `P` e `Q` se fundem por um losango entre arestas de canto. -/
def Fus (P Q : Rect) : Prop :=
  (P.c1 = Q.c0 ∧ CutPair P.r0 P.r1 Q.r0 Q.r1) ∨ (Q.c1 = P.c0 ∧ CutPair P.r0 P.r1 Q.r0 Q.r1) ∨
  (P.r1 = Q.r0 ∧ CutPair P.c0 P.c1 Q.c0 Q.c1) ∨ (Q.r1 = P.r0 ∧ CutPair P.c0 P.c1 Q.c0 Q.c1)

/-- `T` é uma partição do tabuleiro `n × n` em retângulos de lados ≥ 5. -/
structure IsTiling (n : ℕ) (T : Finset Rect) : Prop where
  size : ∀ P ∈ T, P.r0 + 5 ≤ P.r1 ∧ P.c0 + 5 ≤ P.c1
  sub : ∀ P ∈ T, P.r1 ≤ n ∧ P.c1 ≤ n
  cover : ∀ r c, r < n → c < n → ∃! P, P ∈ T ∧ P.Mem r c

def Linked (T : Finset Rect) (P Q : Rect) : Prop := P ∈ T ∧ Q ∈ T ∧ Fus P Q

/-- Segmento entre dois cortes consecutivos. -/
def Seg (C : ℕ → Prop) (a b : ℕ) : Prop :=
  a < b ∧ C a ∧ C b ∧ ∀ x, a < x → x < b → ¬ C x

/-- Parâmetros da construção. `C2` são os cortes das escadas laterais internas (F₂ e G₂);
    os campos `c2_*` são tudo o que a prova da conexidade usa deles, para h par e h ímpar. -/
structure Frame where
  n : ℕ
  h : ℕ
  L : ℕ
  K : ℕ
  J : ℕ
  s1 : ℕ
  s2 : ℕ
  u : ℕ
  C2 : ℕ → Prop
  hn : n % 2 = 0
  hh : 6 ≤ h
  hL : 6 ≤ L
  hL2 : L % 2 = 0
  hK : 1 ≤ K
  hJ : 1 ≤ J
  hs1 : 6 ≤ s1
  hs2 : 6 ≤ s2
  hrows : n = 12 + K * h + s2 + s1
  hu8 : 8 ≤ u
  hu12 : u ≤ 12
  hu6 : (u + 4) % 6 = n % 6
  hJW : u + J * L + 34 ≤ n
  hJres : (J * L) % 6 ≠ 4
  c2_zero : C2 0
  c2_8 : C2 8
  c2_14 : C2 14
  c2_last : C2 (n - s1 - 2)
  c2_n : C2 n
  c2_range : ∀ x, C2 x → x = 0 ∨ (8 ≤ x ∧ x ≤ n - s1 - 2) ∨ x = n
  c2_next : ∀ a, C2 a → 8 ≤ a → a < n - s1 - 2 →
    ∃ g, (g = 6 ∨ g = 8) ∧ C2 (a + g) ∧ ∀ x, a < x → x < a + g → ¬ C2 x
  c2_dead : ∀ k, k < K → C2 (12 + k * h + 2) ∨ C2 (12 + k * h + 4) ∨
    C2 (12 + k * h + h - 2) ∨ C2 (12 + k * h + h - 4)
  c2_bottom : C2 (12 + K * h + 2) ∨ C2 (12 + K * h + 4)

namespace Frame

variable (F : Frame)

/-- Largura do interior. -/
def W : ℕ := F.n - 24
/-- Primeira linha de B₂. -/
def Y : ℕ := 12 + F.K * F.h

/-- Cortes de F₁ e G₁: os de F₂ mais 4, sem o último. -/
def C1 (x : ℕ) : Prop := x = 0 ∨ x = F.n ∨ (12 ≤ x ∧ x < F.n - F.s1 - 2 ∧ F.C2 (x - 4))
/-- Cortes de T₂ e B₂ (relativos à coluna 12). -/
def D2 (y : ℕ) : Prop :=
  y = 0 ∨ y = F.W ∨ (F.u ≤ y + 2 ∧ y + 6 ≤ F.W ∧ (y + 2) % 6 = F.u % 6)
/-- Cortes de T₁ e B₁ (relativos à coluna 12). -/
def D1 (y : ℕ) : Prop := y = 0 ∨ y = F.W ∨ (F.u ≤ y ∧ y + 10 ≤ F.W ∧ y % 6 = F.u % 6)
/-- Cortes da faixa de blocos `k` (relativos à coluna 12). -/
def Bd (k y : ℕ) : Prop := y = 0 ∨ y = F.W ∨ ∃ j ≤ F.J, y = F.u + j * F.L + 2 * (k % 2)

/-- As peças da construção. -/
inductive IsPiece : Rect → Prop
  | f1 {a b} : Seg F.C1 a b → IsPiece ⟨a, b, 0, 6⟩
  | f2 {a b} : Seg F.C2 a b → IsPiece ⟨a, b, 6, 12⟩
  | g2 {a b} : Seg F.C2 a b → IsPiece ⟨a, b, F.n - 12, F.n - 6⟩
  | g1 {a b} : Seg F.C1 a b → IsPiece ⟨a, b, F.n - 6, F.n⟩
  | t1 {a b} : Seg F.D1 a b → IsPiece ⟨0, 6, 12 + a, 12 + b⟩
  | t2 {a b} : Seg F.D2 a b → IsPiece ⟨6, 12, 12 + a, 12 + b⟩
  | band {k a b} : k < F.K → Seg (F.Bd k) a b →
      IsPiece ⟨12 + k * F.h, 12 + k * F.h + F.h, 12 + a, 12 + b⟩
  | b2 {a b} : Seg F.D2 a b → IsPiece ⟨F.Y, F.Y + F.s2, 12 + a, 12 + b⟩
  | b1 {a b} : Seg F.D1 a b → IsPiece ⟨F.Y + F.s2, F.n, 12 + a, 12 + b⟩

open Classical in
/-- O conjunto finito das peças. -/
noncomputable def tiles : Finset Rect :=
  (((Finset.range (F.n + 1) ×ˢ Finset.range (F.n + 1)) ×ˢ
    (Finset.range (F.n + 1) ×ˢ Finset.range (F.n + 1))).image
      (fun p => (⟨p.1.1, p.1.2, p.2.1, p.2.2⟩ : Rect))).filter F.IsPiece

end Frame

end KnightTour.TeoremaB
