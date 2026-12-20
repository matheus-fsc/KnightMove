# Roda um comando e mede tempo de parede e pico de RSS dos filhos (resource.getrusage). Uso: python3 medir.py cmd...
import subprocess, sys, time, resource
t=time.time(); r=subprocess.run(sys.argv[1:]); dt=time.time()-t
print(f"exit={r.returncode} tempo={dt:.1f}s pico_RSS={resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss/1024:.0f}MB", file=sys.stderr)
