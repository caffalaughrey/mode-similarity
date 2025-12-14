from mode_similarity.model import KeyedMode, Mode
from mode_similarity.scoring import score_keyed
from mode_similarity.tonic import parse_tonic


def test_keyed_pitch_overlap_c_major_a_minor_is_one():
    ionian = Mode("Ionian", (2, 2, 1, 2, 2, 2, 1))
    aeolian = Mode("Aeolian", (2, 1, 2, 2, 1, 2, 2))
    c_major = KeyedMode(mode=ionian, tonic_pc=parse_tonic("C"))
    a_minor = KeyedMode(mode=aeolian, tonic_pc=parse_tonic("A"))
    b = score_keyed(c_major, a_minor)
    assert b.components["pitch_overlap"].score == 1.0


def test_parse_tonic_accepts_common_spellings():
    assert parse_tonic("C") == 0
    assert parse_tonic("Bb") == 10
    assert parse_tonic("F#") == 6
    assert parse_tonic("1") == 1


