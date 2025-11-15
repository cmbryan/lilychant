"""
Data model for LilyChant AST.
Ports the EMF metamodel to Python dataclasses.
"""
from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional


class Barline(Enum):
    """Barline type."""
    SINGLE = "|"
    DOUBLE = "||"


@dataclass
class VoiceName:
    """Voice name definition."""
    name: str


@dataclass
class Note:
    """Musical note."""
    pitch: str
    duration: Optional[str] = None
    
    def to_ly_string(self) -> str:
        """Convert to LilyPond string."""
        if self.duration:
            return f"{self.pitch}{self.duration}"
        return self.pitch


@dataclass
class VoicePhrase:
    """Voice phrase with notes."""
    name: VoiceName
    notes: List[Note] = field(default_factory=list)


@dataclass
class TonePhrase:
    """Tone phrase definition."""
    name: str
    voices: List[VoicePhrase] = field(default_factory=list)


@dataclass
class Tone:
    """Tone definition."""
    name: str
    voice_names: List[VoiceName] = field(default_factory=list)
    phrases: List[TonePhrase] = field(default_factory=list)


@dataclass
class Syllable:
    """Base class for syllables."""
    literal: str
    emphasis: bool = False


@dataclass
class IdRule(Syllable):
    """ID rule syllable."""
    pass


@dataclass
class HyphenRule(Syllable):
    """Hyphen rule syllable."""
    pass


@dataclass
class ExtenderRule(Syllable):
    """Extender rule syllable."""
    pass


@dataclass
class SkipRule(Syllable):
    """Skip rule syllable."""
    pass


@dataclass
class NoteGroup:
    """Note group with syllables."""
    syllables: List[Syllable] = field(default_factory=list)
    noemphasis: bool = False


@dataclass
class LyricPhrase:
    """Lyric phrase."""
    explicit_phrase: Optional[TonePhrase] = None
    note_groups: List[NoteGroup] = field(default_factory=list)
    bar: Barline = Barline.SINGLE


@dataclass
class Chant:
    """Chant definition."""
    name: Optional[str] = None
    tone: Optional[Tone] = None
    phrases: List[LyricPhrase] = field(default_factory=list)


@dataclass
class Format:
    """Format options."""
    raggedbottom: bool = False
    raggedlastbottom: bool = False


@dataclass
class Script:
    """Root script node."""
    tones: List[Tone] = field(default_factory=list)
    chants: List[Chant] = field(default_factory=list)
    format: Optional[Format] = None
