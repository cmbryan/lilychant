"""
Parser for LilyChant language.
Uses Lark parser generator with indentation support.
"""
from lark import Lark, Transformer, Token
from typing import List, Optional
import re
from .model import (
    Script, Tone, TonePhrase, VoicePhrase, VoiceName, Note,
    Chant, LyricPhrase, NoteGroup, Format,
    Syllable, IdRule, HyphenRule, ExtenderRule, SkipRule,
    Barline
)

# Lark grammar for LilyChant
GRAMMAR = r"""
start: script

script: tone* chant* format?

tone: "Tone" ID "Voices" voice_name+ phrase+
voice_name: ID
phrase: "Phrase" ID voice_phrase+
voice_phrase: "Voice" ID note+
note: ID DURATION?

chant: "Chant" name? "Tone" tone_ref lyric_phrase+
name: string?
tone_ref: ID
lyric_phrase: ("(" ID ")")? note_group+ barline
barline: "|" | "||"
note_group: (id_rule hyphen_rule? extender_rule* | hyphen_rule id_rule extender_rule* | skip_rule) | start_note_group "/"? (id_rule|hyphen_rule|extender_rule)+ end_note_group
id_rule: "*"? ID
hyphen_rule: "--"
extender_rule: "__"
skip_rule: "_"
start_note_group: "<"
end_note_group: ">"

format: "Format" ("ragged-bottom"? "ragged-last-bottom"?)?

# ID: /(\^)?([a-zA-Z\u0400-\u04ff,':;.])+/
ID: /(\^)?([a-zA-Z,':;.])+/
DURATION: /[1248]|16/
string: STRING_DOUBLE | STRING_SINGLE
STRING_DOUBLE: "\"" /(\\\\.|[^\\"])*/ "\""
STRING_SINGLE: "'" /(\\\\.|[^\\'])*/ "'"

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
        self.phrase_by_name = {}  # For cross-references
        
    def start(self, args):
        return args[0]
    
    def script(self, args):
        tones = []
        chants = []
        format_obj = None
        
        for arg in args:
            if isinstance(arg, Tone):
                tones.append(arg)
                self.tones_by_name[arg.name] = arg
            elif isinstance(arg, Chant):
                chants.append(arg)
            elif isinstance(arg, Format):
                format_obj = arg
                
        return Script(tones=tones, chants=chants, format=format_obj)
    
    def tone(self, args):
        name = str(args[0])
        voice_names = []
        phrases = []
        
        i = 1
        # # Skip BEGIN
        # if i < len(args) and str(args[i]) == "<BEGIN>":
        #     i += 1
        # Skip "Voices"
        if i < len(args) and str(args[i]) == "Voices":
            i += 1
        # # Skip BEGIN
        # if i < len(args) and str(args[i]) == "<BEGIN>":
        #     i += 1
        # Collect voice names
        while i < len(args) and isinstance(args[i], VoiceName):
            voice_names.append(args[i])
            i += 1
        # # Skip END
        # if i < len(args) and str(args[i]) == "<END>":
        #     i += 1
        # Collect phrases
        while i < len(args) and isinstance(args[i], TonePhrase):
            phrases.append(args[i])
            i += 1
            
        tone = Tone(name=name, voice_names=voice_names, phrases=phrases)
        # Store tone by name for cross-references (needed before script() is called)
        self.tones_by_name[name] = tone
        # Store phrases by name for cross-references
        for phrase in phrases:
            self.phrase_by_name[phrase.name] = phrase
        return tone
    
    def voice_name(self, args):
        return VoiceName(name=str(args[0]))
    
    def phrase(self, args):
        name = str(args[0])
        voices = []
        # i = 2  # Skip name and BEGIN
        i = 1
        while i < len(args) and isinstance(args[i], VoicePhrase):
            voices.append(args[i])
            i += 1
        phrase = TonePhrase(name=name, voices=voices)
        return phrase
    
    def voice_phrase(self, args):
        voice_name_str = str(args[0])
        notes = []
        # i = 2  # Skip name and BEGIN
        i = 1
        while i < len(args) and isinstance(args[i], Note):
            notes.append(args[i])
            i += 1
        voice_name = VoiceName(name=voice_name_str)
        return VoicePhrase(name=voice_name, notes=notes)
    
    def note(self, args):
        pitch = str(args[0])
        duration = str(args[1]) if len(args) > 1 else None
        return Note(pitch=pitch, duration=duration)
    
    def tone_ref(self, args):
        """Extract tone reference ID."""
        if args:
            return str(args[0])
        return None
    
    def chant(self, args):
        name = None
        tone_name = None
        phrases = []
        
        i = 0
        # Check for optional name (string)
        if i < len(args) and isinstance(args[i], str) and (args[i].startswith('"') or args[i].startswith("'")):
            name = str(args[i]).strip('"\'')
            i += 1
        # Next should be tone_ref (transformed to string)
        if i < len(args):
            tone_name = str(args[i])
            i += 1
        # Collect phrases
        while i < len(args) and isinstance(args[i], LyricPhrase):
            phrases.append(args[i])
            i += 1
            
        # Resolve tone reference
        tone = self.tones_by_name.get(tone_name) if tone_name else None
        
        return Chant(name=name, tone=tone, phrases=phrases)
    
    def lyric_phrase(self, args):
        explicit_phrase_name = None
        note_groups = []
        bar = Barline.SINGLE
        
        i = 0
        # Check for explicit phrase - grammar rule is ("(" ID ")")? so first arg
        # will be an ID Token if explicit phrase is present, otherwise it's a NoteGroup
        if i < len(args) and isinstance(args[i], Token) and args[i].type == 'ID':
            # This is the explicit phrase name (parentheses are consumed by grammar)
            explicit_phrase_name = str(args[i])
            i += 1
        # Collect note groups
        while i < len(args) and isinstance(args[i], NoteGroup):
            note_groups.append(args[i])
            i += 1
        # Get barline
        if i < len(args):
            bar = args[i]
            
        explicit_phrase = None
        if explicit_phrase_name:
            explicit_phrase = self.phrase_by_name.get(explicit_phrase_name)
            
        return LyricPhrase(
            explicit_phrase=explicit_phrase,
            note_groups=note_groups,
            bar=bar
        )
    
    def barline(self, args):
        if args:
            bar_str = str(args[0])
            if bar_str == "||":
                return Barline.DOUBLE
        return Barline.SINGLE
    
    def note_group(self, args):
        syllables = []
        noemphasis = False
        
        if len(args) > 0 and str(args[0]) == "<":
            # Grouped note group
            i = 1
            if i < len(args) and str(args[i]) == "/":
                noemphasis = True
                i += 1
            while i < len(args) and str(args[i]) != ">":
                if isinstance(args[i], Syllable):
                    syllables.append(args[i])
                i += 1
        else:
            # Regular note group
            for arg in args:
                if isinstance(arg, Syllable):
                    syllables.append(arg)
                    
        return NoteGroup(syllables=syllables, noemphasis=noemphasis)
    
    def id_rule(self, args):
        emphasis = False
        literal = None
        
        for arg in args:
            if str(arg) == "*":
                emphasis = True
            else:
                literal = str(arg)
                
        return IdRule(literal=literal or "", emphasis=emphasis)
    
    def hyphen_rule(self, args):
        return HyphenRule(literal="--")
    
    def extender_rule(self, args):
        return ExtenderRule(literal="__")
    
    def skip_rule(self, args):
        return SkipRule(literal="_")
    
    def format(self, args):
        raggedbottom = False
        raggedlastbottom = False
        
        for arg in args:
            if str(arg) == "ragged-bottom":
                raggedbottom = True
            elif str(arg) == "ragged-last-bottom":
                raggedlastbottom = True
                
        return Format(raggedbottom=raggedbottom, raggedlastbottom=raggedlastbottom)
    
    def string(self, args):
        s = str(args[0])
        return s.strip('"\'')


# def preprocess_indentation(text: str) -> str:
#     """
#     Preprocess text to add explicit BEGIN/END tokens based on indentation.
#     This mimics the Xtext indentation-aware token source.
#     BEGIN is inserted after a line that has indented content following it.
#     END is inserted before a line that dedents.
#     """
#     lines = text.split('\n')
#     result = []
#     indent_stack = [0]
    
#     i = 0
#     while i < len(lines):
#         line = lines[i]
#         stripped = line.lstrip()
        
#         # Skip empty lines and comments
#         if not stripped or stripped.startswith('//') or stripped.startswith('/*'):
#             result.append(line)
#             i += 1
#             continue
        
#         # Calculate indentation (spaces or tabs)
#         indent = len(line) - len(stripped)
#         current_indent = indent_stack[-1]
        
#         if indent < current_indent:
#             # Dedent - insert END tokens before this line
#             while len(indent_stack) > 1 and indent_stack[-1] > indent:
#                 indent_stack.pop()
#                 result.append("<END>")
#             result.append(line)
#         elif indent > current_indent:
#             # Indent - check if next non-empty line is also indented
#             # If so, insert BEGIN after current line
#             indent_stack.append(indent)
#             result.append(line)
#             # Check if next line continues the indent
#             j = i + 1
#             while j < len(lines):
#                 next_stripped = lines[j].lstrip()
#                 if not next_stripped or next_stripped.startswith('//') or next_stripped.startswith('/*'):
#                     j += 1
#                     continue
#                 next_indent = len(lines[j]) - len(next_stripped)
#                 if next_indent > indent:
#                     # Next line is more indented, insert BEGIN
#                     result.append("<BEGIN>")
#                 elif next_indent < indent:
#                     # Next line dedents, we'll handle END when we get there
#                     pass
#                 break
#         else:
#             # Same indent
#             result.append(line)
        
#         i += 1
    
#     # Close all remaining indents
#     while len(indent_stack) > 1:
#         indent_stack.pop()
#         result.append("<END>")
    
#     return '\n'.join(result)


def parse(text: str) -> Script:
    """Parse LilyChant text into AST."""
    # # Preprocess indentation
    # processed = preprocess_indentation(text)
    
    # Create parser
    parser = Lark(GRAMMAR, start='start', parser='lalr', transformer=LilyChantTransformer())
    
    # Parse
    # tree = parser.parse(processed)
    tree = parser.parse(text)
    return tree


def parse_file(filename: str) -> Script:
    """Parse a LilyChant file into AST."""
    with open(filename, 'r', encoding='utf-8') as f:
        return parse(f.read())
