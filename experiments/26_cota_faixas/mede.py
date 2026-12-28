import sys,subprocess,resource,time
t=time.time(); out=open(sys.argv[1],'w'); r=subprocess.run(sys.argv[2:],stdout=out)
ru=resource.getrusage(resource.RUSAGE_CHILDREN)
sys.stderr.write(f"[mede] saida={r.returncode} tempo={time.time()-t:.1f}s cpu={ru.ru_utime:.1f}s pico_RSS={ru.ru_maxrss/1024:.0f}MB\n")
