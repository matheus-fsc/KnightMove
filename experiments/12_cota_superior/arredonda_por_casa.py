# Arredonda PARA CIMA, em 6 casas e com frações exatas, a cota por casa λ_cert^(1/m).
# λ_cert é lido como impresso (%.9f) e acrescido de 1e-9 para cobrir o arredondamento da impressão.
# Uso: python3 arredonda_por_casa.py   (lista abaixo)
from fractions import Fraction as F
import math
rows=[(4,'132.927138880'),(5,'379.192629432'),(6,'1133.359240468'),(6,'1113.600592582'),(6,'1508.302265369'),(7,'3301.926655350'),(8,'9802.431078388')]
for m,l in rows:
  lc=F(l)+F(1,10**9)
  c=math.ceil(float(lc)**(1/m)*1e6)
  while F(c-1,10**6)**m>=lc: c-=1
  while F(c,10**6)**m<lc: c+=1
  print(m,l,'cota por casa arredondada p/ cima:',float(F(c,10**6)))
