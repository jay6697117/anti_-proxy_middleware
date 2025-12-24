import logging
from flask import Flask, request, Response
import requests
import json

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

TARGET_URL = "http://127.0.0.1:8045"
LISTEN_PORT = 8046

def sanitize_payload(data):
    """
    Recursively remove 'exclusiveMinimum' from the JSON data.
    """
    if isinstance(data, dict):
        # Create a copy of keys to avoid runtime error during iteration
        for key in list(data.keys()):
            if key == 'exclusiveMinimum':
                del data[key]
            else:
                sanitize_payload(data[key])
    elif isinstance(data, list):
        for item in data:
            sanitize_payload(item)
    return data

@app.route('/', defaults={'path': ''}, methods=['GET', 'POST', 'PUT', 'DELETE', 'PATCH'])
@app.route('/<path:path>', methods=['GET', 'POST', 'PUT', 'DELETE', 'PATCH'])
def proxy(path):
    # Construct the full URL to the target
    url = f"{TARGET_URL}/{path}"

    # Get the request headers (excluding Host to avoid conflicts)
    headers = {key: value for (key, value) in request.headers if key != 'Host'}

    # Process and sanitize the JSON body if it exists
    data = request.get_data()
    if request.is_json:
        try:
            json_data = request.get_json()
            sanitized_data = sanitize_payload(json_data)
            data = json.dumps(sanitized_data).encode('utf-8')
            # Update Content-Length since the body size might have changed
            headers['Content-Length'] = str(len(data))
            logger.info(f"Sanitized request to {url}")
        except Exception as e:
            logger.error(f"Failed to sanitize JSON: {e}")

    # Forward the request to the target
    try:
        resp = requests.request(
            method=request.method,
            url=url,
            headers=headers,
            data=data,
            params=request.args,
            cookies=request.cookies,
            allow_redirects=False,
            stream=True
        )

        # Exclude some headers that might interfere with the response
        excluded_headers = ['content-encoding', 'content-length', 'transfer-encoding', 'connection']
        headers = [
            (name, value) for (name, value) in resp.raw.headers.items()
            if name.lower() not in excluded_headers
        ]

        # Return the response as a stream
        return Response(
            resp.iter_content(chunk_size=1024),
            status=resp.status_code,
            headers=headers
        )
    except Exception as e:
        logger.error(f"Proxy error: {e}")
        return f"Proxy Error: {e}", 502

if __name__ == '__main__':
    print(f"Starting sanitization proxy on port {LISTEN_PORT} -> {TARGET_URL}")
    print(f"Usage: export ANTHROPIC_BASE_URL=http://127.0.0.1:{LISTEN_PORT}")
    app.run(host='127.0.0.1', port=LISTEN_PORT, debug=False)
