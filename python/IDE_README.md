# LilyChant IDE

A web-based IDE for editing and compiling LilyChant `.lyc` files to musical scores in PDF format.

## Features

- **Monaco Editor**: Full-featured code editor with syntax support for `.lyc` files
- **Real-time Console**: View parsing errors and compilation messages
- **PDF Preview**: Generate and preview compiled scores
- **File Operations**: Create, open, and save `.lyc` files
- **One-Click Compilation**: Compile to LilyPond and PDF with a single button

## Requirements

- Python 3.7+
- Flask 2.0+
- Flask-CORS 3.0+
- LilyPond (for PDF generation)

### System Installation

**Ubuntu/Debian:**
```bash
sudo apt-get install lilypond
```

**macOS:**
```bash
brew install lilypond
```

**Windows:**
Download from https://lilypond.org/download.html

## Installation

1. Install Python dependencies:
```bash
cd python
pip install -r requirements.txt
```

2. Verify LilyPond is installed:
```bash
lilypond --version
```

## Running the IDE

### Option 1: Using the startup script
```bash
chmod +x run_ide.sh
./run_ide.sh
```

### Option 2: Direct execution
```bash
python ide_server.py
```

Then open your browser to **http://localhost:5000**

## Usage

1. **Create/Open a file**: Use the "New" or "Open" buttons to start editing
2. **Write LilyChant code**: Use the Monaco editor with full syntax highlighting
3. **Check console**: Errors and validation messages appear in the console panel
4. **Compile**: Click the "Compile" button to generate PDF
5. **Preview**: View the generated score in the PDF preview pane
6. **Save**: Export your `.lyc` file using the "Save" button

## LilyChant Syntax Overview

### Tone Definition
```
Tone myTone
    Voices
        Soprano Treble
        Bass Bass
    Phrase myPhrase
        Voice Soprano
            c'4 d'4 e'4 f'4
        Voice Bass
            c4 d4 e4 f4
```

### Chant
```
Chant "Title" Tone myTone
    <Your lyrics> here |
    <Next line> with syllables ||
```

### Special Characters
- `--`: Hyphen (connects syllables)
- `__`: Extender (extends note across syllables)
- `_`: Skip (rest with no lyric)
- `<>`: Word groups (syllables sung on one note)
- `|`: Single barline
- `||`: Double barline (ending)

## API Endpoints

### POST /api/parse
Parse and validate `.lyc` content.

```bash
curl -X POST http://localhost:5000/api/parse \
  -H "Content-Type: application/json" \
  -d '{"content": "Tone myTone..."}'
```

### POST /api/generate
Generate LilyPond code.

```bash
curl -X POST http://localhost:5000/api/generate \
  -H "Content-Type: application/json" \
  -d '{"content": "Tone myTone...", "validate": true}'
```

### POST /api/compile
Compile to LilyPond and PDF.

```bash
curl -X POST http://localhost:5000/api/compile \
  -H "Content-Type: application/json" \
  -d '{"content": "Tone myTone..."}'
```

### GET /api/pdf
Retrieve the generated PDF.

```bash
curl http://localhost:5000/api/pdf -o output.pdf
```

## Troubleshooting

### "lilypond: command not found"
- LilyPond is not installed. See Installation section above.

### "Can't find module 'lilychant'"
- Make sure you're running from the `python` directory or have installed the package with `pip install -e .`

### PDF not generating
- Check the console for LilyPond compilation errors
- Ensure your `.lyc` file follows the correct syntax
- Verify LilyPond is properly installed

### Port 5000 already in use
- Edit `ide_server.py` and change the `port=5000` parameter in the last line

## Architecture

- **Backend**: Flask server (`ide_server.py`)
  - Parses `.lyc` files using the Python parser
  - Generates LilyPond code
  - Compiles to PDF via LilyPond CLI
  
- **Frontend**: Single-page application (`ide.html`)
  - Monaco Editor for code editing
  - Real-time status and error display
  - PDF viewer with embed
  - File I/O operations

## File Structure

```
python/
├── ide_server.py          # Flask backend server
├── ide.html               # IDE web interface
├── run_ide.sh             # Startup script
├── requirements.txt       # Python dependencies
├── lilychant/
│   ├── parser.py          # LilyChant parser
│   ├── generator.py       # LilyPond code generator
│   ├── validator.py       # Validation logic
│   ├── model.py           # Data model (AST)
│   └── main.py            # CLI entry point
├── test_example.py        # Example tests
└── example.lyc            # Example LilyChant file
```

## Development

To modify the IDE:

1. **Backend changes**: Edit `ide_server.py` and restart the server
2. **Frontend changes**: Edit `ide.html` and refresh the browser
3. **Parser/Generator**: Edit files in `lilychant/` directory

Changes to the parser and generator are reflected immediately upon recompilation.

## License

Same as LilyChant project.
