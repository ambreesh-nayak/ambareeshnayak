import hmac
import os

from flask import Flask, render_template, request, jsonify
from phonenumbers_example import analyze
from incoming_processor import process_incoming

WEBHOOK_SECRET_HEADER = 'X-Webhook-Secret'

app = Flask(__name__)


def debug_enabled():
    """Debug mode is off unless FLASK_DEBUG is set to 1, true or yes."""
    return os.environ.get('FLASK_DEBUG', '').strip().lower() in ('1', 'true', 'yes')


@app.route('/', methods=['GET'])
def index():
    return render_template('index.html')


@app.route('/analyze', methods=['POST'])
def analyze_route():
    number = request.form.get('number')
    region = request.form.get('region') or None
    result = analyze(number, region=region)
    return render_template('result.html', result=result, number=number, region=region)


@app.route('/webhook', methods=['POST'])
def webhook():
    """Webhook endpoint to receive incoming call events (JSON).

    Callers must send the shared secret from the WEBHOOK_SECRET environment
    variable in the X-Webhook-Secret header. If WEBHOOK_SECRET is not set, the
    endpoint refuses every request.

    Expected JSON payload should include a caller field (e.g. 'caller', 'from', 'caller_id', etc.).
    Returns HTML result page showing processed metadata.
    """
    secret = os.environ.get('WEBHOOK_SECRET', '')
    if not secret:
        return jsonify({'error': 'webhook is not configured'}), 503
    supplied = request.headers.get(WEBHOOK_SECRET_HEADER, '')
    if not hmac.compare_digest(supplied.encode(), secret.encode()):
        return jsonify({'error': 'unauthorized'}), 401

    data = request.get_json(silent=True) or {}
    if not data:
        return jsonify({'error': 'missing json payload'}), 400
    result = process_incoming(data, default_region=data.get('default_region'))
    return render_template('result.html', result=result, number=result.get('extracted'), region=result.get('region'))


@app.route('/api/analyze', methods=['POST'])
def api_analyze():
    data = request.get_json(silent=True) or {}
    number = data.get('number')
    region = data.get('region')
    if not number:
        return jsonify({'error': 'missing number'}), 400
    return jsonify(analyze(number, region=region))


if __name__ == '__main__':
    app.run(debug=debug_enabled(), host='127.0.0.1', port=5000)
