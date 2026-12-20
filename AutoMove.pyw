from move_input import *
import tkinter as tk
import re
from tkinter import ttk
import queue
root=tk.Tk()
root.title('Motion Lab  /  Auto Move  /  Characters')
root.resizable(False,False)
root.geometry('+30+30')
root.attributes('-topmost',True)
bg='#101b2b';ink='#e3efff';accent='#45e2be';muted='#abbdd4';font=('Segoe UI',10)
root.config(bg=bg)
def row():
 r=tk.Frame(root,bg=bg);r.pack(fill='x',padx=14,pady=4);return r
def text(r,s,fg=ink):
 a=tk.Label(r,text=s,bg=bg,fg=fg,font=font);a.pack(side='left',padx=3);return a
def btn(r,t,cmd,on=False):
 b=tk.Button(r,text=t,command=cmd,bg=accent if on else '#29405b',fg=bg if on else ink,bd=0,pady=5,padx=9,font=font,cursor='hand2');b.pack(side='left',expand=True,fill='x',padx=3)
def spin(r,label,a,b,v,step=1):
 text(r,label)
 x=tk.Spinbox(r,from_=a,to=b,increment=step,width=5,font=font);x.delete(0,'end');x.insert(0,v);x.pack(side='left',padx=3);return x
r=row();text(r,'AUTO MOVE',accent);text(r,'Offline free training only',muted)
presets={'Tina Head Cutter (candidate)':'K[18]T','Punch':'P','Kick':'K','Throw':'T','Hold':'H'}
presets.update({x:x for x in ('6P','3P','2P','6K','3K','2K','66P','66K','PP','PPK','PK','P+K','H+K','6T','4T','236P','214T')})
file=Path(__file__).with_name('MyMoves.json')
if file.exists():
 try:presets.update(json.loads(file.read_text('utf-8-sig')))
 except Exception:raise
from move_roster import COMMON,NAMES,detect,group
from tkinter import filedialog,messagebox,simpledialog
import synapse_moves as sm
file=Path(__file__).with_name('CharacterMoves.json')
baseline=file.read_bytes() if file.exists() else None
groups=json.loads(baseline.decode('utf-8-sig')) if baseline is not None else group(presets)
# Include bundled, named move candidates without overwriting personal entries.
# All data remains editable through the existing Save button.
builtin_file=Path(__file__).with_name('BuiltinMoves.json')
if builtin_file.exists():
 builtins=json.loads(builtin_file.read_text(encoding='utf-8-sig'))
 for character,moves in builtins.items():
  target=groups.setdefault(character,{})
  for title,command in moves.items():
   # Fill in moves that were imported earlier with a blank command;
   # entries the user has already filled in are never overwritten.
   if not target.get(title):target[title]=command
# Move categories: Hold / Throw / Punch & Kick / Other (appeals etc.)
# BuiltinCategories.json maps character -> move name -> category for bundled moves;
# personal moves are classified from their name/command instead.
categories_file=Path(__file__).with_name('BuiltinCategories.json')
builtin_categories=json.loads(categories_file.read_text('utf-8-sig')) if categories_file.exists() else {}
CATEGORIES=['All','Hold','Throw','Punch & Kick','Other']
cat='All';cat_buttons={}
def category_of(owner_name,title,value):
 found=builtin_categories.get(owner_name,{}).get(title)
 if found:return found
 if isinstance(value,dict) or 'appeal' in title.lower() or 'アピール' in title:return 'Other'
 code=str(value).upper()
 if 'H+P+K' in code:return 'Other'
 if 'H+P' in code or re.search(r'(?<![A-Z])T(?![A-Z])',code):return 'Throw'
 if 'feint' not in title.lower() and ('against' in title.lower() or code.endswith('H')):return 'Hold'
 return 'Punch & Kick'
owner=COMMON;presets=groups[COMMON];active_macro=None
def store(groups_new):
 global baseline
 if (file.read_bytes() if file.exists() else None)!=baseline:raise ValueError('The move list was changed in another window. Please reopen.')
 new=json.dumps(groups_new,ensure_ascii=False,indent=2).encode('utf8')
 tmp=file.with_suffix('.tmp')
 tmp.write_bytes(new);tmp.replace(file);baseline=new
 groups.update(groups_new)
def persist(items):
 global presets
 store({**groups,owner:items})
 presets=groups[owner];name.configure(values=list(presets));show_list()
def change(target):
 global owner,presets
 if task and task.is_alive():stop.set()
 owner=target;char.set(target);presets=groups.get(owner,{})
 name.configure(values=list(presets));normal_input();name.set('');show_list()
 if presets:
  first=next((i for i,(k,v) in enumerate(presets.items()) if v),0)
  name.current(first);choose()
 status.set(f'{owner}: {len(presets)} moves' if presets else f'No moves for {owner} yet. Pick a common move and press Save to add it.')
def copy_to():
 if name.get() not in presets:status.set('Select a move to copy');return
 title=name.get();value=presets[title]
 win=tk.Toplevel(root);win.title('Copy move');win.configure(bg=bg);win.transient(root);win.grab_set()
 tk.Label(win,text='Copy '+title+' to',bg=bg,fg=ink,font=font).pack(padx=20,pady=8)
 box=ttk.Combobox(win,values=[COMMON]+NAMES,state='readonly',font=font)
 box.set(next((p for p in (last_pair or ()) if p!=owner),COMMON if owner!=COMMON else NAMES[0]))
 box.pack(padx=20,pady=6)
 def go():
  dest=box.get()
  if dest==owner:win.destroy();return
  target=groups.get(dest,{}).copy()
  if title in target and target[title]!=value and not messagebox.askyesno('Confirm','Update the move with the same name in '+dest+'?',parent=win):return
  target[title]=value
  try:store({**groups,dest:target})
  except Exception as e:messagebox.showerror('Cannot save',str(e),parent=win);return
  win.destroy();change(dest);name.set(title);choose()
 tk.Button(win,text='Copy and show',command=go,bg=accent,bd=0,font=font).pack(pady=10)
last_pair=None
def refresh():
 global last_pair
 pair=detect()
 changed=pair!=last_pair
 last_pair=pair
 for i,b in enumerate(sides):
  b.config(text=f'{i+1}P　'+(pair[i] if pair else 'not detected'),state='normal' if pair else 'disabled')
 if changed and last_pair is not None:show_list()
 root.after(1200,refresh)
def select_player(i):
 pair=detect()
 if pair:change(pair[i])
 else:status.set('Could not detect. Select a character manually.')
sides=[]
r=row()
for i in range(2):
 b=tk.Button(r,text=str(i+1)+'P',fg=bg,bg=accent,font=font,bd=0,pady=5,command=lambda i=i:select_player(i))
 b.pack(side='left',fill='x',expand=True,padx=3);sides.append(b)
btn(r,'Common',lambda:change(COMMON))
r=row();text(r,'Character')
char=ttk.Combobox(r,state='readonly',values=[COMMON]+NAMES,width=16,font=font)
char.set(COMMON);char.pack(side='left',padx=4)
char.bind('<<ComboboxSelected>>',lambda e:change(char.get()))
btn(r,'Copy to character',copy_to)
r=row();text(r,'Move')
name=ttk.Combobox(r,values=list(presets),width=26,font=font);name.pack(side='left',padx=4)
def show_list():
 global display_keys
 all_keys=[(key,False) for key in presets]
 if owner!=COMMON:
  all_keys.extend((key,True) for key in groups[COMMON] if key not in presets)
 def cat_of(key,shared):
  return category_of(COMMON if shared else owner,key,(groups[COMMON] if shared else presets)[key])
 display_keys=[(key,shared) for key,shared in all_keys if cat=='All' or cat_of(key,shared)==cat]
 name.configure(values=[key for key,shared in display_keys if not shared])
 for c,b in cat_buttons.items():
  n=len(all_keys) if c=='All' else sum(1 for key,shared in all_keys if cat_of(key,shared)==c)
  b.config(text=f'{c}({n})',bg=accent if c==cat else '#29405b',fg=bg if c==cat else ink)
 listing.delete(0,'end')
 for key,shared in display_keys:
  listing.insert('end',('Common  ·  ' if shared else '')+key)
  listing.itemconfig('end',fg=muted if shared or not (groups[COMMON] if shared else presets)[key] else accent)
 listing.yview_moveto(0)
 for i,b in enumerate(sides):
  selected=last_pair and last_pair[i]==owner
  b.config(bg=accent if selected else '#29405b',fg=bg if selected else ink)
def select_list(event):
 selected=listing.curselection()
 if not selected:return
 key,shared=display_keys[selected[0]]
 name.set(key);choose(shared=shared)
 status.set(('Common move selected. Press Save to add it to '+owner) if shared else owner+'   /   '+key)
def put(items):
 data=presets.copy()
 for title,m in items:
  key=title;i=2
  if key in data and data[key]==m:continue
  while key in data:
   key=title+' ('+str(i)+')';i+=1
  data[key]=m
 persist(data)
 if cat not in ('All','Other'):set_category('All')
 name.set(key);choose()
def save():
 try:
  key=name.get().strip()
  if not key:raise ValueError('Enter a move name')
  if active_macro is not None:value=active_macro
  else:parse(code.get());value=code.get()
  if key in presets and presets[key]!=value and not messagebox.askyesno('Save','Update the move with the same name?'):return
  persist({**presets,key:value});status.set('Saved')
  if cat not in ('All',category_of(owner,key,value)):set_category('All');name.set(key);choose()
 except Exception as e:status.set(str(e))
def import_xml():
 paths=filedialog.askopenfilenames(title='Select Synapse 4 macros (multiple allowed)',initialdir=Path.home()/'Downloads',filetypes=[('Razer Synapse XML','*.xml')])
 if not paths:return
 good=[];bad=[]
 for p in paths:
  try:good.append(sm.xml_macro(p))
  except Exception as e:bad.append(Path(p).name+'　'+str(e))
 try:
  if good:put(good)
  status.set(f'{len(good)} imported / {len(bad)} unsupported')
  if bad:messagebox.showwarning('Files that could not be imported','\n'.join(bad[:10]))
 except Exception as e:messagebox.showerror('Cannot register',str(e))
def detail():
 if active_macro is None:status.set('Select an imported macro from the list');return
 win=tk.Toplevel(root);win.title(name.get()+'  /  Input timing')
 box=tk.Text(win,width=38,height=18,font=font);box.pack()
 for t,key,down in sm.timeline(active_macro,left.get())[0]:box.insert('end',f'{t*1000:10.3f} ms    {key}      '+('press' if down else 'release')+'\n')
 box.configure(state='disabled')
def capture():
 if task and task.is_alive():return
 w=tk.Toplevel(root);w.title('Synapse  /  Record playback');w.attributes('-topmost',True)
 w.config(bg=bg);w.transient(root)
 line=tk.StringVar(value='Play the assigned macro on this screen')
 tk.Label(w,text='Only game keys received on this screen are recorded.\nWhen done, click Register with the mouse.',font=font,bg=bg,fg=ink).pack(padx=18,pady=10)
 tk.Label(w,textvariable=line,bg=bg,fg=accent,font=font).pack(padx=10,pady=6)
 events=[];held=set();start_time=None
 def take(e,down):
  nonlocal start_time
  if e.keysym=='Escape':w.destroy();return 'break'
  try:key=sm.keyname(e.keycode)
  except ValueError:return 'break'
  if (key in held)==down:return 'break'
  if len(events)>=4096:line.set('Recording limit reached. Please retry.');return 'break'
  now=time.perf_counter_ns()
  if start_time is None:start_time=now
  if down:held.add(key)
  else:held.remove(key)
  t=(now-start_time)//1000;events.append([t,key,down]);line.set(f'{len(events)} events  /  {t/1000:.1f} ms   held  '+''.join(sorted(held)))
  return 'break'
 def clear():
  nonlocal start_time
  start_time=None;events.clear();held.clear();line.set('Waiting for input')
 def finish():
  if not events:line.set('No input recorded');return
  try:m=sm.validate(dict(type='synapse4',events=events.copy(),duration=events[-1][0]))
  except Exception as e:line.set(str(e));return
  w.unbind('<KeyPress>');w.unbind('<KeyRelease>')
  title=simpledialog.askstring('Register move','Move name',parent=w);w.destroy()
  if title and title.strip():
   try:put([(title.strip(),m)]);status.set('Input registered')
   except Exception as e:status.set(str(e))
 f=tk.Frame(w,bg=bg);f.pack(fill='x',pady=8)
 btn(f,'Register',finish,True);btn(f,'Retry',clear);btn(f,'Cancel',w.destroy)
 w.bind('<KeyPress>',lambda e:take(e,True));w.bind('<KeyRelease>',lambda e:take(e,False))
 w.grab_set();w.focus_force()
btn(r,'Save',save)
r=row();text(r,'Input')
code=tk.Entry(r,width=23,font=('Consolas',12));code.pack(side='left',padx=5)
def normal_input():
 global active_macro
 active_macro=None;code.config(state='normal');code.delete(0,'end')
 hold.config(state='normal');gap.config(state='normal')
def choose(e=None,shared=False):
 global active_macro
 normal_input()
 m=(groups[COMMON] if shared else presets)[name.get()]
 if isinstance(m,dict):
  active_macro=sm.validate(m)
  code.insert(0,'RZ / %d keys / %.3fs'%(len(m['events'])//2,m['duration']/1e6))
  code.config(state='readonly');hold.config(state='disabled');gap.config(state='disabled')
 else:
  code.insert(0,m)
  if not m:status.set('No command registered: this move cannot run. Enter the correct command and press Save.')
name.bind('<<ComboboxSelected>>',choose)
left=tk.BooleanVar(value=False)
tk.Checkbutton(r,text='Facing left',variable=left,bg=bg,fg=ink,selectcolor=bg,font=font).pack(side='left')
def add_delay():
 # Insert [n] at the cursor: K[18]T means T starts 18F after K starts.
 if active_macro is not None:status.set('Cannot add a delay to a Synapse macro. Use New command first.');return
 try:n=int(delay.get())
 except Exception:status.set('Enter a delay of 1-300F');return
 if not 1<=n<=300:status.set('Enter a delay of 1-300F');return
 value=code.get();pos=code.index('insert')
 # Cursor inside an existing [..]: replace that delay.
 m=re.search(r'\[\d{1,3}\]',value)
 while m and not m.start()<pos<=m.end():m=re.search(r'\[\d{1,3}\]',value,m.end())
 if m and m.start()<pos<=m.end():
  code.delete(m.start(),m.end());code.insert(m.start(),f'[{n}]');code.icursor(m.start()+len(str(n))+2)
  code.focus_set();status.set(f'Delay changed to {n}F');return
 while pos>0 and value[pos-1] in ' ・,、':pos-=1
 if pos==0:
  status.set('A delay goes after an input. Enter P, K, etc. first and place the cursor where the delay should go.');code.focus_set();return
 if value[pos-1]=='+' or (pos<len(value) and value[pos]=='+'):
  status.set('Cannot insert a delay inside a simultaneous input (+).');code.focus_set();return
 code.insert(pos,f'[{n}]');code.icursor(pos+len(str(n))+2);code.focus_set()
 status.set(f'Added a {n}F delay (next input starts {n}F after the previous one)')
r=row();delay=spin(r,'Delay',1,300,18);text(r,'F')
tk.Button(r,text='Add delay',command=add_delay,bg=accent,fg=bg,bd=0,pady=5,padx=9,font=font,cursor='hand2').pack(side='left',padx=3)
text(r,'inserts at cursor',muted)
def set_category(c):
 global cat;cat=c;show_list()
 if display_keys:
  key,shared=display_keys[0];name.set(key);choose(shared=shared)
r=row();text(r,'Category')
for c in CATEGORIES:
 b=tk.Button(r,text=c,command=lambda c=c:set_category(c),bg='#29405b',fg=ink,bd=0,pady=5,padx=6,font=font,cursor='hand2')
 b.pack(side='left',expand=True,fill='x',padx=2);cat_buttons[c]=b
r=row()
scroll=ttk.Scrollbar(r);scroll.pack(side='right',fill='y')
listing=tk.Listbox(r,height=5,bg='#15283e',fg=ink,font=font,bd=0,highlightthickness=0,activestyle='none',selectbackground='#336282',exportselection=False,yscrollcommand=scroll.set)
listing.pack(fill='x',expand=True,padx=3)
scroll.config(command=listing.yview)
listing.bind('<<ListboxSelect>>',select_list)
r=row();hold=spin(r,'Hold F',1,60,4);gap=spin(r,'Gap F',1,60,3)
r=row();repeats=spin(r,'Count',1,99,5);rest=spin(r,'Wait s',.2,30,2.5,.1)
r=row();text(r,'SYNAPSE',accent);btn(r,'Import XML',import_xml,True);btn(r,'Record playback',capture)
r=row();btn(r,'Input details',detail);btn(r,'New command',lambda:(normal_input(),name.set('')))
text(row(),'Add delay: K[18]T = T starts 18F after K  /  60fps',muted)
stop=threading.Event();q=queue.Queue();task=None
status=tk.StringVar(value='Inputs are sent only while the game is in front')
def start(once):
 global task
 if task and task.is_alive():return
 try:
  a,b=int(hold.get()),int(gap.get());count=1 if once else int(repeats.get());sec=float(rest.get())
  if not(1<=a<=60 and 1<=b<=60 and 1<=count<=99 and .2<=sec<=30):raise ValueError('Check the count, wait time, and frame values')
  if active_macro is None and not code.get().strip():raise ValueError('This move has no command. Enter one and save it.')
  seq=sm.timeline(active_macro,left.get()) if active_macro is not None else parse(code.get(),left.get(),a,b)
 except Exception as e:status.set(str(e));return
 stop.clear()
 def worker():
  try:
   q.put('Bring the game to the front')
   run(game(),seq,count,sec,stop,q.put)
   q.put('Stopped' if stop.is_set() else 'Key input done. Check on screen whether the move came out.')
  except Exception as e:q.put(str(e))
 task=threading.Thread(target=worker);task.start()
r=row();btn(r,'Run once',lambda:start(True),True);btn(r,'Repeat',lambda:start(False));btn(r,'Stop  F11',stop.set)
tk.Label(root,textvariable=status,bg=bg,fg='#ffd18c',font=font,wraplength=360).pack(pady=6)
def close():stop.set();root.destroy()
root.protocol('WM_DELETE_WINDOW',close)
def poll():
 while not q.empty():status.set(q.get())
 root.after(40,poll)
if baseline is None or json.loads(baseline.decode('utf-8-sig'))!=groups:store(groups)
refresh()
change(last_pair[0] if last_pair else COMMON)
poll();root.mainloop()
