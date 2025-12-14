from mode_similarity.model import Mode
from mode_similarity.scoring import neighbors, score


def test_score_breakdown_components_present():
    a = Mode("Major", (2, 2, 1, 2, 2, 2, 1))
    b = Mode("Lydian", (2, 2, 2, 1, 2, 2, 1))
    s = score(a, b)
    assert 0.0 <= s.total <= 1.0
    assert "pitch_overlap" in s.components
    assert "step_pattern" in s.components
    assert "ic_vector" in s.components
    assert "tertian_harmony" in s.components
    assert "cadence" in s.components
    assert "symmetry" in s.components
    assert "functional_profile" in s.components


def test_neighbors_sorted_deterministically():
    q = Mode("Major", (2, 2, 1, 2, 2, 2, 1))
    cands = [
        Mode("Lydian", (2, 2, 2, 1, 2, 2, 1)),
        Mode("Mixolydian", (2, 2, 1, 2, 2, 1, 2)),
        Mode("Minor", (2, 1, 2, 2, 1, 2, 2)),
    ]
    nn = neighbors(q, cands, k=3)
    assert len(nn) == 3
    # strongest should be one of the close major-family modes
    assert nn[0].mode_b in {"Lydian", "Mixolydian"}


