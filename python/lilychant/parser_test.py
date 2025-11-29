from lilychant.parser import parse
from lilychant.model import Barline, Script, Word, WordGroup

def test_simple():
    sample = """
        Tone TestTone
            Voices
                Soprano Treble
                Alto Treble
            Phrase P_One
                Voice Soprano c4 d e f g a
                Voice Alto a4 b c d e f
            Phrase P_Two
                Voice Soprano g4 f g f2
                Voice Alto e4 d e d2

        Chant "Sample Hymn" Tone TestTone
            Hel -- <lo world this> is-a test |
            One <two three> four five |
            (P_Two) five four three se -- ven ||

        Format ragged-bottom
    """
    script = parse(sample)

    assert isinstance(script, Script)
    assert len(script.tones) == 1
    assert len(script.chants) == 1
    assert script.format is not None

    # Verify Tone
    tone = script.tones[0]
    assert tone.name == "TestTone"
    assert len(tone.voices) == 2
    assert tone.voices[0].name == "Soprano"
    assert tone.voices[0].clef == "treble"
    assert tone.voices[1].name == "Alto"
    assert tone.voices[1].clef == "treble"
    assert len(tone.phrases) == 2

    phrase = tone.phrases[0]
    assert phrase.name == "P_One"
    assert len(phrase.voice_phrases) == 2

    soprano_voice = phrase.voice_phrases[0]
    assert soprano_voice.name == "Soprano"
    assert len(soprano_voice.notes.notes) == 6
    assert soprano_voice.notes.notes[0].pitch == "c"
    assert soprano_voice.notes.notes[0].duration == "4"

    alto_voice = phrase.voice_phrases[1]
    assert alto_voice.name == "Alto"
    assert len(alto_voice.notes.notes) == 6
    assert alto_voice.notes.notes[0].pitch == "a"
    assert alto_voice.notes.notes[0].duration == "4"

    chant = script.chants[0]
    assert chant.name == "Sample Hymn"
    assert chant.tone is tone # Should reference the same tone object
    assert len(chant.phrases) == 3

    lyric_phrase = chant.phrases[0]
    assert lyric_phrase.explicit_phrase is None
    assert len(lyric_phrase.phrase_words.words) == 5
    assert str(lyric_phrase.barline) == "|"

    # Verify Note Groups and Syllables
    assert lyric_phrase.phrase_words.words[0] == Word(type="text", literal="Hel")
    assert lyric_phrase.phrase_words.words[1] == Word(type="hyphen", literal="--")
    assert lyric_phrase.phrase_words.words[2] == WordGroup(
        words=[
            Word(type="text", literal="lo"),
            Word(type="text", literal="world"),
            Word(type="text", literal="this"),
        ]
    )
    assert lyric_phrase.phrase_words.words[3] == Word(type="text", literal="is-a")
    assert lyric_phrase.phrase_words.words[4] == Word(type="text", literal="test")

    # Verify Format
    assert script.format.ragged_bottom == True
    assert script.format.ragged_last_bottom == False
