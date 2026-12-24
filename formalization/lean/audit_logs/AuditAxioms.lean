import KnightTour
/-! Auditoria: para cada teorema declarado em módulos `KnightTour.*`, imprime
    os axiomas de que depende (mesma rotina que `#print axioms`, `collectAxioms`).
    Saída TSV: modulo <TAB> teorema <TAB> axiomas (separados por vírgula). -/
open Lean Elab Command

run_cmd do
  let env ← getEnv
  let mut rows : Array String := #[]
  for (n, ci) in env.constants.toList do
    if n.isInternalDetail then continue
    let some idx := env.getModuleIdxFor? n | continue
    let modName := env.header.moduleNames[idx.toNat]!
    unless (`KnightTour).isPrefixOf modName do continue
    unless ci matches .thmInfo _ do continue
    let axs ← collectAxioms n
    let axs := axs.qsort (·.toString < ·.toString)
    rows := rows.push s!"{modName}\t{n}\t{String.intercalate "," (axs.toList.map toString)}"
  for r in rows.qsort (· < ·) do
    logInfo r
