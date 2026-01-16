# ------------------------------------------------------------------------------------
# Developed by Carpathian, LLC.
# ------------------------------------------------------------------------------------
# Legal Notice: Distribution Authorized.
# ------------------------------------------------------------------------------------
# Notes:
# - Simple Flask test application for deployment testing
# - Includes test endpoints for health checks and API key validation
# - Auto-generates .env file with default keys on first run
# ------------------------------------------------------------------------------------

"""
Carpathian Deployment Example - Flask
A minimal Flask application for testing automated deployments
"""

from flask import Flask, jsonify, request
from datetime import datetime
import os
import secrets

app = Flask(__name__)

# Determine project root (parent directory of src/)
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV_FILE = os.path.join(PROJECT_ROOT, '.env')

# Auto-create .env file in project root if it doesn't exist
if not os.path.exists(ENV_FILE):
    default_api_key = 'carpathian_test_' + secrets.token_hex(16)
    default_secret = secrets.token_hex(32)
    with open(ENV_FILE, 'w') as f:
        f.write(f"API_KEY={default_api_key}\n")
        f.write(f"SECRET_KEY={default_secret}\n")
        f.write(f"ENVIRONMENT=development\n")
    print(f"Created {ENV_FILE} with default keys. Please update them for production!")

# Load environment variables from .env in project root
from dotenv import load_dotenv
load_dotenv(ENV_FILE)

# Get API configuration
API_KEY = os.environ.get('API_KEY', 'carpathian_test_default')
USING_DEFAULT_KEY = API_KEY.startswith('carpathian_test_')

# Deployment metadata (updated by GitHub Actions)
DEPLOYMENT_INFO = {
    'version': '1.0.0',
    'deployed_at': None,
    'commit_sha': os.environ.get('COMMIT_SHA', 'unknown'),
    'branch': os.environ.get('BRANCH', 'unknown')
}


@app.route('/')
def home():
    """Home page"""
    key_warning = ""
    if USING_DEFAULT_KEY:
        key_warning = """
    <div style="background:#fef3c7; border:1px solid #f59e0b; border-radius:8px; padding:12px; margin:1.5em 0; color:#92400e;">
        <p style="font-size:0.9em; margin:0.3em 0;"><strong>WARNING:</strong> Using default API keys</p>
        <p style="font-size:0.85em; margin:0.3em 0;">Update your <code>.env</code> file for production use</p>
    </div>"""

    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Carpathian Cloud - Flask Deployment</title>
</head>
<body style="margin:0; padding:0; background:#f1f5f9; font-family:-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, 'Open Sans', 'Helvetica Neue', sans-serif; color:#1e293b; display:flex; align-items:center; justify-content:center; min-height:100vh; text-align:center;">
<div style="max-width:600px; padding:20px;">
    <img src="https://api.carpathian.ai/static/images/carpathian-logo-icon-only-color.png" alt="Carpathian Logo" style="max-width:180px; height:auto; margin-bottom:20px;">
    <h1 style="font-size:2.5em; margin-bottom:0.4em; color:#134A86;">Your Cloud. Limitless Potential.</h1>
    <br>
    <p style="color:#22c55e; font-weight:600; font-size:1.1em; margin:0.2em 0;">Online</p>
    <br>
    <p style="font-size:1em; margin:0.5em 0 1.5em;">Your Flask app is now online and reachable by the internet!</p>
    {key_warning}
    <div style="background:#fff; border-radius:8px; padding:16px; margin:1.5em 0; border:1px solid #e2e8f0; text-align:left;">
        <p style="font-size:1em; color:#134A86; font-weight:600; margin:0 0 0.8em 0;">Test Endpoints</p>
        <p style="font-size:0.85em; color:#64748b; margin:0.3em 0;"><a href="/health" style="color:#1B8FF2; text-decoration:none;">/health</a> - Always returns healthy</p>
        <p style="font-size:0.85em; color:#64748b; margin:0.3em 0;"><a href="/unhealthy" style="color:#1B8FF2; text-decoration:none;">/unhealthy</a> - Always returns unhealthy</p>
        <p style="font-size:0.85em; color:#64748b; margin:0.3em 0;"><a href="/api/protected" style="color:#1B8FF2; text-decoration:none;">/api/protected</a> - Requires API key</p>
        <p style="font-size:0.85em; color:#64748b; margin:0.3em 0;"><a href="/api/endpoints" style="color:#1B8FF2; text-decoration:none;">/api/endpoints</a> - List all endpoints</p>
    </div>
    <p style="color:#64748b; font-size:0.85em;">Proudly hosted with <a href="https://carpathian.ai" style="color:#64748b; text-decoration:underline;">Carpathian Cloud</a></p>
</div>
</body>
</html>""".format(
        key_warning=key_warning
    )


@app.route('/health')
def health():
    """Health check endpoint - Always returns healthy"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat(),
        'service': 'carpathian-flask-example',
        'message': 'All systems operational'
    }), 200


@app.route('/unhealthy')
def unhealthy():
    """Unhealthy endpoint - Always returns unhealthy (for testing)"""
    return jsonify({
        'status': 'unhealthy',
        'timestamp': datetime.utcnow().isoformat(),
        'service': 'carpathian-flask-example',
        'message': 'Service degraded (test endpoint)',
        'errors': ['Database connection timeout', 'Cache unavailable']
    }), 503


@app.route('/api/protected')
def protected():
    """Protected endpoint - Requires valid API key"""
    auth_header = request.headers.get('Authorization')
    api_key = request.headers.get('X-API-Key')

    # Check for API key in header
    if auth_header and auth_header.startswith('Bearer '):
        provided_key = auth_header.split(' ')[1]
    elif api_key:
        provided_key = api_key
    else:
        return jsonify({
            'error': 'Missing API key',
            'message': 'Please provide API key in Authorization header or X-API-Key header',
            'example': 'Authorization: Bearer YOUR_API_KEY'
        }), 401

    # Validate API key
    if provided_key == API_KEY:
        return jsonify({
            'status': 'success',
            'message': 'Access granted to protected resource',
            'timestamp': datetime.utcnow().isoformat(),
            'data': {
                'user_id': 'demo_user',
                'permissions': ['read', 'write'],
                'quota_remaining': 9500
            }
        }), 200
    else:
        return jsonify({
            'error': 'Invalid API key',
            'message': 'The provided API key is not valid'
        }), 403


@app.route('/api/endpoints')
def endpoints():
    """List all available endpoints"""
    endpoint_list = [
        {
            'path': '/',
            'methods': ['GET'],
            'description': 'Home page with deployment info',
            'requires_auth': False
        },
        {
            'path': '/health',
            'methods': ['GET'],
            'description': 'Health check - Always returns healthy (200)',
            'requires_auth': False,
            'test_url': request.host_url.rstrip('/') + '/health'
        },
        {
            'path': '/unhealthy',
            'methods': ['GET'],
            'description': 'Unhealthy endpoint - Always returns unhealthy (503)',
            'requires_auth': False,
            'test_url': request.host_url.rstrip('/') + '/unhealthy'
        },
        {
            'path': '/api/protected',
            'methods': ['GET'],
            'description': 'Protected endpoint - Requires API key in Authorization header',
            'requires_auth': True,
            'test_url': request.host_url.rstrip('/') + '/api/protected',
            'example': f'curl -H "Authorization: Bearer {API_KEY}" {request.host_url.rstrip("/")}/api/protected'
        },
        {
            'path': '/api/endpoints',
            'methods': ['GET'],
            'description': 'This endpoint - Lists all available endpoints',
            'requires_auth': False
        },
        {
            'path': '/info',
            'methods': ['GET'],
            'description': 'Deployment and server information',
            'requires_auth': False
        }
    ]

    return jsonify({
        'total_endpoints': len(endpoint_list),
        'endpoints': endpoint_list,
        'api_key_format': 'Authorization: Bearer YOUR_API_KEY or X-API-Key: YOUR_API_KEY',
        'current_api_key': API_KEY if USING_DEFAULT_KEY else '***hidden***'
    }), 200


@app.route('/info')
def info():
    """Deployment information endpoint"""
    return jsonify({
        'deployment': DEPLOYMENT_INFO,
        'server_time': datetime.utcnow().isoformat(),
        'python_version': os.sys.version,
        'environment': os.environ.get('ENVIRONMENT', 'production'),
        'using_default_keys': USING_DEFAULT_KEY
    })


# For running with run.py or as a module
# Use: python run.py to start the server
