import http.server
import os

class UploadHandler(http.server.BaseHTTPRequestHandler):
    def do_PUT(self):
        length = int(self.headers.get('Content-Length', 0))
        data = self.rfile.read(length)
        path = '/var/www/1212/dist/1212-native.ipa'
        with open(path, 'wb') as f:
            f.write(data)
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b'OK')
        print(f'Received {len(data)} bytes -> {path}')

    def do_POST(self):
        self.do_PUT()

httpd = http.server.HTTPServer(('0.0.0.0', 9999), UploadHandler)
print('Upload server on :9999')
httpd.serve_forever()
