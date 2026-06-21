from flask import Flask, request, Response, render_template
import requests
import webbrowser
import threading
import logging
import sys

app = Flask(__name__)

# This hides the messy default Flask server logs for a clean terminal
cli = sys.modules['flask.cli']
cli.show_server_banner = lambda *x: None
log = logging.getLogger('werkzeug')
log.setLevel(logging.ERROR)

@app.route('/')
def index():
    # Serves your awesome Neon UI
    return render_template('index.html')

@app.route('/proxy')
def proxy():
    url = request.args.get('url')
    if not url:
        return "Error: No URL provided", 400

    try:
        # Pretend to be a standard web browser to avoid basic bot-blockers
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
        
        # Fetch the website
        resp = requests.get(url, headers=headers, stream=True, allow_redirects=True)
        
        # Strip headers that prevent iframe embedding
        excluded_headers = [
            'content-encoding', 'content-length', 'transfer-encoding', 'connection',
            'x-frame-options', 'content-security-policy', 'strict-transport-security'
        ]
        
        custom_headers = []
        for name, value in resp.raw.headers.items():
            if name.lower() not in excluded_headers:
                custom_headers.append((name, value))
        
        # Return the website's content to the iframe
        return Response(resp.content, resp.status_code, custom_headers)

    except Exception as e:
        return f"Proxy Connection Error: {str(e)}", 500

if __name__ == '__main__':
    # Cloud-ready boot sequence (No auto-browser)
    print("Neon Proxy is live on the cloud!")
    app.run(host='0.0.0.0', port=5000)