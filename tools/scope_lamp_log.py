"""Log Vcap (CH1) and EN (CH2) once a second: CH1 average, CH2 average/min/max over the screen."""
import pyvisa,time,sys,datetime
out,dur=sys.argv[1],float(sys.argv[2])
rm=pyvisa.ResourceManager("@py")
def connect():
    d=rm.open_resource("TCPIP::192.168.94.41::INSTR"); d.timeout=6000; return d
def q(d,item,ch):
    v=float(d.query(f":MEAS:ITEM? {item},CHAN{ch}")); return "" if abs(v)>1e30 else f"{v:.4f}"
d=connect()
for c in (":CHAN1:SCAL 0.5",":CHAN1:OFFS -2.5",":CHAN2:SCAL 1",":CHAN2:OFFS -2",":TIM:OFFS 0",":TIM:SCAL 0.2",":TRIG:SWE AUTO",":RUN"):
    d.write(c); time.sleep(.12)
f=open(out,"a",buffering=1)
f.write("# CH1 10x cap side of jumper, 0.5 V/div (0.5-4.5 V). CH2 1x EN, 1 V/div. 200 ms/div: en_min/en_max cover the last ~2.4 s screen\n")
f.write("clock,t_s,vcap_V,en_avg_V,en_min_V,en_max_V\n")
t0=time.monotonic(); n=0
while time.monotonic()-t0<dur:
    t=time.monotonic()
    try:
        row=[datetime.datetime.now().strftime("%H:%M:%S"),f"{t-t0:.1f}",q(d,"VAVG",1),q(d,"VAVG",2),q(d,"VMIN",2),q(d,"VMAX",2)]
        f.write(",".join(row)+"\n"); n+=1
    except Exception as e:
        f.write(f"# {datetime.datetime.now():%H:%M:%S} error {e!r}, reconnecting\n")
        try: d.close()
        except Exception: pass
        time.sleep(5)
        try: d=connect()
        except Exception: pass
    time.sleep(max(0,1-(time.monotonic()-t)))
f.write(f"# done, {n} rows\n")
