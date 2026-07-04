import json
import mimetypes
import urllib.parse
from pathlib import Path
from datetime import datetime
from jinja2 import Environment, FileSystemLoader
from http.server import HTTPServer, BaseHTTPRequestHandler

env = Environment(loader=FileSystemLoader('template'))




class WebHomeworkHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        pr_url = urllib.parse.urlparse(self.path)
        path_str = pr_url.path
        
        if path_str == '/read':
            self.render_read_page()
            return
            
        if path_str == '/':
            file_path = Path('index.html')
        elif path_str == '/message.html' or path_str == '/message':
            file_path = Path('message.html')
        else:
            file_path = Path(path_str.lstrip('/'))
            
        if file_path.exists() and file_path.is_file():
            self.send_response(200)
            mime_type, _ = mimetypes.guess_type(file_path)
            self.send_header('Content-Type', mime_type or 'text/plain')
            self.end_headers()
            with open(file_path, 'rb') as f:
                self.wfile.write(f.read())
        else:
            self.send_response(404)
            self.send_header('Content-Type', 'text/html')
            self.end_headers()
            error_page = Path('error.html')
            if error_page.exists():
                with open(error_page, 'rb') as f:
                    self.wfile.write(f.read())
            else:
                self.wfile.write(b"<h1>404 Not Found</h1>")
    def do_POST(self):
        if self.path == '/message':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length).decode('utf-8')
            
            parsed_data = urllib.parse.parse_qs(post_data)
            username = parsed_data.get('username', [''])[0]
            message = parsed_data.get('message', [''])[0]
            
            timestamp = str(datetime.now())
            new_message = {
                "username": username,
                "message": message
            }
            json_file = Path('storage/data.json')
            
            if json_file.exists() and json_file.stat().st_size > 0:
                with open(json_file, 'r', encoding='utf-8') as f:
                    try:
                        db_data = json.load(f)
                    except json.JSONDecodeError:
                        db_data = {}
            else:
                db_data = {}
                
            db_data[timestamp] = new_message
            with open(json_file, 'w', encoding='utf-8') as f:
                json.dump(db_data, f, ensure_ascii=False, indent=2)
            self.send_response(302)
            self.send_header('Location', '/message.html')
            self.end_headers()
    def render_read_page(self):
        json_file = Path('storage/data.json')
        db_data = {}
        
        if json_file.exists() and json_file.stat().st_size > 0:
            with open(json_file, 'r', encoding='utf-8') as f:
                try:
                    db_data = json.load(f)
                except json.JSONDecodeError:
                    pass
                    
        try:
            template = env.get_template('read.html')
            html_content = template.render(messages=db_data)
            
            self.send_response(200)
            self.send_header('Content-Type', 'text/html')
            self.end_headers()
            self.wfile.write(html_content.encode('utf-8'))
        except Exception as e:
            self.send_response(500)
            self.end_headers()
            self.wfile.write(f"Error: {e}".encode('utf-8'))

def run(port=3000):
    server_address = ('', port)
    httpd = HTTPServer(server_address, WebHomeworkHandler)
    print(f"Server started on port {port}")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        httpd.server_close()

if __name__ == '__main__':
    run()