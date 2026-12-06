# Why: the one rule that decides where a parent starts. A PURE function:
# numbers in, number out, no database. That makes it easy to test and to explain.


def compute_start_module(
    level: str,
    scope_modules: list[int],
    per_module: dict[int, tuple[int, int]],  # module -> (items known, items total)
    known_ratio: float,
) -> int:
    if level == "beginner":
        return 0  # Module 0 has no signs: a gentle introduction for everyone new

    for module in scope_modules:
        known, total = per_module.get(module, (0, 0))
        # No items yet (expert has not approved any) counts as "not known",
        # so the parent starts there instead of skipping unseen content.
        if total == 0 or known / total < known_ratio:
            return module

    # Knew everything that was checked: start at the last module in range.
    return scope_modules[-1]