from flask import Flask, jsonify
from flask_cors import CORS
import os
import sys

# Add parent directories to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

app = Flask(__name__)
CORS(app)

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'healthy',
        'message': 'Trading API is running',
        'timestamp': '2025-07-22T12:30:00Z'
    })

@app.route('/api/test/data', methods=['GET'])
def test_data():
    return jsonify({
        'status': 'success',
        'data': {
            'portfolio': {
                'total_value': 10000.00,
                'cash': 5000.00,
                'invested': 5000.00,
                'profit_loss': 250.00
            },
            'positions': [
                {
                    'ticker': 'AAPL',
                    'shares': 10,
                    'avg_price': 150.00,
                    'current_price': 155.00,
                    'value': 1550.00,
                    'profit_loss': 50.00
                }
            ]
        }
    })

@app.route('/api/test/realtime', methods=['GET'])
def test_realtime():
    return jsonify({
        'status': 'success',
        'data': {
            'AAPL': {
                'price': 155.30,
                'change': 2.50,
                'change_percent': '+1.64%',
                'volume': 50000000,
                'timestamp': '2025-07-22T12:30:00Z'
            }
        }
    })

if __name__ == '__main__':
    print("Starting minimal test server...")
    app.run(host='0.0.0.0', port=5001, debug=True) 