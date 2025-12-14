from mode_similarity.model import (
    Mode,
    ic_vector_from_pcset,
    step_pattern_to_scale_pcs,
    transpositional_symmetry_order,
)


def test_step_pattern_to_scale_pcs_major():
    # major/ionian: 2 2 1 2 2 2 1 => pcs: 0 2 4 5 7 9 11
    assert step_pattern_to_scale_pcs([2, 2, 1, 2, 2, 2, 1]) == (0, 2, 4, 5, 7, 9, 11)


def test_ic_vector_basic():
    # major triad {0,4,7}: intervals: 4,7,3 => ic 3:1, ic 4:1, ic 5:1
    assert ic_vector_from_pcset(frozenset({0, 4, 7})) == (0, 0, 1, 1, 1, 0)


def test_symmetry_order_whole_tone():
    # whole tone collection: {0,2,4,6,8,10} => symmetries by k in {2,4,6,8,10} => 5
    assert transpositional_symmetry_order(frozenset({0, 2, 4, 6, 8, 10})) == 5


def test_mode_derivations():
    m = Mode(name="Major", step_pattern=(2, 2, 1, 2, 2, 2, 1))
    assert m.scale_pcs == (0, 2, 4, 5, 7, 9, 11)
    assert m.pcset == frozenset({0, 2, 4, 5, 7, 9, 11})
    assert len(m.ic_vector) == 6
    assert m.symmetry_order == 0


