from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
import secrets,webbrowser,subprocess,ipaddress,socket,sys
import qr
root=Path(__file__).resolve().parent
game=(root/'BoomV7.html').read_bytes()
key='/'+secrets.token_hex(8)
def page(url):
    q=qr.QRCode();q.typeNumber=5;q.errorCorrectLevel=qr.ErrorCorrectLevel.M;q.addData(url);q.make()
    dots=''.join(f'<rect x="{x+4}" y="{y+4}" width="1" height="1"/>' for y,row in enumerate(q.modules) for x,v in enumerate(row) if v)
    return f"""<!doctype html><meta charset=utf-8><title>爆爆狸 · 手机扫码</title>
    <body style="text-align:center;background:#133b45;color:white;font:18px system-ui;padding:30px">
    <h1>🦝 爆爆狸大冒险</h1><p>手机连上同一 Wi-Fi，用相机扫码</p>
    <svg width="360" height="360" viewBox="0 0 45 45" style="background:white">{dots}</svg>
    <p><a style="color:#ffdf80" href="{url}">{url}</a></p>游戏期间请保持终端打开。按 Control + C 停止共享。</body>""".encode()
class Game(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path!=key:self.send_error(404);return
        self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(game)));self.end_headers();self.wfile.write(game)
    def log_message(self,*args):pass
def address():
    if len(sys.argv)>1:return str(ipaddress.IPv4Address(sys.argv[1]))
    for dev in ['en0','en1','en2','en3']:
        try:
            ip=subprocess.check_output(['/usr/sbin/ipconfig','getifaddr',dev],stderr=subprocess.DEVNULL).decode().strip()
            if ipaddress.ip_address(ip).is_private:return ip
        except Exception:pass
    sys.exit('请连接 Wi-Fi，或运行 python3 server.py 本机局域网IP')
if __name__=='__main__':
    ip=address()
    with ThreadingHTTPServer((ip,0),Game) as srv:
        url=f'http://{ip}:{srv.server_port}{key}'
        print('手机访问',url,flush=True)
        file=root/'Scan.html';file.write_bytes(page(url));webbrowser.open(file.as_uri())
        try:srv.serve_forever()
        except KeyboardInterrupt:pass
