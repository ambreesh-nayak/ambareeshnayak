from flask import Flask, render_template, request, jsonify
from phonenumbers_example import analyze
from incoming_processor import process_incoming

try:
    import pycountry  # optional, used for nicer country names when needed
except Exception:
    pycountry = None

app = Flask(__name__)


@app.route('/', methods=['GET'])
def index():
    return render_template('index.html')


@app.route('/analyze', methods=['POST'])
def analyze_route():
    number = request.form.get('number')
    region = request.form.get('region') or None
    result = analyze(number, region=region)
    # If analyze didn't provide country_name, use region fallback
    if not result.get('country') and result.get('region'):
        if pycountry:
            try:
                c = pycountry.countries.get(alpha_2=result.get('region'))
                if c:
                    result['country'] = c.name
            except Exception:
                pass
    return render_template('result.html', result=result, number=number, region=region)


@app.route('/webhook', methods=['POST'])
def webhook():
    """Webhook endpoint to receive incoming call events (JSON).

    Expected JSON payload should include a caller field (e.g. 'caller', 'from', 'caller_id', etc.).
    Returns HTML result page showing processed metadata.
    """
    data = request.get_json() or {}
    if not data:
        return jsonify({'error': 'missing json payload'}), 400
    # allow raw call record in JSON
    result = process_incoming(data, default_region=data.get('default_region'))
    # Map country via pycountry fallback if needed
    if not result.get('country_name') and result.get('region') and pycountry:
        try:
            c = pycountry.countries.get(alpha_2=result.get('region'))
            if c:
                result['country_name'] = c.name
        except Exception:
            pass
    # render a friendly result page
    return render_template('result.html', result=result, number=result.get('extracted'), region=result.get('region'))


@app.route('/api/analyze', methods=['POST'])
def api_analyze():
    data = request.get_json() or {}
    number = data.get('number')
    region = data.get('region')
    if not number:
        return jsonify({'error': 'missing number'}), 400
    return jsonify(analyze(number, region=region))


if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
