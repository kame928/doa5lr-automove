"""Synapse 4 keyboard macros. Store ordered [microseconds, key, pressed] events."""
import xml.etree.ElementTree as ET
from pathlib import Path
from decimal import Decimal
KEYS='WASDUIOJKLMN'
ARROWS={37:'A',38:'W',39:'D',40:'S'}
def keyname(vk):
 if vk in ARROWS:return ARROWS[vk]
 if 65<=vk<=90 and chr(vk) in KEYS:return chr(vk)
 raise ValueError(f'Unsupported key VK {vk}. Use the DOA5LR control keys.')
def validate(m):
 if not isinstance(m,dict) or m.get('type')!='synapse4':raise ValueError('Invalid format')
 events=m['events'];end=m['duration']
 if type(end)!=int or not 0<=end<=120000000 or not 2<=len(events)<=4096:raise ValueError('Select a macro within 2 minutes and 4096 events')
 held=set();prev=0
 for t,key,down in events:
  if type(t)!=int or not prev<=t<=end or not isinstance(key,str) or len(key)!=1 or key not in KEYS or type(down)!=bool:raise ValueError('Invalid input recording')
  if (key in held)==down:raise ValueError('Press/release mismatch for '+key)
  if down:held.add(key)
  else:held.remove(key)
  prev=t
 if held:raise ValueError('Some keys were never released')
 return m
def xml_macro(path):
 path=Path(path)
 if path.stat().st_size>3000000:raise ValueError('XML file is too large')
 data=path.read_bytes()
 if b'<!DOCTYPE' in data.replace(b'\0',b'').upper():raise ValueError('DTD is not supported')
 root=ET.fromstring(data)
 for e in root.iter():e.tag=e.tag.split('}')[-1]
 if root.tag!='Macro' or root.findtext('Version','4').strip() not in ('4','4.0'):raise ValueError('Select a Synapse 4 macro XML')
 title=(root.findtext('Name') or path.stem).strip() or path.stem
 events=[];t=0
 for e in root.findall('./MacroEvents/MacroEvent'):
  kind=e.findtext('Type','').strip()
  if kind=='actionBar':continue
  if kind=='0':
   d=Decimal(e.findtext('Number','').strip().replace(',','.'))
   if not d.is_finite() or not 0<=d<=120:raise ValueError('Invalid wait time')
   t+=round(d*1000000)
  elif kind=='1':
   key=keyname(int(e.findtext('KeyEvent/Makecode','')))
   state=int(e.findtext('KeyEvent/State',''))
   if state not in (0,1,2,3):raise ValueError('Unsupported key state')
   events.append([t,key,state in (0,2)])
  else:raise ValueError('Unsupported event '+kind+'. Only keyboard and wait events are supported.')
 return title,validate(dict(type='synapse4',events=events,duration=t))
def timeline(m,left):
 validate(m)
 return [(t/1e6, key.translate(str.maketrans('AD','DA')) if left else key,down) for t,key,down in m['events']],m['duration']/1e6
def playback(seq,t,wait,send):
 events,duration=seq;held=[]
 try:
  for offset,key,down in events:
   wait(t+offset)
   if down:held.append(key)
   send(key,not down)
   if not down:held.remove(key)
  wait(t+duration)
 finally:
  if held:send(''.join(reversed(held)),True)
 return t+duration
