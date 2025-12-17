"""
Frontend HTTP Server
Serves the index.html file for the Movie Analytics frontend
"""

from http.server import HTTPServer, SimpleHTTPRequestHandler
import os

class CORSRequestHandler(SimpleHTTPRequestHandler):
    """HTTP handler with CORS support"""
    
    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()
    
    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()
    
    def log_message(self, format, *args):
        """Suppress default logging"""
        pass

def start_frontend_server(port=3000):
    """Start frontend server"""
    print("\n" + "="*60)
    print("🌐 MOVIE ANALYTICS - FRONTEND SERVER")
    print("="*60)
    print(f"[FRONTEND] Starting on http://localhost:{port}")
    print(f"[FRONTEND] Serving files from: {os.getcwd()}")
    print(f"\n✨ Open in browser: http://localhost:{port}/index.html")
    print("="*60 + "\n")
    
    server = HTTPServer(('0.0.0.0', port), CORSRequestHandler)
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[FRONTEND] Shutting down...")
        server.shutdown()

if __name__ == "__main__":
    start_frontend_server()
