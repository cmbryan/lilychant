"""
Parser for LilyChant language.
Uses Lark parser generator with indentation support.
"""
from lark import Lark, Transformer
from typing import Optional, OrderedDict
from .model import (
    ExplicitPhrase, PhraseWords, Script, Tone, Phrase, VoicePhrase, Note,
    Chant, LyricPhrase, Notes, Format,
    Barline, Voice, Word, WordGroup
)

# Lark grammar for LilyChant
GRAMMAR = r"""
start: script

script: tone* chant* format?

tone: "Tone" ID "Voices" voice+ phrase+
voice: ID clef
clef: "Treble" -> treble
    | "Bass" -> bass
phrase: "Phrase" ID voice_phrase+
voice_phrase: "Voice" ID notes
notes: PITCH DURATION (PITCH DURATION?)*

chant: "Chant" STRING "Tone" ID lyric_phrase+
lyric_phrase: ("(" explicit_phrase ")")? phrase_words barline
explicit_phrase: ID
barline: SINGLE_BAR | DOUBLE_BAR
phrase_words: (word_group | word)+
word_group: "<" word+ ">"
word: HYPHEN_RULE | EXTENDER_RULE | SKIP_RULE | ID | "," | "."
format: "Format" ragged_settings*
ragged_settings: "ragged-bottom" -> ragged_bottom
               | "ragged-last-bottom" -> ragged_last_bottom

HYPHEN_RULE: "--"
EXTENDER_RULE: "__"
SKIP_RULE: "_"
PITCH: /[a-g]/ ("is" | "es")? ("'" | ",")*
ID: ("A".."Z" |"a".."z" | "_" | "-" | PITCH)+
DURATION: /[1248]|16/
SINGLE_BAR: "|"
DOUBLE_BAR: "||"
STRING: /"[^"]*"/

COMMENT: "//" /[^\n]*/ /\n/
ML_COMMENT: "/*" /[.]*/ "*/"

%import common.WS
%ignore WS
%ignore COMMENT
%ignore ML_COMMENT
"""


class LilyChantTransformer(Transformer):
    """Transforms Lark parse tree into AST."""

    def __init__(self):
        super().__init__()
        self.tones_by_name = {}  # For cross-references
        self.phrase_by_name = OrderedDict()  # For cross-references
        
    def start(self, args):
        return args[0]
    
    def script(self, args):
        tones = []
        chants = []
        format = None
        
        for arg in args:
            if isinstance(arg, Tone):
                tones.append(arg)
            elif isinstance(arg, Chant):
                chants.append(arg)
            elif isinstance(arg, Format):
                format = arg
            else:
                assert False
                
        return Script(tones=tones, chants=chants, format=format)
    
    def tone(self, args):
        tone_name = str(args[0])
        voices = []
        phrases = []
        for arg in args[1:]:
            if isinstance(arg, Voice):
                voices.append(arg)
            elif isinstance(arg, Phrase):
                phrases.append(arg)
            else:
                assert False

        tone = Tone(name=tone_name, voices=voices, phrases=phrases)

        # Store tone by name for cross-references
        self.tones_by_name[tone_name] = tone
        # Store phrases by name for cross-references
        for phrase in phrases:
            self.phrase_by_name[phrase.name] = phrase

        return tone

    def voice(self, args):
        return Voice(name=str(args[0]), clef=args[1].data)
    
    def phrase(self, args):
        return Phrase(name=str(args[0]), voice_phrases=args[1:])
    
    def voice_phrase(self, args):
        return VoicePhrase(name=str(args[0]), notes=args[1])
    
    def notes(self, args):
        notes = []
        for arg in args:
            if arg.type == "PITCH":
                notes.append(Note(str(arg)))
            elif arg.type == "DURATION":
                notes[-1].duration = str(arg)
            else:
                assert False
        return Notes(notes = notes)
    
    def chant(self, args):
        name = args[0][1:-1]
        tone_ref = str(args[1])
        lyric_phrases = args[2:]
            
        # Resolve tone reference
        tone = self.tones_by_name.get(tone_ref)
        
        return Chant(name=name, tone=tone, phrases=lyric_phrases)

    def lyric_phrase(self, args):
        explicit_phrase = None
        phrase_words = []
        barline = None
        for arg in args:
            if isinstance(arg, ExplicitPhrase):
                explicit_phrase = arg
            elif isinstance(arg, PhraseWords):
                phrase_words = arg
            elif isinstance(arg, Barline):
                barline = arg
            else:
                assert False

        return LyricPhrase(
            explicit_phrase=explicit_phrase,
            phrase_words=phrase_words,
            barline=barline
        )

    def explicit_phrase(self, args):
        """An explicit reference to a musical phrase"""
        return ExplicitPhrase(phrase=self.phrase_by_name.get(str(args[0])))

    def phrase_words(self, args):
        words = []
        for arg in args:
            if isinstance(arg, WordGroup) or isinstance(arg, Word):
                words.append(arg)
            else:
                assert False

        return PhraseWords(words=words)

    def word_group(self, args):
        words = []
        for arg in args:
            if isinstance(arg, Word):
                words.append(arg)
            else:
                assert False
        return WordGroup(words=words)

    def word(self, args):
        token = args[0]
        if token.type == "HYPHEN_RULE":
            return Word(type="hyphen", literal="--")
        elif token.type == "EXTENDER_RULE":
            return Word(type="extender", literal="__")
        elif token.type == "SKIP_RULE":
            return Word(type="skip", literal="_")
        else:
            return Word(type="text", literal=str(token))

    def barline(self, args):
        return Barline(str(args[0]))
    
    def format(self, args):
        kwargs = {arg.data: True for arg in args}
        return Format(**kwargs)


def parse(text: str) -> Script:
    """Parse LilyChant text into AST."""
    # Create parser
    parser = Lark(GRAMMAR, start='start', parser='lalr', transformer=LilyChantTransformer())
    
    # Parse
    tree = parser.parse(text)
    return tree


def parse_file(filename: str) -> Script:
    """Parse a LilyChant file into AST."""
    with open(filename, 'r', encoding='utf-8') as f:
        return parse(f.read())
