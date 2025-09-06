from flask import Flask, render_template, request, jsonify, send_file
import json
import os
from test_generator import TestCaseGenerator
from datetime import datetime

app = Flask(__name__)
generator = TestCaseGenerator()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/simple')
def simple():
    return render_template('simple.html')

@app.route('/generate', methods=['POST'])
def generate_test_cases():
    try:
        requirements = request.json.get('requirements', '')
        output_format = request.json.get('format', 'json')
        
        if not requirements.strip():
            return jsonify({'error': 'Requirements cannot be empty'}), 400
        
        # Generate test cases
        test_cases = generator.generate_test_cases(requirements)
        
        if output_format == 'file':
            # Generate file download
            filename = f"test_cases_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            filepath = os.path.join('outputs', filename)
            os.makedirs('outputs', exist_ok=True)
            
            with open(filepath, 'w') as f:
                json.dump(test_cases, f, indent=2)
            
            return jsonify({
                'success': True,
                'download_url': f'/download/{filename}',
                'test_cases': test_cases
            })
        else:
            return jsonify({
                'success': True,
                'test_cases': test_cases
            })
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/download/<filename>')
def download_file(filename):
    filepath = os.path.join('outputs', filename)
    if os.path.exists(filepath):
        return send_file(filepath, as_attachment=True)
    return "File not found", 404

if __name__ == '__main__':
    app.run(debug=True) 