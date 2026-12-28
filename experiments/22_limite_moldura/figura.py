"""Gera nota/fig_frame.tex (figura da moldura) a partir de construcao.py e moldura.py.

uso: python3 figura.py > ../../nota/fig_frame.tex
Pecas e ligacoes sao as da construcao real; nada e desenhado a mao, fora a ampliacao (b).
"""
import sys
from construcao import constroi
from moldura import valida_tiling, fusoes, arvore

n, h, L = map(int, sys.argv[1:4]) if len(sys.argv) > 3 else (66, 8, 10)
R, blocos = constroi(n, h, L)
F = fusoes(R)
assert valida_tiling(n, R)[0] and arvore(len(R), F)[1]
bloco = set(blocos)
s1 = next(s for s in (6, 8, 10) if (n - s) % 6 == 4)
Yf = max(r[1] for i, r in enumerate(R) if i in bloco)
K = (Yf - 12) // h
beta = min(R[i][2] for i in blocos) - 12


def classe(i):
    r0, r1, c0, c1 = R[i]
    if c1 <= 6: return 'F1'
    if c1 <= 12: return 'F2'
    if c0 >= n - 6: return 'G1'
    if c0 >= n - 12: return 'G2'
    if r1 <= 6: return 'T1'
    if r1 <= 12: return 'T2'
    if r0 >= n - s1: return 'B1'
    if r0 >= Yf: return 'B2'
    k = (r0 - 12) // h
    x = c0 - 12
    if k % 2 == 0:
        return 'A' if x == 0 else 'C%d' % ((x - beta) // L)
    if c1 == n - 12: return 'Z'
    return 'C0' if x == 0 else 'C%d' % ((x - beta - 2) // L + 1)


cl = [classe(i) for i in range(len(R))]
escadas = [{'F1', 'F2'}, {'G1', 'G2'}, {'T1', 'T2'}, {'B1', 'B2'}]
cor = {'F': 'blue!13', 'G': 'blue!13', 'T': 'teal!15', 'B': 'teal!15', 'A': 'black!14', 'Z': 'black!14'}


def tipo(i, j):
    if {cl[i], cl[j]} in escadas: return 'lad'
    if cl[i] == cl[j] and cl[i][0] == 'C': return 'chn'
    return 'lnk'


o = []
p = o.append
p('%% Gerado por experiments/22_limite_moldura/figura.py (n=%d, h=%d, L=%d). Nao editar a mao.' % (n, h, L))
p(r'''\begin{figure}[!t]
\centering
\begin{tikzpicture}[x=0.158cm, y=-0.158cm,
  pc/.style={draw=black!70, line width=0.4pt},
  lad/.style={draw=blue!65!black, line width=0.7pt},
  chn/.style={draw=orange!85!black, line width=1.5pt},
  lnk/.style={draw=red!80!black, line width=1.5pt, line cap=round}]''')
for i, (r0, r1, c0, c1) in enumerate(R):
    c = cl[i]
    f = cor.get(c[0]) or ('orange!14' if int(c[1:]) % 2 == 0 else 'orange!32')
    p(r'\draw[pc, fill=%s] (%d,%d) rectangle (%d,%d);' % (f, c0, r0, c1, r1))
conta = {'lad': 0, 'chn': 0, 'lnk': 0}
desenho = {'lad': [], 'chn': [], 'lnk': []}
for f in F:
    i, j = f[0], f[1]
    pts = f[4:8]
    my = sum(q[0] for q in pts) / 4 + .5
    mx = sum(q[1] for q in pts) / 4 + .5
    t = tipo(i, j)
    conta[t] += 1
    if t == 'lnk':
        vertical = R[i][3] == R[j][2] or R[j][3] == R[i][2]   # linha de corte vertical
        dx, dy = (1.5, 0) if vertical else (0, 1.5)
        desenho[t].append(r'\draw[lnk] (%.2f,%.2f) -- (%.2f,%.2f);' % (mx - dx, my - dy, mx + dx, my + dy))
    else:
        a, b = [((R[k][2] + R[k][3]) / 2, (R[k][0] + R[k][1]) / 2) for k in (i, j)]
        desenho[t].append(r'\draw[%s] (%.2f,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f);' % (t, *a, mx, my, *b))
for t in ('lad', 'chn', 'lnk'):
    o.extend(desenho[t])
J = max(int(c[1:]) for c in cl if c[0] == 'C')
for i, (r0, r1, c0, c1) in enumerate(R):
    k = (r0 - 12) // h
    if cl[i] in 'AZ':
        p(r'\node[font=\scriptsize] at (%.1f,%.1f) {$%s^{%d}$};' % ((c0 + c1) / 2, (r0 + r1) / 2, cl[i], k))
for j in range(J + 1):
    q = [r for i, r in enumerate(R) if cl[i] == 'C%d' % j and r[0] == 12][0]
    p(r'\node[font=\scriptsize, fill=white, inner sep=1pt] at (%.1f,%.1f) {$\mathcal C_{%d}$};' % ((q[2] + q[3]) / 2, 16, j))
for x, s in ((3, 'F_1'), (9, 'F_2'), (n - 9, 'G_2'), (n - 3, 'G_1')):
    p(r'\node[font=\scriptsize, above] at (%d,0) {$%s$};' % (x, s))
for y, s in [(3, '$T_1$'), (9, '$T_2$')] + [(12 + h * k + h / 2, 'band %d' % k) for k in range(K)] + [((Yf + n - s1) / 2, '$B_2$'), (n - s1 / 2, '$B_1$')]:
    p(r'\node[font=\scriptsize, left] at (0,%.1f) {%s};' % (y, s))
p(r'\node[font=\small] at (%d,%d) {(a) the frame and the bands};' % (n // 2, n + 3))


def zoom(oy, b, rot):
    """P (colunas 0..2, ultima linha 4) e Q (colunas 3..5, primeira linha b): regra do Lema dos cortes."""
    p(r'\begin{scope}[shift={(%d,%d)}, x=0.5cm, y=-0.5cm]' % (n + 8, oy))
    p(r'\fill[orange!14] (0,0) rectangle (3,5); \fill[orange!32] (3,%d) rectangle (6,7);' % b)
    p(r'\draw[black!25, line width=0.2pt] (0,0) grid (6,7);')
    p(r'\draw[line width=0.9pt] (3,0) -- (3,7) (0,5) -- (3,5) (3,%d) -- (6,%d);' % (b, b))
    P = [(2, 1), (4, 2)]
    Q = [(b, 3), (b + 2, 4)]
    c = lambda q: '(%.1f,%.1f)' % (q[1] + .5, q[0] + .5)
    for e in (P, Q):
        p(r'\draw[blue!70!black, densely dashed, line width=1.3pt] %s -- %s;' % (c(e[0]), c(e[1])))
    for u, v in zip(P, Q):
        assert sorted((abs(u[0] - v[0]), abs(u[1] - v[1]))) == [1, 2]
        p(r'\draw[red!80!black, line width=1.5pt] %s -- %s;' % (c(u), c(v)))
    for q in P + Q:
        p(r'\fill %s circle[radius=1.4pt];' % c(q))
    p(r'\node[font=\scriptsize] at (0.6,0.5) {$P$}; \node[font=\scriptsize] at (5.5,6.5) {$Q$};')
    p(r'\node[font=\scriptsize, left] at (0,5) {$a$}; \node[font=\scriptsize, right] at (6,%d) {$b$};' % b)
    p(r'\node[font=\scriptsize] at (3,7.6) {%s};' % rot)
    p(r'\end{scope}')


zoom(2, 3, r'$|a-b|=2$')
zoom(33, 1, r'$|a-b|=4$')
p(r'\node[font=\small] at (%.1f,%d) {(b) a fusing pair};' % (n + 8 + 9.5, n + 3))
p(r'\end{tikzpicture}')
p(r'''\caption{The construction of Theorem~\ref{thm:one}, drawn for $n=%d$ and blocks $%d\times%d$ from the program that
builds it. (a)~Blue and green: the side ladders $F_1,F_2$ and $G_2,G_1$ and the top and bottom ladders $T_1,T_2$ and $B_2,B_1$;
thin lines join consecutive pieces of a ladder (Lemma~\ref{lem:ladder}). Orange: the vertical chains
$\mathcal C_0,\dots,\mathcal C_{%d}$, whose cuts shift by two columns from one band to the next. Gray: the first pieces $A^k$ of
the even bands and the last pieces $Z^k$ of the odd bands, which belong to no chain. Short red segments: all the other
fusing pairs, which link the chains and the gray pieces to the frame and the ladders to each other
(Lemma~\ref{lem:frame}). (b)~A fusing pair (Lemma~\ref{lem:cuts}): the dashed corner edges of $P$ and $Q$ are replaced by the
two red knight moves.}
\label{fig:frame}
\end{figure}''' % (n, h, L, J))
print('\n'.join(o))
print('pecas', len(R), 'fusoes', conta, 'K', K, 'J', J, file=sys.stderr)
for i in range(len(R)):
    for j in range(i): pass
print({tuple(sorted((cl[f[0]], cl[f[1]]))) for f in F if tipo(f[0], f[1]) == 'lnk'}, file=sys.stderr)
