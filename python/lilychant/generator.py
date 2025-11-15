"""
Code generator for LilyChant.
Ports the Xtend generator to Python.
"""
from typing import List, Optional
from .model import (
    Script, Chant, LyricPhrase, NoteGroup, Note, VoiceName,
    TonePhrase, VoicePhrase, Syllable, Barline
)


def get_voice_notes(model: Script, chant: Chant, voice_name: VoiceName) -> List[str]:
    """
    Get the notes for a voice in a chant.
    Ported from getVoiceNotes in Xtend.
    """
    current_phrase_index = -1
    result = []
    
    for lyric_phrase in chant.phrases:
        if lyric_phrase.explicit_phrase is not None:
            current_phrase_index = chant.tone.phrases.index(lyric_phrase.explicit_phrase)
        else:
            current_phrase_index = (current_phrase_index + 1) % len(chant.tone.phrases)
            # Special case for 'final' phrase
            while (chant.tone.phrases[current_phrase_index].name.lower().endswith("final") 
                   and current_phrase_index != 0):
                current_phrase_index = (current_phrase_index + 1) % len(chant.tone.phrases)
        
        note_phrase = chant.tone.phrases[current_phrase_index]
        
        # Find target voice
        target_voice = None
        for voice in note_phrase.voices:
            if voice.name.name == voice_name.name:
                target_voice = voice
                break
        
        if target_voice is None:
            continue
        
        # Match the notes to the syllables
        note_index = 0
        for note_group in lyric_phrase.note_groups:
            syllables = [s for s in note_group.syllables 
                        if s.literal not in ['_', '__', '--']]
            inside_group = False
            
            # Print the notes
            syllable_index = 0
            in_slur = False
            emphasis_added = False
            
            while syllable_index < len(note_group.syllables):
                try:
                    if note_index >= len(target_voice.notes):
                        # Validator should have caught this!
                        # Can't fail at this stage, so use the last pitch
                        note = target_voice.notes[-1] if target_voice.notes else None
                    else:
                        note = target_voice.notes[note_index]
                    
                    if note is None:
                        break
                        
                    syllable = note_group.syllables[syllable_index]
                    
                    if syllable.literal == "--" or syllable.literal == "_":
                        # skip to the next syllable
                        pass
                    elif syllable.literal == "__":
                        if not do_group_syllables(len(syllables)):
                            if not in_slur:
                                # Remove any trailing bar tokens
                                while result and 'bar' in result[-1]:
                                    result.pop()
                                result.append("(")
                                in_slur = True
                            
                            # slurring implies advance to the next note,
                            # *unless* it's the first of a note-group, in which case
                            # the advance has already happened!
                            if syllable_index > 0:
                                note_index += 1
                            
                            # This adds the actual note:
                            if note_index < len(target_voice.notes):
                                next_note = target_voice.notes[note_index]
                                result.append(next_note.to_ly_string())
                            
                            if (syllable_index + 1 == len(note_group.syllables) or
                                note_group.syllables[syllable_index + 1].literal != "__"):
                                result.append(")")
                                in_slur = False
                    else:
                        if in_slur:
                            result.append(")")
                            in_slur = False
                        
                        if do_group_syllables(len(syllables)):
                            if syllable_index == 0:
                                # First and last of the group get their own notes
                                result.append(note.to_ly_string())
                            elif (syllable_index == 1 and 
                                  len(note_group.syllables) > 0 and
                                  note_group.syllables[0].literal == '--'):
                                # First and last of the group get their own notes
                                result.append(note.to_ly_string())
                            elif syllable_index == len(note_group.syllables) - 1:
                                # First and last of the group get their own notes
                                result.append(note.to_ly_string())
                                result.append(r'\bar ""')
                                inside_group = False
                            elif not inside_group:
                                # Print the group 'breve' note
                                result.append(note.pitch + r'\breve')
                                inside_group = True
                            # else: No new note: falls under the previous breve
                        else:
                            # This adds the actual note:
                            if note_group.noemphasis:
                                # enforce no emphasis in this group
                                # (even if the note in the tone specifies it!)
                                result.append(note.pitch + '4')
                            elif syllable.emphasis and not emphasis_added:
                                # emphasis on this syllable in the group ('*')
                                result.append(note.pitch + '2')
                                emphasis_added = True
                            elif emphasis_added:
                                if (syllable_index == len(note_group.syllables) - 1 and
                                    note_group == lyric_phrase.note_groups[-1]):
                                    # this is the last syllable in the phrase.
                                    # Even though emphasis has been added, this one needs to be long
                                    result.append(note.pitch + '2')
                                else:
                                    # emphasis is already added, so make this one short
                                    result.append(note.pitch + '4')
                            else:
                                # no emphasis requested, and none applied previously
                                result.append(note.to_ly_string())
                            result.append(r'\bar ""')
                            # For non-grouped syllables, advance note_index after each syllable
                            # (grouped syllables share notes, so we only advance at the end)
                            if not do_group_syllables(len(syllables)):
                                note_index += 1
                            
                except IndexError as e:
                    print(f"More syllables than notes! ({note_index} >= {len(target_voice.notes)})")
                    print(f"  Phrase: {note_phrase.name}")
                    raise e
                
                syllable_index += 1
            
            # Only advance note_index here if we're grouping syllables
            # (non-grouped syllables already advanced per syllable above)
            if do_group_syllables(len(syllables)):
                note_index += 1
        
        # Add barline
        if lyric_phrase.bar == Barline.SINGLE:
            result.append(r'\bar "|"')
            result.append('\n')
        elif lyric_phrase.bar == Barline.DOUBLE:
            result.append(r'\bar "||"')
            result.append('\n')
    
    result.append(r'\bar "|."')
    return result


def generate_voices(model: Script, chant: Chant) -> str:
    """Generate voice definitions."""
    lines = []
    for voice in chant.tone.voice_names:
        notes = get_voice_notes(model, chant, voice)
        notes_str = ' '.join(notes)
        lines.append(f"{voice.name} = {{")
        lines.append(f"\t{notes_str}")
        lines.append("}")
        lines.append("")
    return '\n'.join(lines)


def generate_lyrics(model: Script, chant: Chant) -> str:
    """Generate lyrics section."""
    result = ["\twords = \\lyricmode {"]
    
    for lyric_phrase in chant.phrases:
        for note_group in lyric_phrase.note_groups:
            print_syllables = [s for s in note_group.syllables 
                             if s.literal != '_']
            lyric_syllables = [s for s in note_group.syllables 
                             if s.literal not in ['_', '__', '--']]
            
            result.append('\t')
            
            if do_group_syllables(len(lyric_syllables)):
                # Group all but the first and last syllables into a single quoted string
                syl_idx = 0
                
                # First syllable
                while syl_idx < len(print_syllables) and print_syllables[syl_idx].literal == '--':
                    result.append(' ')
                    result.append(to_ly_string(print_syllables[syl_idx]))
                    syl_idx += 1
                
                if syl_idx < len(print_syllables):
                    result.append(' ')
                    result.append(to_ly_string(print_syllables[syl_idx]))
                    syl_idx += 1
                
                # Middle syllables
                result.append(' "')
                while syl_idx < len(print_syllables) - 1:
                    if print_syllables[syl_idx].literal != '--':
                        result.append(to_ly_string(print_syllables[syl_idx]))
                        if (syl_idx + 1 < len(print_syllables) and 
                            print_syllables[syl_idx + 1].literal != '--'):
                            # next is a new word
                            result.append(' ')
                    syl_idx += 1
                result.append('" ')
                
                # Last
                if syl_idx < len(print_syllables):
                    if print_syllables[syl_idx].literal == '--':
                        result.append(' --')
                    result.append(to_ly_string(print_syllables[syl_idx]))
            else:
                for syllable in print_syllables:
                    result.append(to_ly_string(syllable))
                    result.append(' ')
            
            result.append('\n')
    
    result.append("\t}")
    return ''.join(result)


def to_ly_string(syllable: Syllable) -> str:
    """Convert syllable to LilyPond string."""
    if syllable.literal == '__':
        # Don't print vocal extenders
        return ''
    return syllable.literal


def do_group_syllables(num_syllables: int) -> bool:
    """Check if syllables should be grouped."""
    return num_syllables >= 5


def generate(model: Script, filename: Optional[str] = None) -> str:
    """
    Generate LilyPond output from a Script model.
    Ported from doGenerate in Xtend.
    """
    # Only generate if there are chants in the file
    if len(model.chants) == 0:
        return ""
    
    lines = []
    lines.append(r'\version "2.16.2"')
    lines.append("")
    lines.append("% =======================")
    lines.append("% Global Variables")
    lines.append("% =======================")
    lines.append(r'alignleft = \once \override LyricText #\'self-alignment-X = #-1')
    lines.append("")
    
    for chant in model.chants:
        if chant.name is not None:
            lines.append("% =======================")
            lines.append(f"% Score for {chant.name}")
            lines.append("% =======================")
        
        lines.append("%")
        lines.append("% voices")
        lines.append("%")
        lines.append(generate_voices(model, chant))
        
        lines.append("% =======================")
        lines.append("% Lyrics")
        lines.append("% =======================")
        lines.append(generate_lyrics(model, chant))
        lines.append("")
        
        if chant.name is not None:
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
        lines.append(r'    #(set-accidental-style \'neo-modern \'Score)')
        lines.append(r'    \new Staff {')
        lines.append(r'      \key g \major')
        lines.append(r'      \cadenzaOn')
        lines.append(r'      <<{')
        lines.append(r'	  \new Voice = "Sop" {')
        lines.append(r'	    %\voiceOne')
        lines.append(r'	    \Sop')
        lines.append(r'	  }')
        lines.append(r'	}>>')
        lines.append(r'    }')
        lines.append(r'    \new Lyrics \lyricsto "Sop" { \words }')
        lines.append(r'    \new Staff {')
        lines.append(r'      \key g \major')
        lines.append(r'      \clef bass')
        lines.append(r'      \cadenzaOn')
        lines.append(r'      <<{')
        lines.append(r'	  \new Voice = "Bass" {')
        lines.append(r'	    %\voiceOne')
        lines.append(r'	    \Bass')
        lines.append(r'	  }')
        lines.append(r'	}>>')
        lines.append(r'    }')
        lines.append(r'  >>')
        lines.append(r'}')
        lines.append("")
    
    lines.append("% =======================")
    lines.append("% Layout")
    lines.append("% =======================")
    lines.append(r'\paper {')
    if model.format and model.format.raggedbottom:
        lines.append('ragged-bottom = ##t')
    else:
        lines.append('ragged-bottom = ##f')
    if model.format and model.format.raggedlastbottom:
        lines.append('ragged-last-bottom = ##t')
    else:
        lines.append('ragged-last-bottom = ##f')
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
