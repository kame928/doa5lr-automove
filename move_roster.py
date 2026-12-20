"""Offline DOA5LR 1.10C character labels and local move library."""
import ctypes as c,struct,re,json
from ctypes import wintypes as wt
from pathlib import Path
from move_input import game,u
COMMON='Common'
NAMES=['Kasumi','Kokoro','Brad Wong','Helena','Tina','Leifang','Bass','Zack','Christie','Bayman','Rig','Akira','Ryu Hayabusa','Hayate','Ayane','Hitomi','Sarah','Jann Lee','Gen Fu','Eliot','Lisa','Alpha-152','Mila','Pai','Momiji','Leon','Ein','Jacky','Rachel','Marie Rose','Phase 4','Nyotengu','Honoka','Raidou','Naotora Ii','Mai Shiranui']
JP_NAMES='かすみ こころ ブラッド・ウォン エレナ ティナ レイファン バース ザック クリスティ バイマン リグ アキラ ハヤブサ ハヤテ あやね ヒトミ サラ ジャン・リー ゲン・フー エリオット リサ Alpha-152 ミラ パイ 紅葉 レオン アイン ジャッキー レイチェル マリー・ローズ フェーズ4 女天狗 ほのか 雷道 井伊直虎 不知火舞'.split()
CODES='KASUMI KOKORO BRADWONG HELENA TINA LEIFANG BASS ZACK CHRISTIE BAYMAN RIG AKIRA HAYABUSA HAYATE AYANE HITOMI SARAH JANNLEE GENFU ELIOT LISA ALPHA-152 MILA PAI MOMIJI LEON EIN JACKY RACHEL MARIE PHASE4 NYOTENGU HONOKA RAIDOU NAOTORA MAI'.split()
k=c.windll.kernel32
k.OpenProcess.restype=wt.HANDLE
TAGS='KAS KOK BRA HEL TIN LEI BAS ZAC CRI BAY RIG AKI RYU HYT AYA HTM SAR JAN GEN ELI LIS ALP MIL PAI MOM LEO EIN CHK RAC MAR PHF NYO HON CHB NAO MAI'.split()
BY_TAG=dict(zip(TAGS,NAMES))
def from_slots(raw):
 found=[]
 for side in (1,2):
  active=[]
  for i in range(36):
   offset=((side-1)*36+i)*0x780
   tag=raw[offset:offset+6].decode('ascii','ignore')
   if not tag.endswith('_'+str(side)+'P') or tag[:3] not in BY_TAG:return None
   if struct.unpack_from('<I',raw,offset+0x3d4)[0]==1:active.append(BY_TAG[tag[:3]])
  if len(active)!=1:return None
  found.append(active[0])
 return tuple(found)
def detect():
 win=game()
 if not win:return None
 pid=wt.DWORD()
 u.GetWindowThreadProcessId(wt.HWND(win),c.byref(pid))
 h=k.OpenProcess(0x410,False,pid.value)
 if not h:return None
 h=wt.HANDLE(h)
 try:
  module=wt.HMODULE();size=wt.DWORD()
  if not c.windll.psapi.EnumProcessModulesEx(h,c.byref(module),c.sizeof(module),c.byref(size),3) or not module.value:return None
  def read(offset,n):
   buf=c.create_string_buffer(n)
   if not k.ReadProcessMemory(h,c.c_void_p(module.value+offset),buf,n,None):raise OSError()
   return buf.raw
  if read(0x99c1e4,8)!='TINA'.encode('utf-16le'):return None
  addr=struct.unpack('<I',read(0xfce7b0,4))[0]
  if addr<0x10000 or addr%16:return None
  return from_slots(read(addr+0xe20-module.value,72*0x780))
 except (OSError,ValueError):return None
 finally:k.CloseHandle(h)
def group(items):
 groups={COMMON:{}}
 for title,value in items.items():
  owner=COMMON;label=title
  for name,jp,en in zip(NAMES,JP_NAMES,CODES):
   m=re.match('(?:'+re.escape(name)+'|'+re.escape(jp)+'|'+re.escape(en)+r')[\s：:_/]+(.+)$',title,re.I)
   if m:owner=name;label=m.group(1);break
  dest=groups.setdefault(owner,{})
  if label in dest:label=title
  dest[label]=value
 return groups
