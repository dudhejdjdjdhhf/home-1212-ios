import http.server
import socketserver
import json
import os
import subprocess

PORT = 12120
DUMP_DIR = "/root/1212/data/aru_dump"
os.makedirs(DUMP_DIR, exist_ok=True)

class Handler(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        data = json.loads(post_data.decode('utf-8'))
        
        page = data.get("page", 0)
        file_path = os.path.join(DUMP_DIR, f"batch_{page:04d}.json")
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
            
        # 顺便直接调用导入脚本灌进数据库
        cmd = f"cd /root/1212/server && npx tsx scripts/import_messages.ts {file_path}"
        subprocess.run(cmd, shell=True)
        
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps({"status": "ok", "saved": file_path}).encode('utf-8'))

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

print(f"Starting dump receiver on port {PORT}...")
with socketserver.TCPServer(("0.0.0.0", PORT), Handler) as httpd:
    httpd.serve_forever()
