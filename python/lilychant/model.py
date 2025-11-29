"""
Data model for LilyChant AST.
Ports the EMF metamodel to Python dataclasses.
"""
from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class Note:
    """Musical note."""
    pitch: str
    duration: str = None
    
    def to_ly_string(self) -> str:
        """Convert to LilyPond string."""
        return f"{self.pitch}{self.duration}"


@dataclass
class Notes:
    """List of notes."""
    notes: List[Note] = field(default_factory=list)


@dataclass
class VoicePhrase:
    """Voice phrase with notes."""
    name: str
    notes: Notes


@dataclass
class Phrase:
    """Phrase definition."""
    name: str
    voice_phrases: List[VoicePhrase] = field(default_factory=list)


@dataclass
class Voice:
    """Voice definition."""
    name: str
    clef: str

    def __hash__(self) -> int:
        return hash((self.name, self.clef))


@dataclass
class Tone:
    """Tone definition."""
    name: str
    voices: List[Voice] = field(default_factory=list)
    phrases: List[Phrase] = field(default_factory=list)


@dataclass
class Word:
    """Base class for words (syllables)."""
    literal: str
    # emphasis: bool = False


@dataclass
class HyphenRule(Word):
    """Hyphen rule syllable."""
    pass


@dataclass
class ExtenderRule(Word):
    """Extender rule syllable."""
    pass


@dataclass
class SkipRule(Word):
    """Skip rule syllable."""
    pass


@dataclass
class WordGroup:
    """Group of words enclosed in angle brackets."""
    words: str


@dataclass
class Word:
    """Single word or syllable."""
    type: str  # TODO: Enum
    literal: str = "text"


@dataclass
class PhraseWords:
    """Collection of words/syllables in a phrase."""
    words: List[WordGroup|Word]


@dataclass
class Barline:
    """Barline"""
    barline: str = "|"
    
    def __str__(self):
        return self.barline


@dataclass
class LyricPhrase:
    """Lyric phrase."""
    explicit_phrase: Optional[Phrase] = None
    phrase_words: PhraseWords = None
    barline: Barline = Barline()


@dataclass
class ExplicitPhrase:
    """An explicit reference to a musical phrase."""
    phrase: Phrase


@dataclass
class Chant:
    """Chant definition."""
    name: Optional[str] = None
    tone: Optional[Tone] = None
    phrases: List[LyricPhrase] = field(default_factory=list)


@dataclass
class Format:
    """Format options."""
    ragged_bottom: bool = False
    ragged_last_bottom: bool = False


@dataclass
class Script:
    """Root script node."""
    tones: List[Tone] = field(default_factory=list)
    chants: List[Chant] = field(default_factory=list)
    format: Optional[Format] = None
