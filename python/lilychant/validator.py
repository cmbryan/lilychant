"""
Validator for LilyChant.
Ports the Xtend validator to Python.
"""
from typing import List
from .model import Script, Chant, LyricPhrase, NoteGroup, VoicePhrase


class ValidationError(Exception):
    """Validation error."""
    def __init__(self, message: str, line: int = None):
        self.message = message
        self.line = line
        super().__init__(self.message)


def validate(script: Script) -> List[ValidationError]:
    """
    Validate a Script model.
    Returns a list of validation errors.
    """
    errors = []
    
    for chant in script.chants:
        if chant.tone is None:
            errors.append(ValidationError(f"Chant '{chant.name}' references undefined tone"))
            continue
        
        for voice_name in chant.tone.voice_names:
            # This logic is copied from the generator
            current_phrase_index = -1
            
            for lyric_phrase in chant.phrases:
                if lyric_phrase.explicit_phrase is not None:
                    current_phrase_index = chant.tone.phrases.index(lyric_phrase.explicit_phrase)
                else:
                    current_phrase_index = (current_phrase_index + 1) % len(chant.tone.phrases)
                    # Special case for 'final' phrase
                    while (chant.tone.phrases[current_phrase_index].name.lower().endswith("final") and
                           current_phrase_index != 0):
                        current_phrase_index = (current_phrase_index + 1) % len(chant.tone.phrases)
                
                note_phrase = chant.tone.phrases[current_phrase_index]
                
                # Find target voice
                target_voice = None
                for voice in note_phrase.voices:
                    if voice.name.name == voice_name.name:
                        target_voice = voice
                        break
                
                if target_voice is None:
                    errors.append(ValidationError(
                        f"Voice '{voice_name.name}' not found in phrase '{note_phrase.name}'"
                    ))
                    continue
                
                # Match the notes to the syllables
                note_index = 0
                for note_group in lyric_phrase.note_groups:
                    syllables = [s for s in note_group.syllables 
                                if s.literal not in ['_', '__', '--']]
                    in_slur = False
                    
                    syllable_index = 0
                    while syllable_index < len(note_group.syllables):
                        if note_index >= len(target_voice.notes):
                            errors.append(ValidationError(
                                f"More syllables than notes in phrase '{note_phrase.name}', "
                                f"voice '{voice_name.name}' (syllable {syllable_index}, note {note_index})"
                            ))
                            break
                        
                        syllable = note_group.syllables[syllable_index]
                        
                        if syllable.literal == "--" or syllable.literal == "_":
                            # skip to the next syllable
                            pass
                        elif syllable.literal == "__":
                            if not in_slur:
                                in_slur = True
                            # slurring implies advance to the next note,
                            # *unless* it's the first of a note-group
                            if syllable_index > 0:
                                note_index += 1
                        else:
                            if in_slur:
                                in_slur = False
                        
                        syllable_index += 1
                    
                    note_index += 1
    
    return errors
