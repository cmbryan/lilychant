"""
Simple test script for the LilyChant Python port.
"""
import sys
from pathlib import Path

# Add the python directory to the path
sys.path.insert(0, str(Path(__file__).parent))

from lilychant.parser import parse_file
from lilychant.generator import generate
from lilychant.validator import validate

def test_example():
    """Test parsing and generating the example file."""
    example_file = Path(__file__).parent / "example.lyc"
    
    print(f"Parsing {example_file}...")
    try:
        script = parse_file(str(example_file))
        print("✓ Parsing successful")
    except Exception as e:
        print(f"✗ Parsing failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    print("Validating...")
    errors = validate(script)
    if errors:
        print(f"✗ Validation failed with {len(errors)} errors:")
        for error in errors:
            print(f"  - {error.message}")
        return False
    else:
        print("✓ Validation passed")
    
    print("Generating output...")
    try:
        output = generate(script)
        print("✓ Generation successful")
        print(f"\nGenerated {len(output)} characters of LilyPond code")
        print("\nFirst 500 characters:")
        print(output[:500])
        return True
    except Exception as e:
        print(f"✗ Generation failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = test_example()
    sys.exit(0 if success else 1)
