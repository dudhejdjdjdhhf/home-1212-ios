import os
import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from fastembed import TextEmbedding

os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'
print("Loading BAAI/bge-small-zh-v1.5 model...")
model = TextEmbedding('BAAI/bge-small-zh-v1.5')
print("Model loaded successfully!")

class EmbeddingHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path == '/embed':
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length).decode('utf-8')
            try:
                data = json.loads(body)
                texts = data.get('texts', [])
                if isinstance(texts, str):
                    texts = [texts]
                
                embeddings = [e.tolist() for e in model.embed(texts)]
                
                res = json.dumps({'embeddings': embeddings}).encode('utf-8')
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.send_header('Content-Length', str(len(res)))
                self.end_headers()
                self.wfile.write(res)
            except Exception as e:
                err = json.dumps({'error': str(e)}).encode('utf-8')
                self.send_response(500)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(err)
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        pass

if __name__ == '__main__':
    server = HTTPServer(('127.0.0.1', 8001), EmbeddingHandler)
    print("Embedding service listening on 127.0.0.1:8001")
    server.serve_forever()
