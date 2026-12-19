import tkinter as tk
from tkinter import messagebox, filedialog
import subprocess, re, threading, time, platform, csv, queue, statistics, datetime, ipaddress
from messenger_client import InternetMessenger

BG="#090B13"; PANEL="#121624"; PANEL2="#1A2030"; BORDER="#293149"
TEXT="#F4F5FA"; MUTED="#929AB0"; PURPLE="#8B5CF6"; GREEN="#34D399"; RED="#FB7185"; AMBER="#FBBF24"

class RouterLab:
    def __init__(self, root):
        self.root=root
        self.root.title("BOMB DDOS — Wi-Fi Router Lab")
        self.root.geometry("1120x760"); self.root.minsize(960,680); self.root.configure(bg=BG)
        self.running=False; self.samples=[]; self.events=queue.Queue(); self.gateway=None
        self._ui(); self.detect_gateway(); self._poll()

    def label(self,parent,text,size=10,color=TEXT,bold=False):
        return tk.Label(parent,text=text,bg=parent["bg"],fg=color,font=("Segoe UI",size,"bold" if bold else "normal"))

    def card(self,parent,title):
        f=tk.Frame(parent,bg=PANEL,highlightbackground=BORDER,highlightthickness=1)
        self.label(f,title.upper(),9,MUTED,True).pack(anchor="w",padx=16,pady=(14,9))
        return f

    def _ui(self):
        head=tk.Frame(self.root,bg=BG); head.pack(fill="x",padx=26,pady=(22,16))
        logo=tk.Frame(head,bg=PURPLE,width=46,height=46); logo.pack(side="left"); logo.pack_propagate(False)
        tk.Label(logo,text="ϟ",bg=PURPLE,fg="white",font=("Segoe UI",27,"bold")).pack(expand=True)
        t=tk.Frame(head,bg=BG); t.pack(side="left",padx=12)
        self.label(t,"BOMB DDOS",20,TEXT,True).pack(anchor="w")
        self.label(t,"WI-FI ROUTER LAB  /  CONNECTION MONITOR",8,MUTED,True).pack(anchor="w")
        self.status=tk.Label(head,text="●  READY",bg="#10251F",fg=GREEN,font=("Segoe UI",9,"bold"),padx=13,pady=8); self.status.pack(side="right")

        body=tk.Frame(self.root,bg=BG); body.pack(fill="both",expand=True,padx=26,pady=(0,12))
        left=tk.Frame(body,bg=BG,width=340); left.pack(side="left",fill="y"); left.pack_propagate(False)
        right=tk.Frame(body,bg=BG); right.pack(side="left",fill="both",expand=True,padx=(16,0))

        net=self.card(left,"Wi-Fi router")
        net.pack(fill="x",pady=(0,14))
        self.label(net,"Detected default gateway",9,MUTED).pack(anchor="w",padx=16)
        self.ip=tk.Entry(net,bg=PANEL2,fg=TEXT,insertbackground=TEXT,relief="flat",font=("Segoe UI",12),bd=0)
        self.ip.pack(fill="x",padx=16,pady=(6,10),ipady=9)
        self.label(net,"The gateway is usually your router's local IP.",8,MUTED).pack(anchor="w",padx=16)
        row=tk.Frame(net,bg=PANEL); row.pack(fill="x",padx=16,pady=14)
        tk.Button(row,text="↻  DETECT ROUTER",command=self.detect_gateway,bg=PANEL2,fg=TEXT,activebackground=BORDER,relief="flat",bd=0,font=("Segoe UI",9,"bold"),padx=10,pady=9,cursor="hand2").pack(side="left")
        tk.Button(row,text="CHECK",command=self.check_once,bg="#26304A",fg="#C4B5FD",activebackground=BORDER,relief="flat",bd=0,font=("Segoe UI",9,"bold"),padx=15,pady=9,cursor="hand2").pack(side="right")

        settings=self.card(left,"Monitoring")
        settings.pack(fill="x",pady=(0,14))
        self.interval=tk.StringVar(value="1 second")
        self.label(settings,"Sample interval",9,MUTED).pack(anchor="w",padx=16)
        opt=tk.OptionMenu(settings,self.interval,"1 second","2 seconds","5 seconds")
        opt.config(bg=PANEL2,fg=TEXT,activebackground=BORDER,activeforeground=TEXT,relief="flat",highlightthickness=0)
        opt["menu"].config(bg=PANEL2,fg=TEXT)
        opt.pack(fill="x",padx=16,pady=(5,12))
        self.label(settings,"Monitoring runs ping checks only to the detected/local router.",8,MUTED).pack(anchor="w",padx=16,pady=(0,14))

        ctl=self.card(left,"Controls"); ctl.pack(fill="x")
        self.start=tk.Button(ctl,text="▶   START MONITORING",command=self.start_monitor,bg=PURPLE,fg="white",activebackground="#7546D8",relief="flat",bd=0,font=("Segoe UI",10,"bold"),pady=13,cursor="hand2")
        self.start.pack(fill="x",padx=16,pady=(4,8))
        self.stop=tk.Button(ctl,text="■   STOP",command=self.stop_monitor,bg=PANEL2,fg=TEXT,activebackground=BORDER,relief="flat",bd=0,font=("Segoe UI",9,"bold"),pady=11,state="disabled",cursor="hand2")
        self.stop.pack(fill="x",padx=16,pady=(0,8))
        tk.Button(ctl,text="EXPORT REPORT (CSV)",command=self.export,bg=PANEL,fg="#C4B5FD",activebackground=PANEL2,relief="flat",bd=0,font=("Segoe UI",9,"bold"),pady=10,cursor="hand2").pack(fill="x",padx=16,pady=(0,6))
        tk.Button(ctl,text="✉  INTERNET MESSENGER",command=lambda:InternetMessenger(self.root),bg="#26304A",fg="#C4B5FD",activebackground=BORDER,relief="flat",bd=0,font=("Segoe UI",9,"bold"),pady=11,cursor="hand2").pack(fill="x",padx=16,pady=(0,12))

        metrics=tk.Frame(right,bg=BG); metrics.pack(fill="x")
        self.values={}
        for name,key in [("LATENCY","latency"),("PACKET LOSS","loss"),("SAMPLES","count")]:
            c=self.card(metrics,name); c.pack(side="left",fill="both",expand=True,padx=(0,10) if key!="count" else 0)
            v=self.label(c,"—",23,TEXT,True); v.pack(anchor="w",padx=14,pady=(0,14)); self.values[key]=v

        graph=self.card(right,"Live latency")
        graph.pack(fill="both",expand=True,pady=(14,14))
        self.canvas=tk.Canvas(graph,bg=PANEL,highlightthickness=0,height=260); self.canvas.pack(fill="both",expand=True,padx=14,pady=(0,12))
        self.canvas.bind("<Configure>",lambda e:self.draw())
        log=self.card(right,"Event log"); log.pack(fill="both",expand=True)
        self.log=tk.Text(log,height=7,bg="#0D111C",fg="#B9C2D8",relief="flat",bd=0,font=("Consolas",9),padx=12,pady=10,state="disabled")
        self.log.pack(fill="both",expand=True,padx=14,pady=(0,14))
        self.write_log("BOMB DDOS Wi-Fi Router Lab initialized.")
        self.write_log("Safe mode: ping monitoring only; no traffic flooding or bot attacks.")
        tk.Label(self.root,text="AUTHORIZED LOCAL NETWORK DIAGNOSTICS  •  ICMP ECHO ONLY  •  NO STRESS ATTACKS",bg=BG,fg=MUTED,font=("Segoe UI",8)).pack(pady=(0,12))

    def write_log(self,msg):
        self.log.configure(state="normal"); self.log.insert("end",f"[{time.strftime('%H:%M:%S')}]  {msg}\n"); self.log.see("end"); self.log.configure(state="disabled")

    def detect_gateway(self):
        """Detect the active Windows default IPv4 gateway, independent of UI language."""
        candidates = []

        # Most reliable on current Windows: ask the routing table directly.
        try:
            ps = (
                "Get-NetRoute -AddressFamily IPv4 -DestinationPrefix '0.0.0.0/0' "
                "| Sort-Object RouteMetric, ifIndex "
                "| Select-Object -First 1 -ExpandProperty NextHop"
            )
            result = subprocess.run(
                ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps],
                capture_output=True, text=True, timeout=6, errors="ignore"
            )
            for line in result.stdout.splitlines():
                value = line.strip()
                try:
                    addr = ipaddress.ip_address(value)
                    if addr.version == 4 and not addr.is_unspecified and addr.is_private:
                        candidates.append(str(addr))
                except ValueError:
                    pass
        except Exception:
            pass

        # Fallback: parse ipconfig in any Windows display language.
        if not candidates:
            try:
                result = subprocess.run(
                    ["ipconfig"], capture_output=True, text=True, timeout=6,
                    errors="ignore", encoding="oem"
                )
                lines = result.stdout.splitlines()
                ipv4_re = r"(?<![0-9])(?:[0-9]{1,3}\.){3}[0-9]{1,3}(?![0-9])"
                for idx, line in enumerate(lines):
                    if re.search(r"default gateway|brama|gateway", line, re.I):
                        scan = line + (" " + lines[idx + 1] if idx + 1 < len(lines) else "")
                        for value in re.findall(ipv4_re, scan):
                            try:
                                addr = ipaddress.ip_address(value)
                                if addr.version == 4 and not addr.is_unspecified and addr.is_private:
                                    candidates.append(str(addr))
                            except ValueError:
                                pass
            except Exception:
                pass

        # Remove duplicates while preserving route priority.
        candidates = list(dict.fromkeys(candidates))
        if candidates:
            self.gateway = candidates[0]
            self.ip.delete(0, "end")
            self.ip.insert(0, self.gateway)
            self.write_log(f"Detected local default gateway: {self.gateway}")
        else:
            self.write_log("Gateway detection failed. Check that Wi-Fi is connected.")
            messagebox.showwarning(
                "Router not detected",
                "Nie udało się wykryć bramy IPv4. Połącz się z Wi-Fi i kliknij DETECT ROUTER ponownie. "
                "Możesz też sprawdzić adres w CMD poleceniem: ipconfig"
            )

    def valid_target(self):
        try:
            addr = ipaddress.ip_address(self.ip.get().strip())
            # Basic reachability checks only; reject non-unicast/special targets.
            if (addr.version != 4 or addr.is_unspecified or addr.is_multicast
                    or addr.is_reserved or str(addr) == "255.255.255.255"):
                raise ValueError
            if addr.is_global:
                answer = messagebox.askyesno(
                    "Public IP diagnostic",
                    "To IP jest publiczne. Kontynuuj tylko wtedy, gdy należy do Ciebie "
                    "lub masz zgodę na sprawdzanie jego dostępności. "
                    "Aplikacja wysyła wyłącznie pojedynczy ping w wybranym odstępie. Kontynuować?"
                )
                if not answer:
                    return None
            return str(addr)
        except ValueError:
            messagebox.showerror(
                "Invalid target",
                "Wpisz prawidłowy adres IPv4 (lokalny lub publiczny), np. 192.168.1.1."
            )
            return None

    def ping(self,target):
        args=["ping","-n","1","-w","1200",target] if platform.system()=="Windows" else ["ping","-c","1","-W","2",target]
        try:
            out=subprocess.run(args,capture_output=True,text=True,timeout=3,errors="ignore")
            m=re.search(r"time[=<]\s*([\d.,]+)\s*ms",out.stdout,re.I)
            if out.returncode==0 and m: return float(m.group(1).replace(",","."))
        except Exception: pass
        return None

    def check_once(self):
        target=self.valid_target()
        if not target:return
        def worker():
            result=self.ping(target); self.events.put(("sample",result,target))
        threading.Thread(target=worker,daemon=True).start()

    def start_monitor(self):
        target=self.valid_target()
        if not target:return
        if self.running:return
        self.running=True; self.samples=[]; self.start.config(state="disabled"); self.stop.config(state="normal")
        self.status.config(text="●  MONITORING",bg="#2A203D",fg="#C4B5FD")
        self.write_log(f"Monitoring started for router {target}.")
        threading.Thread(target=self.monitor_loop,args=(target,),daemon=True).start()

    def monitor_loop(self,target):
        while self.running:
            result=self.ping(target); self.events.put(("sample",result,target))
            delay={"1 second":1,"2 seconds":2,"5 seconds":5}.get(self.interval.get(),1)
            for _ in range(delay*10):
                if not self.running:break
                time.sleep(.1)
        self.events.put(("stopped",None,target))

    def stop_monitor(self):
        self.running=False

    def _poll(self):
        try:
            while True:
                typ,val,target=self.events.get_nowait()
                if typ=="sample":
                    self.samples.append((datetime.datetime.now().isoformat(timespec="seconds"),val))
                    self.samples=self.samples[-5000:]
                    if val is None:self.write_log(f"No ping response from {target}.")
                    else:self.write_log(f"Router response: {val:.1f} ms")
                    self.update_metrics(); self.draw()
                elif typ=="stopped":
                    self.start.config(state="normal"); self.stop.config(state="disabled")
                    self.status.config(text="●  STOPPED",bg="#2B1A22",fg=RED)
                    self.write_log("Monitoring stopped.")
        except queue.Empty: pass
        self.root.after(150,self._poll)

    def update_metrics(self):
        vals=[v for _,v in self.samples]
        good=[v for v in vals if v is not None]
        if good:
            self.values["latency"].config(text=f"{statistics.mean(good):.1f} ms")
        else:self.values["latency"].config(text="—")
        loss=(len(vals)-len(good))/len(vals)*100 if vals else 0
        self.values["loss"].config(text=f"{loss:.1f}%")
        self.values["count"].config(text=str(len(vals)))

    def draw(self):
        c=self.canvas; c.delete("all"); w=max(c.winfo_width(),300); h=max(c.winfo_height(),180)
        for i in range(1,5):
            y=int(i*h/5); c.create_line(0,y,w,y,fill=BORDER,dash=(2,5))
        vals=[v for _,v in self.samples[-80:]]
        if not vals:return
        good=[v for v in vals if v is not None]; peak=max([max(good) if good else 1,50])
        pts=[]
        for i,v in enumerate(vals):
            x=10+i*(w-20)/max(len(vals)-1,1)
            y=h-18-(min(v,peak)/peak)*(h-42) if v is not None else h-18
            pts.extend((x,y))
        if len(pts)>=4:c.create_line(*pts,fill=PURPLE,width=2,smooth=True)
        c.create_text(12,12,anchor="nw",text="PING LATENCY  •  LAST 80 SAMPLES",fill=MUTED,font=("Segoe UI",8,"bold"))

    def export(self):
        if not self.samples:
            messagebox.showinfo("No data","Run monitoring first to collect samples."); return
        path=filedialog.asksaveasfilename(defaultextension=".csv",filetypes=[("CSV files","*.csv")],initialfile="bomb-ddos-router-report.csv")
        if not path:return
        with open(path,"w",newline="",encoding="utf-8-sig") as f:
            writer=csv.writer(f); writer.writerow(["timestamp","latency_ms","status"])
            for stamp,val in self.samples:writer.writerow([stamp,"" if val is None else val,"timeout" if val is None else "ok"])
        self.write_log(f"CSV report exported: {path}")
        messagebox.showinfo("Export complete","Router monitoring report saved.")

if __name__=="__main__":
    root=tk.Tk(); app=RouterLab(root); root.mainloop()
