# LilyChant Python Port

This is a Python port of the LilyChant parser and code generator, originally built with Eclipse Xtext.

## Installation

```bash
cd python
pip install -r requirements.txt
```

Or install as a package:

```bash
cd python
pip install -e .
```

## Usage

### Command Line

```bash
python -m lilychant.main input.lyc -o output.ly
```

Options:
- `-o, --output`: Specify output file (default: input filename with .ly extension)
- `--validate`: Validate input before generating
- `--no-generate`: Only parse and validate, do not generate output

### As a Module

```python
from lilychant.parser import parse_file
from lilychant.generator import generate
from lilychant.validator import validate

# Parse
script = parse_file("input.lyc")

# Validate
errors = validate(script)
if errors:
    for error in errors:
        print(f"Error: {error.message}")

# Generate
output = generate(script)
with open("output.ly", "w") as f:
    f.write(output)
```

## Testing

Run the example test:

```bash
python test_example.py
```

## Structure

- `lilychant/model.py` - Data model (AST classes using dataclasses)
- `lilychant/parser.py` - Parser implementation using Lark with indentation support
- `lilychant/generator.py` - Code generator for LilyPond output
- `lilychant/validator.py` - Validation logic
- `lilychant/main.py` - CLI entry point

## Differences from Original

This Python port maintains the same functionality as the original Xtext/Xtend implementation:

1. **Parser**: Uses Lark instead of ANTLR/Xtext, with custom indentation preprocessing
2. **Metamodel**: Uses Python dataclasses instead of EMF
3. **Generator**: Direct port of the Xtend logic to Python
4. **Validation**: Ported validation rules from Xtend

The grammar and generation logic are functionally equivalent to the original.

## Notes

- The parser handles indentation-aware syntax (BEGIN/END blocks) by preprocessing the input
- Cross-references (e.g., `[Tone]`) are resolved after parsing
- The generator produces the same LilyPond output format as the original
