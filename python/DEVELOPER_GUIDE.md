# LilyChant IDE - Developer Guide

This guide explains the IDE architecture and how to extend it.

## Project Structure

```
python/
├── ide_server.py           # Flask backend
├── ide.html                # Frontend UI
├── requirements.txt        # Python dependencies
├── run_ide.sh              # Startup script
├── Dockerfile              # Docker configuration
├── docker-compose.yml      # Docker Compose setup
├── test_ide_setup.py       # Dependency checker
├── lilychant/              # Core package
│   ├── parser.py           # Grammar and parser
│   ├── generator.py        # LilyPond code generator
│   ├── validator.py        # Validation logic
│   ├── model.py            # Data model (AST)
│   └── main.py             # CLI interface
└── docs/
    ├── QUICKSTART.md       # Quick start guide
    ├── IDE_README.md       # Full documentation
    └── IDE_IMPLEMENTATION.md  # This file
```

## Backend Architecture

### Flask Server (`ide_server.py`)

The server has the following structure:

```python
# Initialize Flask app
app = Flask(__name__, static_folder=SCRIPT_DIR)

# API Endpoints
@app.route('/api/parse', methods=['POST'])
@app.route('/api/generate', methods=['POST'])
@app.route('/api/compile', methods=['POST'])
@app.route('/api/pdf', methods=['GET'])

# Static files
@app.route('/')
```

### API Endpoints

#### POST `/api/parse`
**Purpose**: Validate `.lyc` syntax

**Request**:
```json
{
  "content": "Tone myTone\n    ..."
}
```

**Response (Success)**:
```json
{
  "success": true,
  "message": "Parsed successfully"
}
```

**Response (Error)**:
```json
{
  "success": false,
  "error": "Error message",
  "type": "ParsingError"
}
```

#### POST `/api/generate`
**Purpose**: Generate LilyPond code

**Request**:
```json
{
  "content": "Tone myTone\n    ...",
  "validate": true
}
```

**Response (Success)**:
```json
{
  "success": true,
  "lilypond": "\\relative c' { c4 d4 e4 f4 }"
}
```

**Response (Error)**:
```json
{
  "success": false,
  "error": "Validation errors",
  "errors": ["Line 5: Invalid tone reference"]
}
```

#### POST `/api/compile`
**Purpose**: Complete compilation: parse → validate → generate → lilypond → PDF

**Request**:
```json
{
  "content": "Tone myTone\n    ..."
}
```

**Response (Success)**:
```json
{
  "success": true,
  "message": "Compiled successfully",
  "lilypond": "...",
  "pdfReady": true
}
```

**Response (Error)**:
```json
{
  "success": false,
  "error": "LilyPond compilation failed",
  "stderr": "lilypond: warning: ..."
}
```

#### GET `/api/pdf`
**Purpose**: Retrieve generated PDF

**Response**: Binary PDF file with `application/pdf` MIME type

### Adding New API Endpoints

To add a new endpoint:

```python
@app.route('/api/new-feature', methods=['POST'])
def api_new_feature():
    """Description of the feature"""
    try:
        data = request.get_json()
        # Process request
        result = process(data)
        return jsonify({
            'success': True,
            'data': result
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
        }), 400
```

## Frontend Architecture

### HTML Structure (`ide.html`)

The page has three main sections:

```html
<body>
  <div class="header">
    <!-- Title and buttons -->
  </div>
  
  <div class="container">
    <div class="panel editor-panel">
      <!-- Monaco Editor -->
      <div id="editor"></div>
    </div>
    
    <div class="sidebar">
      <div class="console-panel">
        <!-- Console output -->
      </div>
      <div class="preview-panel">
        <!-- PDF preview -->
      </div>
    </div>
  </div>
  
  <div class="status-bar">
    <!-- Status information -->
  </div>
</body>
```

### Monaco Editor Integration

```javascript
require(['vs/editor/editor.main'], function() {
    editor = monaco.editor.create(document.getElementById('editor'), {
        value: initialCode,
        language: 'plaintext',
        theme: 'vs-dark',
        // ... other options
    });
    
    // Listen for changes
    editor.onDidChangeModelContent(() => {
        currentContent = editor.getValue();
    });
});
```

### API Communication

All API calls use fetch:

```javascript
async function compile() {
    const response = await fetch('/api/compile', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ content: editor.getValue() })
    });
    
    const data = await response.json();
    if (data.success) {
        // Handle success
    } else {
        // Handle error
    }
}
```

## Extending the IDE

### Adding Syntax Highlighting

1. Create a Monaco language definition:

```javascript
monaco.languages.register({ id: 'lyc' });
monaco.languages.setMonarchTokensProvider('lyc', {
    tokenizer: {
        root: [
            [/Tone/, 'keyword'],
            [/Chant/, 'keyword'],
            [/[a-z]+/, 'identifier'],
            // ... more rules
        ]
    }
});
```

2. Update editor configuration:

```javascript
editor = monaco.editor.create(document.getElementById('editor'), {
    language: 'lyc',  // Changed from 'plaintext'
    // ...
});
```

### Adding Code Snippets

```javascript
monaco.languages.registerCompletionItemProvider('lyc', {
    provideCompletionItems: (model, position) => {
        return {
            suggestions: [
                {
                    label: 'Tone',
                    kind: monaco.languages.CompletionItemKind.Snippet,
                    insertText: 'Tone ${1:name}\n    Voices\n        ${2:Voice} ${3:Clef}',
                    insertTextRules: monaco.languages.CompletionItemInsertTextRule.InsertAsSnippet,
                    documentation: 'Insert a tone definition'
                },
                // ... more snippets
            ]
        };
    }
});
```

### Adding Auto-formatting

1. Add a format API endpoint:

```python
@app.route('/api/format', methods=['POST'])
def api_format():
    data = request.get_json()
    content = data.get('content', '')
    # Format the content
    formatted = format_lyc(content)
    return jsonify({'formatted': formatted})
```

2. Add button and handler in UI:

```javascript
document.getElementById('formatBtn').addEventListener('click', async () => {
    const response = await fetch('/api/format', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ content: editor.getValue() })
    });
    const data = await response.json();
    editor.setValue(data.formatted);
});
```

### Adding Export Formats

1. Add export API endpoint:

```python
@app.route('/api/export/<format>', methods=['POST'])
def api_export(format):
    data = request.get_json()
    content = data.get('content', '')
    script = parse(content)
    
    if format == 'midi':
        # Generate MIDI
        midi_data = generate_midi(script)
        return send_file(midi_data, mimetype='audio/midi')
    elif format == 'musicxml':
        # Generate MusicXML
        xml_data = generate_musicxml(script)
        return send_file(xml_data, mimetype='application/xml')
```

2. Add UI buttons for export

### Adding Real-time Preview

1. Update `/api/compile` to auto-save state:

```python
# Store last compiled PDF
LAST_PDF = None

@app.route('/api/compile', methods=['POST'])
def api_compile():
    global LAST_PDF
    # ... compilation logic ...
    LAST_PDF = pdf_data
    return jsonify({'success': True})
```

2. Add auto-compile on changes:

```javascript
let autoCompileTimeout;

editor.onDidChangeModelContent(() => {
    clearTimeout(autoCompileTimeout);
    autoCompileTimeout = setTimeout(() => {
        // Auto-compile after 2 seconds of inactivity
        document.getElementById('compileBtn').click();
    }, 2000);
});
```

### Adding Project Support

1. Update backend to support multiple files:

```python
PROJECTS = {}

@app.route('/api/project/<project_id>/file/<file_id>', methods=['GET', 'POST'])
def api_project_file(project_id, file_id):
    # Handle project files
    pass
```

2. Add project browser in UI

### Adding Collaborative Editing

1. Use WebSocket for real-time sync:

```python
from flask_socketio import SocketIO, emit

socketio = SocketIO(app, cors_allowed_origins="*")

@socketio.on('content_change')
def on_content_change(data):
    emit('content_change', data, broadcast=True)
```

2. Update frontend to sync with other clients

## Performance Optimization

### Caching

```python
from functools import lru_cache

@lru_cache(maxsize=128)
def parse_cached(content):
    return parse(content)
```

### Async Compilation

```python
from threading import Thread

def compile_async(content, callback):
    def worker():
        result = compile_synchronously(content)
        callback(result)
    
    thread = Thread(target=worker)
    thread.start()
```

### Memory Management

```python
import gc

def cleanup_temp_files():
    """Cleanup old temporary files"""
    import os
    import time
    
    for filename in os.listdir(TEMP_DIR):
        filepath = os.path.join(TEMP_DIR, filename)
        if time.time() - os.path.getmtime(filepath) > 3600:  # 1 hour
            os.remove(filepath)

# Periodically cleanup
from apscheduler.schedulers.background import BackgroundScheduler
scheduler = BackgroundScheduler()
scheduler.add_job(cleanup_temp_files, 'interval', hours=1)
scheduler.start()
```

## Testing

### Unit Tests

```python
# test_ide_api.py
import unittest
from ide_server import app

class TestIDEAPI(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
    
    def test_parse_valid(self):
        response = self.app.post('/api/parse',
            json={'content': 'Tone test\n    Voices\n        S Treble'})
        self.assertTrue(response.json['success'])
    
    def test_parse_invalid(self):
        response = self.app.post('/api/parse',
            json={'content': 'Invalid syntax!@#$%'})
        self.assertFalse(response.json['success'])
```

### Integration Tests

```python
# test_ide_integration.py
def test_full_compilation():
    """Test the full compilation pipeline"""
    content = load_fixture('example.lyc')
    
    # Parse
    parse_response = client.post('/api/parse', json={'content': content})
    assert parse_response.json['success']
    
    # Generate
    gen_response = client.post('/api/generate', json={'content': content})
    assert gen_response.json['success']
    
    # Compile
    compile_response = client.post('/api/compile', json={'content': content})
    assert compile_response.json['success']
    
    # Get PDF
    pdf_response = client.get('/api/pdf')
    assert pdf_response.status_code == 200
```

## Debugging

### Enable Debug Logging

```python
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

logger.debug(f"Parsed: {script}")
logger.info(f"Generated {len(output)} bytes of LilyPond code")
logger.error(f"Compilation failed: {e}")
```

### Browser DevTools

Press `F12` to open browser developer tools:
- **Console**: JavaScript errors and logs
- **Network**: API requests and responses
- **Elements**: DOM inspection

## Deployment

### Production Setup

```bash
# Use Gunicorn instead of Flask dev server
pip install gunicorn

# Run with 4 workers
gunicorn -w 4 -b 0.0.0.0:5000 ide_server:app
```

### Docker Deployment

```bash
# Build image
docker build -t lilychant-ide .

# Run container
docker run -p 5000:5000 lilychant-ide
```

### Cloud Deployment (Heroku)

```bash
# Create Procfile
echo "web: gunicorn ide_server:app" > Procfile

# Deploy
git push heroku main
```

## Contributing

When extending the IDE:

1. **Follow the existing code style**
2. **Add docstrings to functions**
3. **Test new features thoroughly**
4. **Update documentation**
5. **Create pull requests for review**

## Resources

- [Flask Documentation](https://flask.palletsprojects.com/)
- [Monaco Editor](https://microsoft.github.io/monaco-editor/)
- [LilyPond Documentation](https://lilypond.org/doc/)
- [Lark Parser](https://lark-parser.readthedocs.io/)

Happy developing! 🎵
