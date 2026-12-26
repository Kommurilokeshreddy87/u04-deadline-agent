import collections
from u04 import CASES_FILE
from u04.dataset import generate, read_jsonl

def test_dataset_size_and_split():
    cases = read_jsonl(CASES_FILE)
    assert len(cases) == 50
    assert collections.Counter(c["split"] for c in cases) == {"dev": 12, "test": 38}
    assert all(c["synthetic"] is True for c in cases)

def test_template_never_crosses_splits_and_categories_in_both():
    cases = read_jsonl(CASES_FILE)
    tpl = collections.defaultdict(set)
    for c in cases: tpl[c["template_id"]].add(c["split"])
    assert all(len(s) == 1 for s in tpl.values())
    for cat in {c["category"] for c in cases}:
        assert {c["split"] for c in cases if c["category"] == cat} == {"dev", "test"}

def test_generator_is_reproducible_with_fixed_seed():
    assert generate() == read_jsonl(CASES_FILE)
