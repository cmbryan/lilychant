"""
Code generator for LilyChant.
Ports the Xtend generator to Python.
"""
from typing import DefaultDict, Dict, List, Tuple
from .model import Script, Chant, Note, Word, Voice, WordGroup


def generate_note_group(word_group: WordGroup, note: Note) -> List[str]:
    """Generate notes for a word group."""
    assert len(word_group.words) >= 3
    return [note.pitch + str(note.duration)] \
        + [note.pitch + r'\breve' for _ in range(len(word_group.words)-2)] \
        + [note.pitch + str(note.duration)]


def generate_voices(chant: Chant) -> Tuple[Dict[Voice,List[str]]]:
    """Generate pitches by mapping the words onto the notes of the tone.
    
    Returns a 2-element list for treble and bass staves, each containing a list of notes
    """
    lines = (DefaultDict(list), DefaultDict(list))
    for voice in chant.tone.voices:  # e.g. Soprano, Bass...
        phrase_idx = -1
        for ly_idx, lyric_phrase in enumerate(chant.phrases):
            if lyric_phrase.explicit_phrase:
                phrase_idx = chant.tone.phrases.index(lyric_phrase.explicit_phrase)
            else:
                # Choose the right phrase
                if ly_idx == len(chant.phrases) - 1:
                    # Special case for 'final' phrase
                    # TODO Document this feature
                    found_final = False
                    for p_idx, phrase in enumerate(chant.tone.phrases):
                        if phrase.name.lower().endswith("final"):
                            phrase_idx = p_idx
                            found_final = True
                            break

                if not found_final:
                    phrase_idx = (phrase_idx + 1) % len(chant.tone.phrases)

            # This is the phrase we're in
            note_phrase = chant.tone.phrases[phrase_idx]
            
            # And this is the voice within that phrase
            target_voice = None
            for phrase_voice in note_phrase.voice_phrases:
                if phrase_voice.name == voice.name:
                    target_voice = phrase_voice
                    break
            
            # Now, match the notes to the Words
            words = lyric_phrase.phrase_words.words
            note_index = 0
            in_slur = False
            line = []
            for word_idx, word_or_group in enumerate(words):
                # emphasis_added = False

                if isinstance(word_or_group, WordGroup):
                    line += list(generate_note_group(word_or_group, target_voice.notes.notes[note_index]))
                    note_index += 1
                elif isinstance(word_or_group, Word):
                    slur = ""
                    next_word_or_group = words[word_idx+1] if word_idx < len(words) - 1 else None
                    if next_word_or_group:
                        if in_slur:
                            if next_word_or_group and next_word_or_group.type not in ["skip", "extender"]:
                                slur = ")"
                                in_slur = False
                        else:
                            if next_word_or_group and next_word_or_group.type in ["skip", "extender"]:
                                slur = "("
                                in_slur = True

                    line.append(target_voice.notes.notes[note_index].to_ly_string() + slur)
                    if word_or_group.type in ["text", "skip"]:
                        note_index += 1
                else:
                    assert False

            # Add to the result
            result_idx = 0 if voice.clef == "treble" else 1
            lines[result_idx][voice].append(" ".join(line))
            
            # Add barline
            # TODO

    return lines


def generate_lyrics(chant: Chant) -> str:
    """Generate lyrics section."""
    lines = []
    for phrase in chant.phrases:
        line = []
        for word_or_group in phrase.phrase_words.words:
            if isinstance(word_or_group, WordGroup):
                words = word_or_group.words
                line.append(words[0].literal)
                line.append('"')
                line += [word.literal for word in word_or_group.words[1:-1]]
                line.append('"')
                line.append(words[-1].literal)
            elif isinstance(word_or_group, Word):
                if word_or_group.type != "skip":
                    line.append(word_or_group.literal)
            else:
                assert False
        lines.append(" ".join(line))
    
    return lines


def generate_chant(model: Script, chant: Chant) -> List[str]:
    lines = []
    if chant.name:
        lines.append("% =======================")
        lines.append(f"% {chant.name}")
        lines.append("% =======================")
    
    lines.append("% =======================")
    lines.append("% Notes")
    lines.append("% =======================")
    voices = generate_voices(chant)
    for stave in voices:
        for voice, notes in stave.items():
            lines.append(f"{voice.name} = {{")
            lines += notes
            lines.append("}")

    lines.append("% =======================")
    lines.append("% Lyrics")
    lines.append("% =======================")
    lines.append(r"words = \lyricmode {")
    lines += generate_lyrics(chant)
    lines.append(r"}")
    
    if len(model.chants) > 1:
        lines.append(f'\\markup {{ \\bold \\fontsize #6 \\pad-markup #3 "{chant.name}" }}')
    else:
        lines.append(f'\\header {{ title = "{chant.name}" }}')
    
    lines.append("")
    lines.append(r'\score {')
    lines.append(r'  \new ChoirStaff \with {')
    lines.append(r'    instrumentName = \markup \bold "Choir:"')
    lines.append(r'  }')
    lines.append(r'  <<')
    lines.append(r"    #(set-accidental-style 'neo-modern 'Score)")

    lines.append(r'    \new Staff {')
    lines.append(r'      % \key g \major')
    lines.append(r'      \cadenzaOn')
    lines.append(r'      <<{')
    for voice in chant.tone.voices:
        if voice.clef == "treble":
            lines.append(rf'        \new Voice = "{voice.name}" {{')
            lines.append( r'          %\voiceOne')
            lines.append(rf'          \{voice.name}')
            lines.append( r'        }')
    lines.append( r'      }>>')
    lines.append( r'      }')

    lines.append(rf'    \new Lyrics \lyricsto "{chant.tone.voices[0].name}" {{ \words }}')

    lines.append(r'    \new Staff {')
    lines.append(r'      \clef bass')
    lines.append(r'      % \key g \major')
    lines.append(r'      \cadenzaOn')
    lines.append(r'      <<{')
    for voice in chant.tone.voices:
        if voice.clef == "bass":
            lines.append(rf'        \new Voice = "{voice.name}" {{')
            lines.append( r'          %\voiceOne')
            lines.append(rf'          \{voice.name}')
            lines.append( r'        }')
    lines.append( r'      }>>')
    lines.append( r'      }')

    lines.append(r'>>')
    lines.append(r'}')
    lines.append("")

    return lines


def generate(model: Script) -> str:
    """
    Generate LilyPond output from a Script model.
    Ported from doGenerate in Xtend.
    """
    # Only generate if there are chants in the file
    if len(model.chants) == 0:
        return ""
    
    lines = []
    lines.append(r'\version "2.24.3"')
    lines.append(r"alignleft = \once \override LyricText.self-alignment-X = #-1")
    
    for chant in model.chants:
        lines += generate_chant(model, chant)
    
    lines.append(r'\paper {')
    if model.format and model.format.raggedbottom:
        lines.append('ragged-bottom = ##t')
    if model.format and model.format.raggedlastbottom:
        lines.append('ragged-last-bottom = ##t')
    lines.append(r'}')
    lines.append("")
    lines.append(r'\layout {')
    lines.append(r'  \context {')
    lines.append(r'    \Score')
    lines.append(r'    \remove "Bar_number_engraver"')
    lines.append(r'  }')
    lines.append(r'  \context {')
    lines.append(r'    \Staff')
    lines.append(r'    \remove "Time_signature_engraver"')
    lines.append(r'  }')
    lines.append(r'}')
    
    return '\n'.join(lines)
