#!/bin/bash

# LilyChant IDE Startup Script

# Check if lilypond is installed
if ! command -v lilypond &> /dev/null; then
    echo "Error: lilypond is not installed. Please install it first:"
    echo "  Ubuntu/Debian: sudo apt-get install lilypond"
    echo "  macOS: brew install lilypond"
    echo "  Windows: Download from https://lilypond.org/download.html"
    exit 1
fi

# Install Python dependencies
echo "Installing Python dependencies..."
pip install -r requirements.txt

# Run the Flask server
echo "Starting LilyChant IDE server..."
echo "Open your browser to http://localhost:5000"
python ide_server.py
