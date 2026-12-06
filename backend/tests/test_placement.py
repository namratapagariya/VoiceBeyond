from app.services.placement import compute_start_module


def test_beginner_starts_at_zero():
    assert compute_start_module("beginner", [], {}, 0.7) == 0


def test_starts_at_first_weak_module():
    per_module = {1: (2, 2), 2: (1, 2), 3: (0, 2)}   # 100%, 50%, 0%
    assert compute_start_module("some", [1, 2, 3], per_module, 0.7) == 2


def test_knows_everything_starts_at_last_module():
    per_module = {1: (2, 2), 2: (2, 2), 3: (2, 2)}
    assert compute_start_module("some", [1, 2, 3], per_module, 0.7) == 3


def test_module_without_items_counts_as_unknown():
    assert compute_start_module("some", [1, 2, 3], {1: (0, 0)}, 0.7) == 1