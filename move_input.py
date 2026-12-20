"""DOA5LR offline free training keyboard macros. Timings in nominal 60 Hz frames."""
import re, ctypes as c, time, threading, json, sys
from pathlib import Path
from ctypes import wintypes as wt
u=c.windll.user32
u.GetForegroundWindow.restype=wt.HWND
u.GetWindowTextW.argtypes=[wt.HWND,wt.LPWSTR,c.c_int]
u.SetForegroundWindow.argtypes=[wt.HWND]
def game():
 result=[]
 @c.WINFUNCTYPE(wt.BOOL,wt.HWND,wt.LPARAM)
 def found(h,_):
  title=c.create_unicode_buffer(300)
  u.GetWindowTextW(h,title,300)
  if title.value.startswith('DEAD OR ALIVE 5 Last Round Ver.1.10C'):
   result.append(h);return False
  return True
 u.EnumWindows(found,0)
 return result[0] if result else None
directions={'1':'SA','2':'S','3':'SD','4':'A','5':'','6':'D','7':'WA','8':'W','9':'WD'}
buttons={'H':'J','P':'K','K':'L','T':'M','P+K':'U','H+K':'O','H+P':'M','H+P+K':'I'}
def parse(code,left=False,hold=4,gap=3):
 code=re.sub(r'[ ・,、]+','',code.upper())
 tokens=re.findall(r'[1-9]|H\+P\+K|[PH]\+K|H\+P|[HPKT]|\[[0-9]{1,3}\]',code)
 if ''.join(tokens)!=code or not tokens or len(tokens)>48:raise ValueError('Example: 6P, 3K, 66P, PPK, H+K, K[18]T')
 out=[];d=None
 def add(keys):
  if left:keys=keys.translate(str.maketrans('AD','DA'))
  out.append([keys,hold,hold+gap])
 for t in tokens:
  if t in directions:
   if d is not None:add(d)
   d=directions[t]
  elif t.startswith('['):
   if d is not None:add(d);d=None
   duration=int(t[1:-1])
   if not out or not 1<=duration<=300:raise ValueError('Input interval must be 1-300F')
   out[-1][1]=min(out[-1][1],max(1,duration-1));out[-1][2]=duration
  else:add((d or '')+buttons[t]);d=None
 if d is not None:add(d)
 if not out or sum(x[2] for x in out)>900:raise ValueError('One input sequence must be within 15 seconds')
 return out
class Keyboard(c.Structure):
 _fields_=[('vk',c.c_ushort),('sc',c.c_ushort),('flags',c.c_uint),('time',c.c_uint),('extra',c.c_size_t)]
class Payload(c.Union):
 _fields_=[('ki',Keyboard),('pad',c.c_byte*(32 if c.sizeof(c.c_void_p)==8 else 24))]
class Input(c.Structure):
 _fields_=[('kind',c.c_uint),('data',Payload)]
def send(keys,up):
 if not keys:return
 seq=(Input*len(keys))(*(Input(1,Payload(ki=Keyboard(0,u.MapVirtualKeyW(ord(key),0),8|(2 if up else 0),0,0))) for key in keys))
 if u.SendInput(len(keys),seq,c.sizeof(Input))!=len(keys):raise OSError('Key input failed')
def run(h,seq,count,interval,stop,notify):
 if not h:raise ValueError('Launch DOA5LR 1.10C first')
 u.SetForegroundWindow(h)
 until=time.perf_counter()+6
 while u.GetForegroundWindow()!=h:
  if stop.wait(.02):return
  if time.perf_counter()>until:raise ValueError('Bring the game to the front')
 def wait(t):
  while True:
   if stop.is_set() or u.GetAsyncKeyState(0x7a)&0x8000:raise InterruptedError('Stopped')
   if u.GetForegroundWindow()!=h:raise InterruptedError('Stopped because the game went to the background')
   d=t-time.perf_counter()
   if d<=0:return
   stop.wait(min(.004,d))
 mm=c.windll.winmm;timer=mm.timeBeginPeriod(1)==0
 try:
  wait(time.perf_counter()+.22)
  for i in range(count):
   notify(f'Input {i+1} / {count}    F11 to stop')
   t=time.perf_counter()
   if isinstance(seq,tuple):
    from synapse_moves import playback
    t=playback(seq,t,wait,send)
   else:
    for keys,held,period in seq:
     wait(t)
     t=max(t,time.perf_counter()-.004)
     try:send(keys,False);wait(t+held/60)
     finally:send(keys[::-1],True)
     t+=period/60
   if i+1<count:wait(t+interval)
 finally:
  if timer:mm.timeEndPeriod(1)
