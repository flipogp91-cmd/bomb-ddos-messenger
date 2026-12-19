"""Temporary room-based message relay. Run behind HTTPS in production."""
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from pathlib import Path
import json, secrets, string, time, threading, os

ROOT=Path(__file__).parent
rooms={}; lock=threading.Lock(); TTL=3600; MAX_MESSAGES=100

def clean():
    now=time.time()
    with lock:
        for code,room in list(rooms.items()):
            if now-room['created']>TTL: del rooms[code]

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def send_json(self,obj,status=200):
        raw=json.dumps(obj).encode(); self.send_response(status); self.send_header('Content-Type','application/json; charset=utf-8'); self.send_header('Content-Length',str(len(raw))); self.send_header('Access-Control-Allow-Origin','*'); self.end_headers(); self.wfile.write(raw)
    def do_OPTIONS(self):
        self.send_response(204); self.send_header('Access-Control-Allow-Origin','*'); self.send_header('Access-Control-Allow-Methods','GET, POST, OPTIONS'); self.send_header('Access-Control-Allow-Headers','Content-Type'); self.end_headers()
    def do_GET(self):
        parsed=urlparse(self.path)
        if parsed.path=='/api/messages':
            q=parse_qs(parsed.query); code=q.get('room',[''])[0].upper(); after=int(q.get('after',['0'])[0])
            clean()
            with lock:
                room=rooms.get(code)
                if not room: return self.send_json({'error':'Pokój nie istnieje lub wygasł.'},404)
                msgs=[m for m in room['messages'] if m['id']>after]
            return self.send_json({'messages':msgs})
        path=ROOT/'static'/'index.html'
        raw=path.read_bytes(); self.send_response(200); self.send_header('Content-Type','text/html; charset=utf-8'); self.send_header('Content-Length',str(len(raw))); self.end_headers(); self.wfile.write(raw)
    def do_POST(self):
        try: data=json.loads(self.rfile.read(int(self.headers.get('Content-Length','0'))))
        except Exception: return self.send_json({'error':'Nieprawidłowe dane.'},400)
        clean()
        if self.path=='/api/create':
            code=''.join(secrets.choice(string.ascii_uppercase+string.digits) for _ in range(8))
            with lock: rooms[code]={'created':time.time(),'messages':[],'next':1}
            return self.send_json({'room':code})
        if self.path=='/api/send':
            code=str(data.get('room','')).upper(); msg=str(data.get('text','')).strip()
            if len(msg)<1 or len(msg)>500: return self.send_json({'error':'Wiadomość musi mieć 1–500 znaków.'},400)
            with lock:
                room=rooms.get(code)
                if not room: return self.send_json({'error':'Nie znaleziono pokoju.'},404)
                if len(room['messages'])>=MAX_MESSAGES: room['messages'].pop(0)
                room['messages'].append({'id':room['next'],'text':msg,'time':int(time.time())}); room['next']+=1
            return self.send_json({'ok':True})
        self.send_json({'error':'Nieznany endpoint.'},404)

if __name__=='__main__':
    port = int(os.environ.get('PORT', '8080'))
    print(f'BOMB DDOS relay listening on port {port}')
    ThreadingHTTPServer(('0.0.0.0', port), Handler).serve_forever()
