"""
Flask server for LilyChant IDE.
Provides API endpoints for parsing, validating, and generating LilyPond/PDF output.
"""
import os
import json
import tempfile
import subprocess
from pathlib import Path
from flask import Flask, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
from lilychant.parser import parse
from lilychant.generator import generate
from lilychant.validator import validate, ValidationError


# Get the directory where this script is located
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__, static_folder=SCRIPT_DIR)
CORS(app)

# Store temp files for session
TEMP_DIR = tempfile.mkdtemp()


@app.route('/api/parse', methods=['POST'])
def api_parse():
    """Parse .lyc content and return AST or errors."""
    try:
        data = request.get_json()
        content = data.get('content', '')
        
        script = parse(content)
        return jsonify({
            'success': True,
            'message': 'Parsed successfully',
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'type': type(e).__name__,
        }), 400


@app.route('/api/generate', methods=['POST'])
def api_generate():
    """Generate LilyPond code from .lyc content."""
    try:
        data = request.get_json()
        content = data.get('content', '')
        validate_first = data.get('validate', True)
        
        # Parse
        script = parse(content)
        
        # Validate if requested
        if validate_first:
            errors = validate(script)
            if errors:
                error_messages = []
                for error in errors:
                    if error.line:
                        error_messages.append(f"Line {error.line}: {error.message}")
                    else:
                        error_messages.append(error.message)
                return jsonify({
                    'success': False,
                    'error': 'Validation errors',
                    'errors': error_messages,
                }), 400
        
        # Generate
        output = generate(script)
        
        return jsonify({
            'success': True,
            'lilypond': output,
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'type': type(e).__name__,
        }), 400


@app.route('/api/compile', methods=['POST'])
def api_compile():
    """Compile .lyc to PDF via LilyPond."""
    try:
        data = request.get_json()
        content = data.get('content', '')
        
        # Parse and generate
        script = parse(content)
        errors = validate(script)
        if errors:
            error_messages = []
            for error in errors:
                if error.line:
                    error_messages.append(f"Line {error.line}: {error.message}")
                else:
                    error_messages.append(error.message)
            return jsonify({
                'success': False,
                'error': 'Validation errors',
                'errors': error_messages,
            }), 400
        
        output = generate(script)
        
        # Write LilyPond file
        ly_file = os.path.join(TEMP_DIR, 'temp.ly')
        with open(ly_file, 'w', encoding='utf-8') as f:
            f.write(output)
        
        # Compile to PDF
        pdf_file = os.path.join(TEMP_DIR, 'temp.pdf')
        result = subprocess.run(
            ['lilypond', '-o', TEMP_DIR, '-dno-point-and-click', ly_file],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode != 0:
            return jsonify({
                'success': False,
                'error': 'LilyPond compilation failed',
                'stdout': result.stdout,
                'stderr': result.stderr,
            }), 400
        
        # Check if PDF was created
        if not os.path.exists(pdf_file):
            return jsonify({
                'success': False,
                'error': 'PDF file was not generated',
            }), 400
        
        return jsonify({
            'success': True,
            'message': 'Compiled successfully',
            'lilypond': output,
            'pdfReady': True,
        })
    
    except subprocess.TimeoutExpired:
        return jsonify({
            'success': False,
            'error': 'LilyPond compilation timeout',
        }), 400
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'type': type(e).__name__,
        }), 400


@app.route('/api/pdf', methods=['GET'])
def api_pdf():
    """Retrieve the generated PDF."""
    pdf_file = os.path.join(TEMP_DIR, 'temp.pdf')
    if os.path.exists(pdf_file):
        return send_file(pdf_file, mimetype='application/pdf')
    return jsonify({'error': 'PDF not found'}), 404


@app.route('/')
def index():
    """Serve the IDE interface."""
    return send_from_directory(SCRIPT_DIR, 'ide.html', mimetype='text/html')


@app.route('/ide.html')
def ide_html():
    """Serve the IDE interface."""
    return send_from_directory(SCRIPT_DIR, 'ide.html', mimetype='text/html')


if __name__ == '__main__':
    app.run(debug=True, port=5000)
