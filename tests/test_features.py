from mode_similarity.features.cadence import cadence_similarity, cadence_vector
from mode_similarity.features.functional_profile import functional_profile_similarity, functional_profile_vector
from mode_similarity.features.ic_vector import ic_vector_similarity
from mode_similarity.features.pitch_overlap import pitch_overlap_similarity
from mode_similarity.features.step_pattern import step_pattern_similarity
from mode_similarity.features.symmetry import symmetry_similarity
from mode_similarity.features.tertian_harmony import tertian_harmony_similarity
from mode_similarity.model import Mode


def test_pitch_overlap_jaccard_major_vs_lydian():
    major = Mode("Major", (2, 2, 1, 2, 2, 2, 1))
    lydian = Mode("Lydian", (2, 2, 2, 1, 2, 2, 1))
    sim, det = pitch_overlap_similarity(major.pcset, lydian.pcset)
    assert 0.0 < sim < 1.0
    assert det is not None
    assert det.intersection == 6


def test_step_pattern_rotation_invariance_ionian_dorian():
    ionian = (2, 2, 1, 2, 2, 2, 1)
    dorian = (2, 1, 2, 2, 2, 1, 2)  # rotation
    sim, det = step_pattern_similarity(ionian, dorian)
    assert sim == 1.0
    assert det.normalized_l1_distance == 0.0


def test_ic_vector_cosine_identical():
    a = Mode("A", (2, 2, 1, 2, 2, 2, 1))
    b = Mode("B", (2, 2, 1, 2, 2, 2, 1))
    sim, _ = ic_vector_similarity(a.ic_vector, b.ic_vector)
    assert sim == 1.0


def test_symmetry_similarity_whole_tone_vs_major():
    major = Mode("Major", (2, 2, 1, 2, 2, 2, 1))
    whole = Mode("WholeTone", (2, 2, 2, 2, 2, 2))
    sim, det = symmetry_similarity(major.symmetry_order, whole.symmetry_order)
    assert det.order_a == 0
    assert det.order_b == 5
    assert 0.0 <= sim < 1.0


def test_tertian_harmony_similarity_self_is_one():
    major = Mode("Major", (2, 2, 1, 2, 2, 2, 1))
    sim, _ = tertian_harmony_similarity(major.scale_pcs, major.scale_pcs)
    assert sim == 1.0


def test_cadence_vector_major_has_leading_tone():
    major = Mode("Major", (2, 2, 1, 2, 2, 2, 1))
    dorian = Mode("Dorian", (2, 1, 2, 2, 2, 1, 2))
    vmaj = cadence_vector(major.pcset, major.ic_vector)
    vdor = cadence_vector(dorian.pcset, dorian.ic_vector)
    assert vmaj.leading_tone == 1.0
    assert vdor.leading_tone == 0.0
    sim, _ = cadence_similarity(vmaj, vdor)
    assert 0.0 <= sim < 1.0


def test_functional_profile_vector_range_and_similarity_self():
    major = Mode("Major", (2, 2, 1, 2, 2, 2, 1))
    v = functional_profile_vector(major.pcset)
    assert len(v) == 12
    assert all(0.0 <= x <= 1.0 for x in v)
    sim, _ = functional_profile_similarity(major.pcset, major.pcset)
    assert sim == 1.0


