"""Arm the scope on EN edges, save each capture, print where the supply was."""
import pyvisa,time,csv,sys,os
out=sys.argv[1]; os.makedirs(out,exist_ok=True)
d=pyvisa.ResourceManager("@py").open_resource("TCPIP::192.168.94.41::INSTR"); d.timeout=8000
def w(c): d.write(c); time.sleep(.12)
def wave(n):
    for c in (f':WAV:SOUR CHAN{n}',':WAV:MODE NORM',':WAV:FORM ASC'): w(c)
    raw=d.query(':WAV:DATA?').strip()
    if raw.startswith('#'): raw=raw[2+int(raw[1]):]
    return [float(x) for x in raw.split(',') if x.strip()]
w(':CHAN1:OFFS -2'); w(':TIM:SCAL 0.02'); w(':TIM:OFFS 0.1')   # edge at 1/12 of the screen, 220 ms after it
w(':TRIG:EDG:SOUR CHAN2'); w(':TRIG:EDG:LEV 1.5'); w(':TRIG:SWE SING')
n=0; t_end=time.time()+float(sys.argv[2])
for slope in ('POS','NEG')*20:
    if time.time()>t_end: break
    w(f':TRIG:EDG:SLOP {slope}'); w(':SING'); time.sleep(.5)
    print(f'# {time.strftime("%H:%M:%S")} armed, waiting for EN {"rising" if slope=="POS" else "falling"}',flush=True)
    while time.time()<t_end and d.query(':TRIG:STAT?').strip()!='STOP': time.sleep(.3)
    if time.time()>=t_end: break
    a=wave(1); b=wave(2); dt=float(d.query(':WAV:XINC?')); x0=float(d.query(':WAV:XOR?'))
    n+=1; f=f'{out}/en_{n:02d}_{slope.lower()}_{time.strftime("%H%M%S")}.csv'
    with open(f,'w',newline='') as fh:
        c=csv.writer(fh); c.writerow(['t_s','supply_V','en_V']); c.writerows((f'{x0+i*dt:.6f}',p,q) for i,(p,q) in enumerate(zip(a,b)))
    i0=min(range(len(b)),key=lambda i:abs(x0+i*dt))
    hi=[q>1.5 for q in b]; edges=sum(1 for i in range(1,len(hi)) if hi[i]!=hi[i-1])
    pre=a[max(0,i0-40):max(1,i0-5)]
    print(f'{time.strftime("%H:%M:%S")} EN {"ROSE" if slope=="POS" else "FELL"}: supply just before {sum(pre)/len(pre):.3f} V, '
          f'supply min/max {min(a):.3f}/{max(a):.3f} V in 240 ms, EN edges in window {edges}, EN now {b[-1]:.2f} V  -> {os.path.basename(f)}',flush=True)
w(':TRIG:SWE AUTO'); w(':TIM:OFFS 0'); w(':RUN'); d.close(); print('# watcher done',flush=True)
