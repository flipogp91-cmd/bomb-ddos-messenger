"""Small HTTPS relay client for BOMB DDOS INTERNET MESSENGER."""
import json, urllib.request, urllib.error, tkinter as tk
from tkinter import messagebox

BG="#090B13"; PANEL="#121624"; PANEL2="#1A2030"; BORDER="#293149"; TEXT="#F4F5FA"; MUTED="#929AB0"; PURPLE="#8B5CF6"

class InternetMessenger:
    def __init__(self, parent):
        self.win=tk.Toplevel(parent); self.win.title("INTERNET MESSENGER"); self.win.geometry("620x570"); self.win.configure(bg=BG)
        self.room=""; self.base=tk.StringVar(value="http://127.0.0.1:8080")
        self._label("INTERNET MESSENGER",19,TEXT,True).pack(anchor="w",padx=22,pady=(20,2))
        self._label("Wiadomości przez internet • bez instalacji u odbiorcy",9,MUTED).pack(anchor="w",padx=22,pady=(0,16))
        box=tk.Frame(self.win,bg=PANEL); box.pack(fill="x",padx=22,pady=6)
        self._label("ADRES SERWERA",9,MUTED,inbox=box).pack(anchor="w",padx=14,pady=(12,4))
        tk.Entry(box,textvariable=self.base,bg=PANEL2,fg=TEXT,insertbackground=TEXT,relief="flat").pack(fill="x",padx=14,ipady=8)
        tk.Button(box,text="UTWÓRZ POKÓJ + LINK DLA KOLEGI",command=self.create,bg=PURPLE,fg="white",relief="flat",pady=10).pack(fill="x",padx=14,pady=12)
        self.room_label=self._label("Pokój: jeszcze nie utworzono",10,MUTED,True); self.room_label.pack(anchor="w",padx=24,pady=8)
        self.link=tk.Entry(self.win,bg=PANEL2,fg=TEXT,insertbackground=TEXT,relief="flat"); self.link.pack(fill="x",padx=22,pady=5,ipady=9)
        tk.Button(self.win,text="KOPIUJ LINK DLA KOLEGI",command=self.copy,bg="#26304A",fg="#C4B5FD",relief="flat",pady=9).pack(fill="x",padx=22,pady=5)
        self._label("WIADOMOŚĆ",9,MUTED,True).pack(anchor="w",padx=24,pady=(16,5))
        self.msg=tk.Text(self.win,height=5,bg=PANEL2,fg=TEXT,insertbackground=TEXT,relief="flat",wrap="word"); self.msg.pack(fill="x",padx=22)
        tk.Button(self.win,text="WYŚLIJ WIADOMOŚĆ",command=self.send,bg=PURPLE,fg="white",relief="flat",pady=11).pack(fill="x",padx=22,pady=12)
        self._label("Wskazówka: kolega otwiera link i zostawia stronę otwartą. Pokój jest tymczasowy.",8,MUTED).pack(anchor="w",padx=22,pady=5)
    def _label(self,text,size,color,bold=False,inbox=None):
        return tk.Label(inbox or self.win,text=text,bg=(inbox or self.win)["bg"],fg=color,font=("Segoe UI",size,"bold" if bold else "normal"))
    def request(self,path,data=None):
        base=self.base.get().strip().rstrip('/')
        if not base.startswith('https://') and not base.startswith('http://127.0.0.1') and not base.startswith('http://localhost'):
            raise ValueError('Wpisz adres serwera zaczynający się od https://')
        payload=None if data is None else json.dumps(data).encode()
        req=urllib.request.Request(base+path,data=payload,headers={'Content-Type':'application/json'})
        try:
            with urllib.request.urlopen(req,timeout=10) as r: return json.loads(r.read().decode())
        except urllib.error.HTTPError as e: raise RuntimeError(e.read().decode()[:300])
        except urllib.error.URLError as e:
            reason = getattr(e, 'reason', e)
            raise RuntimeError('Nie można połączyć z serwerem: %s\n\nDo testu lokalnego uruchom relay\\server.py. Do rozmowy przez internet potrzebny jest publiczny adres HTTPS wdrożonego serwera.' % reason)
    def create(self):
        try:
            result=self.request('/api/create',{})
            self.room=result['room']; base=self.base.get().strip().rstrip('/')
            self.link.delete(0,'end'); self.link.insert(0,base+'/?room='+self.room)
            self.room_label.config(text='Pokój: '+self.room,fg='#34D399')
            messagebox.showinfo('Gotowe','Pokój utworzony. Wyślij koledze skopiowany link.')
        except Exception as e: messagebox.showerror('Błąd połączenia',str(e))
    def copy(self):
        if not self.room: messagebox.showinfo('Brak pokoju','Najpierw utwórz pokój.'); return
        self.win.clipboard_clear(); self.win.clipboard_append(self.link.get()); messagebox.showinfo('Skopiowano','Link jest w schowku.')
    def send(self):
        if not self.room: messagebox.showinfo('Brak pokoju','Najpierw utwórz pokój.'); return
        message=self.msg.get('1.0','end').strip()
        if not message or len(message)>500: messagebox.showwarning('Wiadomość','Wpisz wiadomość (maksymalnie 500 znaków).'); return
        try:
            self.request('/api/send',{'room':self.room,'text':message})
            self.msg.delete('1.0','end'); messagebox.showinfo('Wysłano','Wiadomość została wysłana.')
        except Exception as e: messagebox.showerror('Błąd wysyłania',str(e))
