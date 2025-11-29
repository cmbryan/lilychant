# LilyChant IDE - Quick Start Guide

Get up and running with the LilyChant IDE in minutes!

## Prerequisites

- Python 3.7 or higher
- LilyPond (for PDF generation)

## Installation & Setup

### Step 1: Install System Dependencies

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install lilypond python3-pip
```

**macOS (with Homebrew):**
```bash
brew install lilypond python@3.11
```

**Windows:**
1. Download and install Python from https://www.python.org/downloads/
2. Download and install LilyPond from https://lilypond.org/download.html

### Step 2: Install Python Dependencies

```bash
cd /path/to/lilychant/python
pip install -r requirements.txt
```

### Step 3: Verify Setup

```bash
python test_ide_setup.py
```

You should see all tests pass with ✓ marks.

## Running the IDE

### Method 1: Using the Shell Script (Unix/Linux/macOS)

```bash
chmod +x run_ide.sh
./run_ide.sh
```

### Method 2: Direct Python

```bash
python ide_server.py
```

### Method 3: Docker (if Docker is installed)

```bash
docker-compose up
```

## Accessing the IDE

Once the server is running, open your browser to:

```
http://localhost:5000
```

You should see the LilyChant IDE with:
- **Left pane**: Code editor (Monaco editor)
- **Top right**: Console for errors and messages
- **Bottom right**: PDF preview pane

## Creating Your First Score

1. **Start with a template** by clicking the "New" button
2. **Write LilyChant code** in the editor:
   ```
   Tone myTone
       Voices
           Soprano Treble
           Bass Bass
       Phrase hymn
           Voice Soprano
               g'4 a'4 b'4 c''4 b'2
           Voice Bass
               g4 a4 b4 c4 b2

   Chant "My Hymn" Tone myTone
       <Al--le> <lu>--ia al--le--lu--ia |
   ```
3. **Click "Compile"** to generate the PDF
4. **View the score** in the PDF preview pane
5. **Save your work** using the "Save" button

## LilyChant Syntax Basics

### Tone (Voice Setup)
```
Tone toneName
    Voices
        VoiceName1 Clef1    // Clef: Treble, Bass, Alto, etc.
        VoiceName2 Clef2
    Phrase phraseName
        Voice VoiceName1
            pitch1 duration1 pitch2 duration2 ...
        Voice VoiceName2
            pitch1 duration1 pitch2 duration2 ...
```

### Notes
- **Pitch**: `c`, `d`, `e`, `f`, `g`, `a`, `b` (with modifiers: `is` for sharp, `es` for flat)
- **Octave**: `'` (up one octave), `,` (down one octave)
- **Duration**: `1` (whole), `2` (half), `4` (quarter), `8` (eighth), `16` (sixteenth)

Example: `c'4` = C in octave 1, quarter note

### Chant (Lyrics)
```
Chant "Title" Tone toneName
    <syllable group> word -- separator |
    <more> text here ||
```

### Special Symbols
- `<word>`: Syllables sung together on one note
- `--`: Syllable hyphen (connects syllables)
- `__`: Extender (note extends across multiple syllables)
- `_`: Skip (rest, no lyric)
- `|`: Barline
- `||`: Double barline (end of section)

## Troubleshooting

### "lilypond: command not found"
LilyPond is not installed or not in your PATH.
- Ubuntu: `sudo apt-get install lilypond`
- macOS: `brew install lilypond`
- Windows: Download from https://lilypond.org/download.html

### Module import errors
Reinstall dependencies:
```bash
pip install --upgrade -r requirements.txt
```

### Port 5000 already in use
Edit `ide_server.py` and change the port number in the last line:
```python
app.run(debug=True, port=5001)  # Change 5000 to 5001
```

### Compilation fails silently
Check the console pane for error messages. Common issues:
- Syntax errors in the `.lyc` file
- References to undefined tones or phrases
- Invalid note names

## File Operations

- **New**: Create a blank template file
- **Open**: Load a `.lyc` file from your computer
- **Save**: Download the current file
- **Compile**: Generate PDF (saves intermediate `.ly` file)

## Editing Tips

- **Tab completion**: Not yet available (planned feature)
- **Line numbers**: Visible in the editor
- **Syntax highlighting**: Plain text (enhanced version coming)
- **Auto-format**: Use external LilyPond formatter

## Example Files

The project includes example files:
- `example.lyc` - Sample LilyChant file
- `test.ly` - Generated LilyPond output

Open `example.lyc` using the "Open" button to see a working example.

## API Reference

If you want to use the IDE programmatically:

### Compile
```bash
curl -X POST http://localhost:5000/api/compile \
  -H "Content-Type: application/json" \
  -d '{"content": "Tone test\n    Voices\n        S Treble\n    Phrase p\n        Voice S\n            c4"}'
```

### Get PDF
```bash
curl http://localhost:5000/api/pdf -o my_score.pdf
```

## Next Steps

1. Read `IDE_README.md` for detailed documentation
2. Explore the `lilychant/` directory to understand the architecture
3. Check `parser.py` for the complete grammar specification
4. Review generated `.ly` files to understand LilyPond output

## Getting Help

- Check error messages in the console pane
- Review the example files
- See `IDE_README.md` for architecture details
- Check LilyPond documentation at https://lilypond.org

Happy composing! 🎵
