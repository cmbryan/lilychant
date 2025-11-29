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
    script = parse_file(str(example_file))
    
    # errors = validate(script)
    
    output = generate(script)
    with open("/tmp/out.ly", "w") as f:
      f.write(output)
    assert output == r"""\version "2.24.3"
alignleft = \once \override LyricText.self-alignment-X = #-1
% =======================
% MyChant
% =======================
% =======================
% Notes
% =======================
Sop = {
a'4 a'\breve a'4 b'4( a'4) g'4 a'2
}
Bass = {
d4 d\breve d4 g4( d4) e4 d2
}
% =======================
% Lyrics
% =======================
words = \lyricmode {
When " Israel " of old had passed
}
\header { title = "MyChant" }

\score {
  \new ChoirStaff \with {
    instrumentName = \markup \bold "Choir:"
  }
  <<
    #(set-accidental-style 'neo-modern 'Score)
    \new Staff {
      % \key g \major
      \cadenzaOn
      <<{
        \new Voice = "Sop" {
          %\voiceOne
          \Sop
        }
      }>>
      }
    \new Lyrics \lyricsto "Sop" { \words }
    \new Staff {
      \clef bass
      % \key g \major
      \cadenzaOn
      <<{
        \new Voice = "Bass" {
          %\voiceOne
          \Bass
        }
      }>>
      }
>>
}

\paper {
}

\layout {
  \context {
    \Score
    \remove "Bar_number_engraver"
  }
  \context {
    \Staff
    \remove "Time_signature_engraver"
  }
}"""
