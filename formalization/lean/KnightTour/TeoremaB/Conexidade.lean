/-
  TeoremaB/Conexidade.lean — Lema 6 da nota (moldura): o grafo das fusões é conexo.

  Roteiro da nota, seção "Existence of the limit". Cada parte tem uma peça raiz:
  F e G: [8,14) de F₂ e G₂; T e B: [u−2,u+4) de T₂ e B₂. Mostra-se que toda peça se liga a
  uma raiz e que as raízes se ligam entre si. Os lados F/G são tratados por um só lema
  (`Lado`), e as escadas T/B por outro (`Deitada`).
-/
import KnightTour.TeoremaB.Defs

namespace KnightTour.TeoremaB

open KnightTour.Gluing

namespace Conexidade

/-! ### Segmentos -/

lemma seg_ate {C : ℕ → Prop} (b : ℕ) : ∀ a, C a → a < b → C b → ∃ a', a ≤ a' ∧ Seg C a' b := by
  intro a ha hab hb
  generalize hd : b - a = d
  induction d using Nat.strong_induction_on generalizing a with
  | _ d ih =>
    by_cases h : ∃ x, a < x ∧ x < b ∧ C x
    · obtain ⟨x, h1, h2, h3⟩ := h
      obtain ⟨a', h4, h5⟩ := ih (b - x) (by omega) x h3 h2 rfl
      exact ⟨a', by omega, h5⟩
    · push_neg at h
      exact ⟨a, le_rfl, hab, ha, hb, h⟩

lemma seg_desde {C : ℕ → Prop} (a : ℕ) : ∀ b, C b → a < b → C a → ∃ b', b' ≤ b ∧ Seg C a b' := by
  intro b
  induction b using Nat.strong_induction_on with
  | _ b ih =>
    intro hb hab ha
    by_cases h : ∃ x, a < x ∧ x < b ∧ C x
    · obtain ⟨x, h1, h2, h3⟩ := h
      obtain ⟨b', h4, h5⟩ := ih x h2 h3 h1 ha
      exact ⟨b', by omega, h5⟩
    · push_neg at h
      exact ⟨b, le_rfl, hab, ha, hb, h⟩

/-- Um corte à direita do início fica no fim ou depois dele. -/
lemma fim_le {C : ℕ → Prop} {a b x : ℕ} (s : Seg C a b) (hx : C x) (h : a < x) : b ≤ x := by
  by_contra h'
  exact s.2.2.2 x h (by omega) hx

/-- Um corte à esquerda do fim fica no início ou antes dele. -/
lemma le_ini {C : ℕ → Prop} {a b x : ℕ} (s : Seg C a b) (hx : C x) (h : x < b) : x ≤ a := by
  by_contra h'
  exact s.2.2.2 x (by omega) h hx

lemma cutPair_symm {a b a' b' : ℕ} (h : CutPair a b a' b') : CutPair a' b' a b := Or.symm h

lemma fus_symm {P Q : Rect} (h : Fus P Q) : Fus Q P := by
  rcases h with ⟨h, c⟩ | ⟨h, c⟩ | ⟨h, c⟩ | ⟨h, c⟩
  · exact Or.inr (Or.inl ⟨h, cutPair_symm c⟩)
  · exact Or.inl ⟨h, cutPair_symm c⟩
  · exact Or.inr (Or.inr (Or.inr ⟨h, cutPair_symm c⟩))
  · exact Or.inr (Or.inr (Or.inl ⟨h, cutPair_symm c⟩))

/-! ### A relação de ligação -/

/-- Ligação por uma sequência de fusões entre peças. -/
def Con (F : Frame) : Rect → Rect → Prop :=
  Relation.ReflTransGen (fun A B => F.IsPiece A ∧ F.IsPiece B ∧ Fus A B)

variable {F : Frame}

lemma Con.trans {P Q R : Rect} (h : Con F P Q) (h' : Con F Q R) : Con F P R :=
  Relation.ReflTransGen.trans h h'

lemma Con.symm {P Q : Rect} (h : Con F P Q) : Con F Q P :=
  Relation.ReflTransGen.symmetric (fun _ _ ⟨a, b, c⟩ => ⟨b, a, fus_symm c⟩) h

lemma Con.refl (P : Rect) : Con F P P := Relation.ReflTransGen.refl

lemma Con.of {P Q : Rect} (hP : F.IsPiece P) (hQ : F.IsPiece Q) (h : Fus P Q) : Con F P Q :=
  Relation.ReflTransGen.single ⟨hP, hQ, h⟩

/-! ### Fatos numéricos -/

lemma hW (F : Frame) : F.W = F.n - 24 := rfl
lemma hY (F : Frame) : F.Y = 12 + F.K * F.h := rfl

lemma h_le (F : Frame) : F.h ≤ F.K * F.h := Nat.le_mul_of_pos_left _ F.hK

lemma L_le (F : Frame) : F.L ≤ F.J * F.L := Nat.le_mul_of_pos_left _ F.hJ

lemma faixa_le {k : ℕ} (hk : k < F.K) : k * F.h + F.h ≤ F.K * F.h := by
  have := Nat.mul_le_mul_right F.h (show k + 1 ≤ F.K from hk)
  rwa [Nat.succ_mul] at this

/-! ### Escadas laterais (F e G) -/

/-- Um dos dois lados da moldura: `po`, `pi` são as peças das fileiras externa e interna, e
    `toca Q` diz que `Q` encosta na fileira interna pelo lado do interior. -/
structure Lado (F : Frame) (po pi : ℕ → ℕ → Rect) (toca : Rect → Prop) : Prop where
  oi : ∀ {a b a' b'}, Seg F.C1 a b → Seg F.C2 a' b' → CutPair a b a' b' →
    Con F (po a b) (pi a' b')
  it : ∀ {a b Q}, Seg F.C2 a b → F.IsPiece Q → toca Q → CutPair a b Q.r0 Q.r1 →
    Con F (pi a b) Q

lemma ladoF (F : Frame) :
    Lado F (fun a b => ⟨a, b, 0, 6⟩) (fun a b => ⟨a, b, 6, 12⟩) (fun Q => Q.c0 = 12) where
  oi s s' c := Con.of (.f1 s) (.f2 s') (Or.inl ⟨rfl, c⟩)
  it s hQ t c := Con.of (.f2 s) hQ (Or.inl ⟨t.symm, c⟩)

lemma ladoG (F : Frame) :
    Lado F (fun a b => ⟨a, b, F.n - 6, F.n⟩) (fun a b => ⟨a, b, F.n - 12, F.n - 6⟩)
      (fun Q => Q.c1 = F.n - 12) where
  oi s s' c := Con.of (.g1 s) (.g2 s') (Or.inr (Or.inl ⟨rfl, c⟩))
  it s hQ t c := Con.of (.g2 s) hQ (Or.inr (Or.inl ⟨t, c⟩))

lemma c2_le (F : Frame) {x : ℕ} (h : F.C2 x) : x ≤ F.n := by
  rcases F.c2_range x h with h | h | h <;> omega

/-- `[8,14)` é uma peça de F₂. -/
lemma segRaiz (F : Frame) : Seg F.C2 8 14 := by
  have h1 := F.hrows; have h2 := F.hs2; have h3 := h_le F; have h4 := F.hh
  obtain ⟨g, hg, h5, h6⟩ := F.c2_next 8 F.c2_8 le_rfl (by omega)
  have : g = 6 := by
    by_contra hne
    exact h6 14 (by omega) (by omega) F.c2_14
  subst this
  exact ⟨by omega, F.c2_8, F.c2_14, h6⟩

/-- Lacunas da fileira interna, no trecho da escada. -/
lemma gap {a b : ℕ} (s : Seg F.C2 a b) (ha : 8 ≤ a) (hb : b ≤ F.n - F.s1 - 2) :
    b = a + 6 ∨ b = a + 8 := by
  have h0 := s.1
  obtain ⟨g, hg, h5, h6⟩ := F.c2_next a s.2.1 ha (by omega)
  have h1 := fim_le s h5 (by omega)
  have h2 : a + g ≤ b := by
    by_contra h
    exact h6 b h0 (by omega) s.2.2.1
  omega

/-- A peça externa entre os cortes `a+4` e `b+4`. -/
lemma segC1 {a b : ℕ} (s : Seg F.C2 a b) (ha : 8 ≤ a) (hb : b + 4 < F.n - F.s1 - 2) :
    Seg F.C1 (a + 4) (b + 4) := by
  have h0 := s.1
  refine ⟨by omega, Or.inr (Or.inr ⟨by omega, by omega, by simpa using s.2.1⟩),
    Or.inr (Or.inr ⟨by omega, hb, by simpa using s.2.2.1⟩), ?_⟩
  intro x h1 h2 h3
  rcases h3 with h | h | ⟨_, _, h⟩
  · omega
  · omega
  · exact s.2.2.2 (x - 4) (by omega) (by omega) h

section
variable {po pi : ℕ → ℕ → Rect} {toca : Rect → Prop}

/-- Escada, fileira interna: toda peça entre o primeiro e o último corte se liga à raiz. -/
lemma Lado.inner (l : Lado F po pi toca) : ∀ a b, Seg F.C2 a b → 8 ≤ a → b ≤ F.n - F.s1 - 2 →
    Con F (pi a b) (pi 8 14) := by
  intro a
  induction a using Nat.strong_induction_on with
  | _ a ih =>
    intro b s ha hb
    have hab := s.1
    by_cases h8 : a = 8
    · subst h8
      have h1 := fim_le s F.c2_14 (by omega)
      have h2 := gap s ha hb
      have : b = 14 := by omega
      subst this
      exact Con.refl _
    · obtain ⟨a0, h0, s0⟩ := seg_ate a 8 F.c2_8 (by omega) s.2.1
      have hl := s0.1
      have g0 := gap s0 h0 (by omega)
      have g1 := gap s ha hb
      have so := segC1 s0 h0 (by omega)
      have c0 := l.oi so s0 (Or.inr (by omega))
      have c1 := l.oi so s (Or.inl (by omega))
      exact c1.symm.trans (c0.trans (ih a0 hl a s0 h0 (by omega)))

/-- Escada, fileira externa. -/
lemma Lado.outer (l : Lado F po pi toca) {a b : ℕ} (s : Seg F.C1 a b) :
    Con F (po a b) (pi 8 14) := by
  have hr := F.hrows; have h2 := F.hs2; have h3 := h_le F; have h4 := F.hh
  have hab := s.1
  have hbn : b ≤ F.n := by rcases s.2.2.1 with h | h | h <;> omega
  rcases s.2.1 with h | h | ⟨h5, h6, h7⟩
  · subst h
    have h12 : F.C1 12 := Or.inr (Or.inr ⟨le_rfl, by omega, F.c2_8⟩)
    have h13 := fim_le s h12 (by omega)
    have : b = 12 := by
      rcases s.2.2.1 with h | h | h <;> omega
    subst this
    exact l.oi s (segRaiz F) (Or.inl (by omega))
  · omega
  · obtain ⟨b', hb', s'⟩ := seg_desde (a - 4) _ F.c2_last (by omega) h7
    have g := gap s' (by omega) hb'
    exact (l.oi s s' (Or.inr (by omega))).trans (l.inner _ _ s' (by omega) hb')

/-- Uma peça que encosta no lado e tem um corte de F₂ a distância 2 ou 4 de uma ponta, por
    dentro, liga-se à raiz do lado (observação 3 da nota: a peça de F₂ não é ponta). -/
lemma Lado.corte (l : Lado F po pi toca) {Q : Rect} (hQ : F.IsPiece Q) (t : toca Q)
    (h0 : 12 ≤ Q.r0) (h1 : Q.r1 ≤ F.n - F.s1)
    (h5 : Q.r0 + 6 ≤ Q.r1)
    (h : F.C2 (Q.r0 + 2) ∨ F.C2 (Q.r0 + 4) ∨ F.C2 (Q.r1 - 2) ∨ F.C2 (Q.r1 - 4))
    (h2 : F.C2 (Q.r0 + 2) ∨ F.C2 (Q.r0 + 4) ∨ Q.r1 < F.n - F.s1) :
    Con F Q (pi 8 14) := by
  have fimem : ∀ c, F.C2 c → (c = Q.r0 + 2 ∨ c = Q.r0 + 4) → Con F Q (pi 8 14) := by
    intro c hc hcc
    obtain ⟨a, ha, s⟩ := seg_ate c 8 F.c2_8 (by omega) hc
    exact (l.it s hQ t (Or.inl (by omega))).symm.trans (l.inner _ _ s ha (by omega))
  have iniem : ∀ c, F.C2 c → Q.r1 < F.n - F.s1 → (c = Q.r1 - 2 ∨ c = Q.r1 - 4) →
      Con F Q (pi 8 14) := by
    intro c hc hlt hcc
    obtain ⟨b, hb, s⟩ := seg_desde c _ F.c2_last (by omega) hc
    exact (l.it s hQ t (Or.inr (by omega))).symm.trans (l.inner _ _ s (by omega) hb)
  rcases h2 with h2 | h2 | h2
  · exact fimem _ h2 (Or.inl rfl)
  · exact fimem _ h2 (Or.inr rfl)
  · rcases h with h | h | h | h
    · exact fimem _ h (Or.inl rfl)
    · exact fimem _ h (Or.inr rfl)
    · exact iniem _ h h2 (Or.inl rfl)
    · exact iniem _ h h2 (Or.inr rfl)

/-- Item 5, embaixo: peça de B₂ que encosta no lado. -/
lemma Lado.baixo (l : Lado F po pi toca) {Q : Rect} (hQ : F.IsPiece Q) (t : toca Q)
    (h0 : Q.r0 = F.Y) (h1 : Q.r1 = F.Y + F.s2) : Con F Q (pi 8 14) := by
  have hr := F.hrows; have h2 := F.hs2; have hy := hY F
  have hb := F.c2_bottom
  rw [← hy, ← h0] at hb
  exact l.corte hQ t (by omega) (by omega) (by omega)
    (by rcases hb with h | h <;> simp [h]) (by rcases hb with h | h <;> simp [h])

/-- Item 6: peça de uma faixa que encosta no lado. -/
lemma Lado.faixa (l : Lado F po pi toca) {Q : Rect} {k : ℕ} (hk : k < F.K) (hQ : F.IsPiece Q)
    (t : toca Q) (h0 : Q.r0 = 12 + k * F.h) (h1 : Q.r1 = 12 + k * F.h + F.h) :
    Con F Q (pi 8 14) := by
  have hr := F.hrows; have h2 := F.hs2; have h3 := faixa_le hk; have h4 := F.hh
  have hd := F.c2_dead k hk
  rw [← h1, ← h0] at hd
  exact l.corte hQ t (by omega) (by omega) (by omega) hd (Or.inr (Or.inr (by omega)))

/-- Toda peça da fileira interna, dadas as peças de T₂ e B₂ que encostam no lado. -/
lemma Lado.todas (l : Lado F po pi toca) {Q Q' : Rect}
    (hQ : F.IsPiece Q) (t : toca Q) (h0 : Q.r0 = 6) (h1 : Q.r1 = 12)
    (hQ' : F.IsPiece Q') (t' : toca Q') (h0' : Q'.r0 = F.Y) (h1' : Q'.r1 = F.Y + F.s2)
    {a b : ℕ} (s : Seg F.C2 a b) : Con F (pi a b) (pi 8 14) := by
  have hr := F.hrows; have h2 := F.hs2; have h3 := h_le F; have h4 := F.hh; have hy := hY F
  have hab := s.1
  have hbn := c2_le F s.2.2.1
  rcases F.c2_range a s.2.1 with h | h | h
  · subst h
    have h5 := fim_le s F.c2_8 (by omega)
    have : b = 8 := by
      rcases F.c2_range b s.2.2.1 with h | h | h <;> omega
    subst this
    exact (l.it s hQ t (Or.inl (by omega))).trans
      (l.it (segRaiz F) hQ t (Or.inr (by omega))).symm
  · by_cases hM : a = F.n - F.s1 - 2
    · exact (l.it s hQ' t' (Or.inr (by omega))).trans (l.baixo hQ' t' h0' h1')
    · exact l.inner _ _ s h.1 (fim_le s F.c2_last (by omega))
  · omega

end

/-! ### Escadas de cima e de baixo (T e B) -/

/-- Uma das escadas horizontais; `toca Q` diz que `Q` encosta na fileira interna pelo lado
    dos blocos. Coordenadas de coluna relativas à coluna 12. -/
structure Deitada (F : Frame) (po pi : ℕ → ℕ → Rect) (toca : Rect → Prop) : Prop where
  oi : ∀ {a b a' b'}, Seg F.D1 a b → Seg F.D2 a' b' → CutPair a b a' b' →
    Con F (po a b) (pi a' b')
  it : ∀ {a b a' b' Q}, Seg F.D2 a b → F.IsPiece Q → toca Q → Q.c0 = 12 + a' → Q.c1 = 12 + b' →
    CutPair a b a' b' → Con F (pi a b) Q

lemma cutPair_add {a b a' b' : ℕ} (c : CutPair a b a' b') :
    CutPair (12 + a) (12 + b) (12 + a') (12 + b') := by
  unfold CutPair at *; omega

lemma deitadaT (F : Frame) :
    Deitada F (fun a b => ⟨0, 6, 12 + a, 12 + b⟩) (fun a b => ⟨6, 12, 12 + a, 12 + b⟩)
      (fun Q => Q.r0 = 12) where
  oi s s' c := Con.of (.t1 s) (.t2 s') (Or.inr (Or.inr (Or.inl ⟨rfl, cutPair_add c⟩)))
  it s hQ t h h' c := Con.of (.t2 s) hQ
    (Or.inr (Or.inr (Or.inl ⟨t.symm, by rw [h, h']; exact cutPair_add c⟩)))

lemma deitadaB (F : Frame) :
    Deitada F (fun a b => ⟨F.Y + F.s2, F.n, 12 + a, 12 + b⟩)
      (fun a b => ⟨F.Y, F.Y + F.s2, 12 + a, 12 + b⟩) (fun Q => Q.r1 = F.Y) where
  oi s s' c := Con.of (.b1 s) (.b2 s') (Or.inr (Or.inr (Or.inr ⟨rfl, cutPair_add c⟩)))
  it s hQ t h h' c := Con.of (.b2 s) hQ
    (Or.inr (Or.inr (Or.inr ⟨t, by rw [h, h']; exact cutPair_add c⟩)))

/-- `W ≥ u + J L + 10` e `W ≡ u − 2 (mod 6)` (observação 2 da nota). -/
lemma W_facts (F : Frame) : F.u + F.J * F.L + 10 ≤ F.W ∧ (F.W + 2) % 6 = F.u % 6 := by
  have := F.hJW; have := F.hu6; have := hW F
  omega

lemma segD2 {a : ℕ} (h1 : F.u ≤ a + 2) (h2 : a + 12 ≤ F.W) (h3 : (a + 2) % 6 = F.u % 6) :
    Seg F.D2 a (a + 6) := by
  have := F.hu8
  refine ⟨by omega, Or.inr (Or.inr ⟨h1, by omega, h3⟩),
    Or.inr (Or.inr ⟨by omega, by omega, by omega⟩), ?_⟩
  intro x h4 h5 h6
  rcases h6 with h | h | h <;> omega

lemma segD1 {a : ℕ} (h1 : F.u ≤ a) (h2 : a + 16 ≤ F.W) (h3 : a % 6 = F.u % 6) :
    Seg F.D1 a (a + 6) := by
  have := F.hu8
  refine ⟨by omega, Or.inr (Or.inr ⟨h1, by omega, h3⟩),
    Or.inr (Or.inr ⟨by omega, by omega, by omega⟩), ?_⟩
  intro x h4 h5 h6
  rcases h6 with h | h | h <;> omega

/-- Primeira peça de T₂ e B₂. -/
lemma segD2_ini (F : Frame) : Seg F.D2 0 (F.u - 2) := by
  have := F.hu8; have := W_facts F
  refine ⟨by omega, Or.inl rfl, Or.inr (Or.inr ⟨by omega, by omega, by omega⟩), ?_⟩
  intro x h4 h5 h6
  rcases h6 with h | h | h <;> omega

/-- Última peça de T₂ e B₂. -/
lemma segD2_fim (F : Frame) : Seg F.D2 (F.W - 6) F.W := by
  have := F.hu8; have := W_facts F
  refine ⟨by omega, Or.inr (Or.inr ⟨by omega, by omega, by omega⟩), Or.inr (Or.inl rfl), ?_⟩
  intro x h4 h5 h6
  rcases h6 with h | h | h <;> omega

lemma segD2_raiz (F : Frame) : Seg F.D2 (F.u - 2) (F.u + 4) := by
  have h1 := F.hu8; have h2 := W_facts F; have h3 := L_le F; have h4 := F.hL
  have := segD2 (F := F) (a := F.u - 2) (by omega) (by omega) (by omega)
  rwa [show F.u - 2 + 6 = F.u + 4 by omega] at this

/-- As peças de T₂ e B₂: a primeira, a última, ou uma de largura 6 no trecho da escada. -/
lemma casosD2 {a b : ℕ} (s : Seg F.D2 a b) :
    (a = 0 ∧ b = F.u - 2) ∨ (a = F.W - 6 ∧ b = F.W) ∨
      (b = a + 6 ∧ F.u ≤ a + 2 ∧ a + 12 ≤ F.W ∧ (a + 2) % 6 = F.u % 6) := by
  have h1 := F.hu8; have h2 := W_facts F
  have hab := s.1
  have hbW : b ≤ F.W := by rcases s.2.2.1 with h | h | h <;> omega
  rcases s.2.1 with h | h | h
  · subst h
    have h5 := fim_le s (segD2_ini F).2.2.1 (by omega)
    left
    rcases s.2.2.1 with h | h | h <;> omega
  · omega
  · by_cases h6 : a + 12 ≤ F.W
    · have h5 := fim_le s (segD2 h.1 h6 h.2.2).2.2.1 (by omega)
      right; right
      rcases s.2.2.1 with h | h | h <;> omega
    · right; left
      rcases s.2.2.1 with h | h | h <;> omega

section
variable {po pi : ℕ → ℕ → Rect} {toca : Rect → Prop}

lemma Deitada.inner (l : Deitada F po pi toca) : ∀ a, F.u ≤ a + 2 → a + 12 ≤ F.W →
    (a + 2) % 6 = F.u % 6 → Con F (pi a (a + 6)) (pi (F.u - 2) (F.u + 4)) := by
  intro a
  have h8 := F.hu8
  induction a using Nat.strong_induction_on with
  | _ a ih =>
    intro h1 h2 h3
    by_cases h : a = F.u - 2
    · rw [show a + 6 = F.u + 4 by omega, h]
      exact Con.refl _
    · have s0 := segD2 (F := F) (a := a - 6) (by omega) (by omega) (by omega)
      have s := segD2 h1 h2 h3
      have so := segD1 (F := F) (a := a - 4) (by omega) (by omega) (by omega)
      have c0 := l.oi so s0 (Or.inr (by omega))
      have c1 := l.oi so s (Or.inl (by omega))
      exact c1.symm.trans (c0.trans (ih (a - 6) (by omega) (by omega) (by omega) (by omega)))

lemma Deitada.outer (l : Deitada F po pi toca) {a b : ℕ} (s : Seg F.D1 a b) :
    Con F (po a b) (pi (F.u - 2) (F.u + 4)) := by
  have h1 := F.hu8; have h2 := W_facts F
  have hab := s.1
  have hbW : b ≤ F.W := by rcases s.2.2.1 with h | h | h <;> omega
  rcases s.2.1 with h | h | h
  · subst h
    have h5 := fim_le s (x := F.u) (Or.inr (Or.inr ⟨le_rfl, by omega, rfl⟩)) (by omega)
    have : b = F.u := by rcases s.2.2.1 with h | h | h <;> omega
    exact l.oi s (segD2_raiz F) (Or.inl (by omega))
  · omega
  · have s' := segD2 (F := F) (a := a - 2) (by omega) (by omega) (by omega)
    exact (l.oi s s' (Or.inr (by omega))).trans
      (l.inner _ (by omega) (by omega) (by omega))

end

/-! ### Faixas de blocos -/

/-- Cortes da faixa `k`, numerados de `0` a `J+2`. -/
def q (F : Frame) (k i : ℕ) : ℕ :=
  if i = 0 then 0 else if i ≤ F.J + 1 then F.u + (i - 1) * F.L + 2 * (k % 2) else F.W

lemma q_zero (k : ℕ) : q F k 0 = 0 := rfl

lemma q_succ (k : ℕ) {j : ℕ} (h : j ≤ F.J) : q F k (j + 1) = F.u + j * F.L + 2 * (k % 2) := by
  simp [q, h]

lemma q_fim (k : ℕ) : q F k (F.J + 1 + 1) = F.W := by simp [q]

lemma jL_le {j : ℕ} (h : j ≤ F.J) : j * F.L ≤ F.J * F.L := Nat.mul_le_mul_right _ h

lemma segBd (k : ℕ) {i : ℕ} (hi : i ≤ F.J + 1) : Seg (F.Bd k) (q F k i) (q F k (i + 1)) := by
  have h8 := F.hu8; have hw := W_facts F; have hL := F.hL
  have hq : ∀ i ≤ F.J + 2, F.Bd k (q F k i) := by
    intro i hi
    rcases i with _ | j
    · exact Or.inl rfl
    · by_cases hj : j ≤ F.J
      · exact Or.inr (Or.inr ⟨j, hj, q_succ k hj⟩)
      · obtain rfl : j = F.J + 1 := by omega
        exact Or.inr (Or.inl (q_fim k))
  refine ⟨?_, hq i (by omega), hq (i + 1) (by omega), ?_⟩
  · rcases i with _ | j
    · rw [q_zero, q_succ k (Nat.zero_le _)]; omega
    · rw [q_succ k (show j ≤ F.J by omega)]
      by_cases hj : j + 1 ≤ F.J
      · rw [q_succ k hj, Nat.succ_mul j]; omega
      · obtain rfl : j = F.J := by omega
        rw [q_fim]; omega
  · rintro x h1 h2 (h | h | ⟨m, hm, h⟩)
    · omega
    · have : q F k (i + 1) ≤ F.W := by
        by_cases hj : i ≤ F.J
        · have := jL_le hj
          rw [q_succ k hj]; omega
        · obtain rfl : i = F.J + 1 := by omega
          rw [q_fim]
      omega
    · subst h
      rcases i with _ | j
      · rw [q_succ k (Nat.zero_le _)] at h2; omega
      · rw [q_succ k (show j ≤ F.J by omega)] at h1
        have hjm : j < m := by
          by_contra hc
          have := Nat.mul_le_mul_right F.L (show m ≤ j by omega)
          omega
        rw [q_succ k (show j + 1 ≤ F.J by omega)] at h2
        have := Nat.mul_le_mul_right F.L (show j + 1 ≤ m from hjm)
        omega

/-- Todo segmento da faixa é um dos `J+2` numerados. -/
lemma casosBd {k a b : ℕ} (s : Seg (F.Bd k) a b) :
    ∃ i ≤ F.J + 1, a = q F k i ∧ b = q F k (i + 1) := by
  have hw := W_facts F
  have key : ∃ i ≤ F.J + 1, a = q F k i := by
    rcases s.2.1 with h | h | ⟨j, hj, h⟩
    · exact ⟨0, by omega, h⟩
    · have hab := s.1
      have : b ≤ F.W := by
        rcases s.2.2.1 with h | h | ⟨j, hj, h⟩
        · omega
        · omega
        · have := jL_le hj; omega
      omega
    · exact ⟨j + 1, by omega, by rw [q_succ k hj, h]⟩
  obtain ⟨i, hi, rfl⟩ := key
  have s' := segBd (F := F) k hi
  exact ⟨i, hi, rfl, le_antisymm (fim_le s s'.2.2.1 s'.1) (fim_le s' s.2.2.1 s.1)⟩

/-- Peça `i` da faixa `k`. -/
def pc (F : Frame) (k i : ℕ) : Rect :=
  ⟨12 + k * F.h, 12 + k * F.h + F.h, 12 + q F k i, 12 + q F k (i + 1)⟩

lemma pc_piece {k i : ℕ} (hk : k < F.K) (hi : i ≤ F.J + 1) : F.IsPiece (pc F k i) :=
  .band hk (segBd k hi)

/-- Cadeia `C_j`: peça que começa em `x_j` nas faixas pares e a que termina em `x_j+2` nas
    ímpares. -/
lemma cadeia {j : ℕ} (hj : j ≤ F.J) : ∀ k, k < F.K →
    Con F (pc F k (j + 1 - k % 2)) (pc F 0 (j + 1)) := by
  intro k
  induction k with
  | zero => intro _; exact Con.refl _
  | succ k ih =>
    intro hk
    refine Con.trans (Con.symm ?_) (ih (by omega))
    refine Con.of (pc_piece (by omega) (by omega)) (pc_piece hk (by omega)) ?_
    refine Or.inr (Or.inr (Or.inl ⟨by simp only [pc]; rw [Nat.succ_mul]; omega, ?_⟩))
    simp only [pc]
    refine cutPair_add ?_
    rcases Nat.mod_two_eq_zero_or_one k with h | h
    · have h' : (k + 1) % 2 = 1 := by omega
      rw [h, h', Nat.sub_zero, Nat.add_sub_cancel, q_succ k hj, q_succ (k + 1) hj, h, h']
      exact Or.inr (Or.inl (by omega))
    · have h' : (k + 1) % 2 = 0 := by omega
      rw [h, h', Nat.sub_zero, Nat.add_sub_cancel, q_succ k hj, q_succ (k + 1) hj, h, h']
      exact Or.inl (Or.inl (by omega))

/-- Item 1: cada cadeia liga-se à escada T. No subcaso `jL ≡ 4` a peça de T₂ começa no corte,
    e usa-se corte ≤ W−12. -/
lemma cadeiaT {j : ℕ} (hj : j ≤ F.J) :
    Con F (pc F 0 (j + 1)) ⟨6, 12, 12 + (F.u - 2), 12 + (F.u + 4)⟩ := by
  have h8 := F.hu8; have hw := W_facts F; have hL := F.hL; have hL2 := F.hL2
  have hjL := jL_le hj
  have l := deitadaT F
  have hP : F.IsPiece (pc F 0 (j + 1)) := pc_piece F.hK (by omega)
  have e0 := q_succ (F := F) 0 hj
  have ht : (pc F 0 (j + 1)).r0 = 12 := by simp [pc]
  -- basta um corte `y` de T₂ que inicie peça `[y,y+6)` da escada com par de cortes
  have fecha : ∀ y, F.u ≤ y + 2 → y + 12 ≤ F.W → (y + 2) % 6 = F.u % 6 →
      CutPair y (y + 6) (q F 0 (j + 1)) (q F 0 (j + 1 + 1)) →
      Con F (pc F 0 (j + 1)) ⟨6, 12, 12 + (F.u - 2), 12 + (F.u + 4)⟩ := fun y h1 h2 h3 c =>
    (l.it (segD2 h1 h2 h3) hP ht rfl rfl c).symm.trans (l.inner y h1 h2 h3)
  have hpar : (j * F.L) % 2 = 0 := by rw [Nat.mul_mod, hL2]; simp
  have h3 : (j * F.L) % 6 = 0 ∨ (j * F.L) % 6 = 2 ∨ (j * F.L) % 6 = 4 := by omega
  rcases h3 with h | h | h
  · exact fecha (F.u + j * F.L - 2) (by omega) (by omega) (by omega)
      (Or.inl (Or.inr (by rw [e0]; omega)))
  · exact fecha (F.u + j * F.L - 4) (by omega) (by omega) (by omega)
      (Or.inl (Or.inl (by rw [e0]; omega)))
  · have hlt : j < F.J := by
      rcases Nat.lt_or_ge j F.J with h' | h'
      · exact h'
      · exact absurd (by rw [← h, le_antisymm hj h']) F.hJres
    have e1 := q_succ (F := F) 0 (show j + 1 ≤ F.J from hlt)
    have h5 := jL_le (F := F) (show j + 1 ≤ F.J from hlt)
    rw [Nat.succ_mul] at e1 h5
    have hL6 : F.L % 6 ≠ 0 := by
      intro h0
      rw [Nat.mul_mod, h0] at h
      simp at h
    have : F.L % 6 = 2 ∨ F.L % 6 = 4 := by omega
    rcases this with h' | h'
    · exact fecha (F.u + (j * F.L + F.L) - 2) (by omega) (by omega) (by omega)
        (Or.inr (Or.inl (by rw [e1]; omega)))
    · exact fecha (F.u + (j * F.L + F.L) - 4) (by omega) (by omega) (by omega)
        (Or.inr (Or.inr (by rw [e1]; omega)))

/-! ### Ligações entre as raízes -/

/-- Raiz de T. -/
abbrev rT (F : Frame) : Rect := ⟨6, 12, 12 + (F.u - 2), 12 + (F.u + 4)⟩
/-- Raiz de B. -/
abbrev rB (F : Frame) : Rect := ⟨F.Y, F.Y + F.s2, 12 + (F.u - 2), 12 + (F.u + 4)⟩
/-- Raiz de F. -/
abbrev rF : Rect := ⟨8, 14, 6, 12⟩
/-- Raiz de G. -/
abbrev rG (F : Frame) : Rect := ⟨8, 14, F.n - 12, F.n - 6⟩

lemma n_W (F : Frame) : 12 + F.W = F.n - 12 := by
  have := W_facts F; have := hW F; have := F.hu8
  omega

/-- A primeira peça de cada faixa encosta em F₂. -/
lemma pc_esq {k : ℕ} (hk : k < F.K) : Con F (pc F k 0) rF :=
  (ladoF F).faixa hk (pc_piece hk (by omega)) (by simp [pc, q_zero]) rfl rfl

/-- A última peça de cada faixa encosta em G₂. -/
lemma pc_dir {k : ℕ} (hk : k < F.K) : Con F (pc F k (F.J + 1)) (rG F) :=
  (ladoG F).faixa hk (pc_piece hk le_rfl) (by simp only [pc]; rw [q_fim, n_W]) rfl rfl

/-- Item 2. -/
lemma rF_rT (F : Frame) : Con F rF (rT F) := by
  have h8 := F.hu8
  refine (pc_esq F.hK).symm.trans (Con.symm ?_)
  exact (deitadaT F).it (segD2_raiz F) (pc_piece F.hK (by omega)) (by simp [pc]) rfl rfl
    (Or.inr (Or.inl (by rw [q_succ 0 (Nat.zero_le _)]; omega)))

/-- Item 3. -/
lemma rG_rT (F : Frame) : Con F (rG F) (rT F) :=
  (pc_dir F.hK).symm.trans (cadeiaT le_rfl)

/-- Item 4. -/
lemma rB_rT (F : Frame) : Con F (rB F) (rT F) := by
  have h8 := F.hu8; have hK := F.hK; have hy := hY F
  have hk : F.K - 1 < F.K := by omega
  refine Con.trans ?_ ((cadeia (Nat.zero_le _) _ hk).trans (cadeiaT (Nat.zero_le _)))
  have hr : (pc F (F.K - 1) (0 + 1 - (F.K - 1) % 2)).r1 = F.Y := by
    have : F.K * F.h = (F.K - 1) * F.h + F.h := by
      rw [← Nat.succ_mul]; congr 1; omega
    simp only [pc]; omega
  refine (deitadaB F).it (segD2_raiz F) (pc_piece hk (by omega)) hr rfl rfl ?_
  rcases Nat.mod_two_eq_zero_or_one (F.K - 1) with h | h
  · rw [h, Nat.sub_zero, q_succ _ (Nat.zero_le _), h]
    exact Or.inl (Or.inr (by omega))
  · rw [h, Nat.add_sub_cancel, q_succ _ (Nat.zero_le _), h]
    exact Or.inr (Or.inr (by omega))

/-- Toda peça se liga à raiz de T. -/
lemma toda (F : Frame) {P : Rect} (hP : F.IsPiece P) : Con F P (rT F) := by
  -- peças de T₂ e B₂ que encostam nos lados
  have t0 := Frame.IsPiece.t2 (segD2_ini F)
  have t1 := Frame.IsPiece.t2 (segD2_fim F)
  have b0 := Frame.IsPiece.b2 (segD2_ini F)
  have b1 := Frame.IsPiece.b2 (segD2_fim F)
  cases hP with
  | f1 s => exact ((ladoF F).outer s).trans (rF_rT F)
  | f2 s => exact ((ladoF F).todas t0 rfl rfl rfl b0 rfl rfl rfl s).trans (rF_rT F)
  | g1 s => exact ((ladoG F).outer s).trans (rG_rT F)
  | g2 s => exact ((ladoG F).todas t1 (n_W F) rfl rfl b1 (n_W F) rfl rfl s).trans (rG_rT F)
  | t1 s => exact (deitadaT F).outer s
  | b1 s => exact ((deitadaB F).outer s).trans (rB_rT F)
  | t2 s =>
    rcases casosD2 s with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩ | ⟨rfl, h1, h2, h3⟩
    · exact ((ladoF F).it (segRaiz F) t0 rfl (Or.inr (Or.inr rfl))).symm.trans (rF_rT F)
    · exact ((ladoG F).it (segRaiz F) t1 (n_W F) (Or.inr (Or.inr rfl))).symm.trans (rG_rT F)
    · exact (deitadaT F).inner _ h1 h2 h3
  | b2 s =>
    rcases casosD2 s with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩ | ⟨rfl, h1, h2, h3⟩
    · exact ((ladoF F).baixo b0 rfl rfl rfl).trans (rF_rT F)
    · exact ((ladoG F).baixo b1 (n_W F) rfl rfl).trans (rG_rT F)
    · exact ((deitadaB F).inner _ h1 h2 h3).trans (rB_rT F)
  | @band k a b hk s =>
    obtain ⟨i, hi, rfl, rfl⟩ := casosBd s
    change Con F (pc F k i) _
    rcases Nat.mod_two_eq_zero_or_one k with h | h
    · rcases i with _ | j
      · exact (pc_esq hk).trans (rF_rT F)
      · have c := cadeia (show j ≤ F.J by omega) k hk
        rw [h] at c
        exact c.trans (cadeiaT (by omega))
    · by_cases hj : i ≤ F.J
      · have c := cadeia hj k hk
        rw [h] at c
        exact c.trans (cadeiaT hj)
      · obtain rfl : i = F.J + 1 := by omega
        exact (pc_dir hk).trans (rG_rT F)

end Conexidade

/-- Lema 6 da nota (moldura): o grafo das fusões entre as peças é conexo. -/
theorem Frame.connected (F : Frame) :
    ∀ P Q, F.IsPiece P → F.IsPiece Q →
      Relation.ReflTransGen (fun A B => F.IsPiece A ∧ F.IsPiece B ∧ Fus A B) P Q :=
  fun _ _ hP hQ => (Conexidade.toda F hP).trans (Conexidade.toda F hQ).symm

end KnightTour.TeoremaB
