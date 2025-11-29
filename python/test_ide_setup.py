#!/usr/bin/env python
"""
Test script for LilyChant IDE
Verifies that all components are working correctly
"""
import sys
import os

# Add the python directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test that all required modules can be imported"""
    print("Testing imports...")
    try:
        from lilychant.parser import parse
        from lilychant.generator import generate
        from lilychant.validator import validate
        print("✓ LilyChant modules imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import LilyChant modules: {e}")
        return False
    
    try:
        import flask
        print("✓ Flask imported successfully")
    except ImportError:
        print("✗ Flask not installed. Run: pip install Flask Flask-CORS")
        return False
    
    return True


def test_parsing():
    """Test parsing example.lyc"""
    print("\nTesting parser...")
    try:
        from lilychant.parser import parse_file
        script = parse_file('example.lyc')
        print(f"✓ Parsed example.lyc successfully")
        print(f"  - Tones: {len(script.tones)}")
        print(f"  - Chants: {len(script.chants)}")
        return True
    except Exception as e:
        print(f"✗ Failed to parse example.lyc: {e}")
        return False


def test_generation():
    """Test code generation"""
    print("\nTesting generator...")
    try:
        from lilychant.parser import parse_file
        from lilychant.generator import generate
        script = parse_file('example.lyc')
        output = generate(script)
        print(f"✓ Generated LilyPond code successfully")
        print(f"  - Output length: {len(output)} chars")
        return True
    except Exception as e:
        print(f"✗ Failed to generate code: {e}")
        return False


def test_lilypond():
    """Test LilyPond installation"""
    print("\nTesting LilyPond...")
    import subprocess
    try:
        result = subprocess.run(['lilypond', '--version'], capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            version_line = result.stdout.split('\n')[0]
            print(f"✓ LilyPond is installed: {version_line}")
            return True
        else:
            print("✗ LilyPond command failed")
            return False
    except FileNotFoundError:
        print("✗ LilyPond not found. Install with:")
        print("  Ubuntu/Debian: sudo apt-get install lilypond")
        print("  macOS: brew install lilypond")
        return False
    except Exception as e:
        print(f"✗ Error testing LilyPond: {e}")
        return False


def main():
    print("=" * 50)
    print("LilyChant IDE - Dependency Check")
    print("=" * 50)
    
    results = []
    results.append(("Imports", test_imports()))
    results.append(("Parser", test_parsing()))
    results.append(("Generator", test_generation()))
    results.append(("LilyPond", test_lilypond()))
    
    print("\n" + "=" * 50)
    print("Summary:")
    print("=" * 50)
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n✓ All checks passed! Run 'python ide_server.py' to start the IDE.")
        print("  Open http://localhost:5000 in your browser.")
        return 0
    else:
        print("\n✗ Some checks failed. Please install missing dependencies.")
        return 1


if __name__ == '__main__':
    sys.exit(main())
