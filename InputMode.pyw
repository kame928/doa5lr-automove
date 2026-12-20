"""Toggle only AutoLink KeyboardOnly while DOA5LR is closed."""
from pathlib import Path
import re,datetime,subprocess,tkinter as tk
from tkinter import messagebox
def change(data,value):
 if not data.startswith(b'\xff\xfe'):raise ValueError('Unexpected settings file format')
 s=data[2:].decode('utf-16le')
 s,n=re.subn(r'(?im)^([ \t]*KeyboardOnly[ \t]*=[ \t]*)[01](?=[ \t]*(?:;[^\r\n]*)?\r?$)',lambda m:m[1]+str(value),s)
 if n!=1:raise ValueError('Could not uniquely identify KeyboardOnly')
 return data[:2]+s.encode('utf-16le')
def apply(p,value):
 raw=p.read_bytes();new=change(raw,value)
 if raw==new:return 'Already set'
 backup=p.with_name('DInput8.ini.'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.bak')
 with backup.open('xb') as out:out.write(raw)
 tmp=p.with_name(backup.name+'.tmp')
 with tmp.open('xb') as out:out.write(new)
 if p.read_bytes()!=raw:raise ValueError('The file changed meanwhile; settings were not overwritten')
 tmp.replace(p)
 return 'Settings saved. They take effect on the next game launch.\nBackup: '+backup.name
if __name__=='__main__':
 root=tk.Tk();root.withdraw()
 try:
  path=Path(r'C:\Program Files (x86)\Steam\steamapps\common\Dead or Alive 5 Last Round\DInput8.ini')
  ans=messagebox.askyesnocancel('Auto Move  /  Input mode','Yes: keyboard priority (pad disabled)\nNo: back to pad priority\nCancel: no change\n\nDInput8.ini is backed up before any change.')
  if ans is not None:
   running=subprocess.check_output(['tasklist','/FI','IMAGENAME eq game.exe','/FO','CSV','/NH'],creationflags=0x8000000)
   if b'game.exe' in running.lower():raise ValueError('Quit DOA5LR first. Settings were not changed.')
   messagebox.showinfo('Auto Move',apply(path,int(ans)))
 except Exception as e:messagebox.showerror('Auto Move',str(e))
 root.destroy()
