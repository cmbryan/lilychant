"""
Main entry point for LilyChant Python port.
"""
import argparse
import sys
from pathlib import Path
from .parser import parse_file
from .generator import generate
from .validator import validate, ValidationError


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description='LilyChant parser and code generator'
    )
    parser.add_argument(
        'input',
        type=str,
        help='Input .lyc file'
    )
    parser.add_argument(
        '-o', '--output',
        type=str,
        help='Output .ly file (default: input filename with .ly extension)'
    )
    parser.add_argument(
        '--validate',
        action='store_true',
        help='Validate input before generating'
    )
    parser.add_argument(
        '--no-generate',
        action='store_true',
        help='Only parse and validate, do not generate output'
    )
    
    args = parser.parse_args()
    
    # Parse input file
    try:
        script = parse_file(args.input)
    except Exception as e:
        print(f"Error parsing {args.input}: {e}", file=sys.stderr)
        raise e
        # sys.exit(1)
    
    # Validate if requested
    if args.validate or args.no_generate:
        errors = validate(script)
        if errors:
            print(f"Validation errors found:", file=sys.stderr)
            for error in errors:
                if error.line:
                    print(f"  Line {error.line}: {error.message}", file=sys.stderr)
                else:
                    print(f"  {error.message}", file=sys.stderr)
            sys.exit(1)
        else:
            print("Validation passed", file=sys.stderr)
    
    if args.no_generate:
        return
    
    # Generate output
    try:
        output = generate(script)
    except Exception as e:
        print(f"Error generating output: {e}", file=sys.stderr)
        raise e
        # sys.exit(1)
    
    # Write output
    if args.output:
        output_path = args.output
    else:
        input_path = Path(args.input)
        output_path = input_path.with_suffix('.ly')
    
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(output)
        print(f"Generated {output_path}", file=sys.stderr)
    except Exception as e:
        print(f"Error writing output: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
