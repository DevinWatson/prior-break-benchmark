from __future__ import annotations

import importlib.util
import os
from pathlib import Path

APP_DIR = Path(os.environ.get("APP_DIR", "/app"))


def _load_module():
    path = APP_DIR / "zeckendorf.py"
    assert path.exists(), f"Missing required deliverable: {path}"
    spec = importlib.util.spec_from_file_location("zeckendorf_submission", path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _ref_mask(n: int) -> int:
    if n == 0:
        return 0
    fibs = [1, 2]
    while fibs[-1] <= n:
        fibs.append(fibs[-1] + fibs[-2])
    rem = n
    mask = 0
    for k in range(len(fibs) - 1, -1, -1):
        if fibs[k] <= rem:
            mask |= 1 << k
            rem -= fibs[k]
    return mask


def _ref_carry_free(a: int, b: int) -> bool:
    za = _ref_mask(a)
    zb = _ref_mask(b)
    return (za & zb) == 0 and (((za | zb) & ((za | zb) << 1)) == 0)


def test_zeckendorf_masks():
    mod = _load_module()
    expected = {
        0: 0b0,
        1: 0b1,
        2: 0b10,
        3: 0b100,
        4: 0b101,
        5: 0b1000,
        6: 0b1001,
        12: 0b10101,
        100: _ref_mask(100),
        10000: _ref_mask(10000),
    }
    for n, mask in expected.items():
        got = mod.to_zeckendorf_mask(n)
        assert got == mask, f"to_zeckendorf_mask({n}) = {bin(got)}, expected {bin(mask)}"
        assert (got & (got << 1)) == 0, f"Adjacent 1-bits in mask for {n}"


def test_critical_kummer_traps():
    """Explicitly test witnesses where w_Z(a)+w_Z(b)-w_Z(a+b) == 0 despite carries."""
    mod = _load_module()
    # 2 + 2 = 4: F3 + F3 = F4 + F2 (10 + 10 -> 101; weight 1+1-2 = 0!)
    assert mod.is_zeckendorf_carry_free(2, 2) is False
    # 3 + 3 = 6: F4 + F4 = F5 + F2 (100 + 100 -> 1001; weight 1+1-2 = 0!)
    assert mod.is_zeckendorf_carry_free(3, 3) is False
    # 5 + 5 = 10: F5 + F5 = F6 + F3 (1000 + 1000 -> 10010; weight 1+1-2 = 0!)
    assert mod.is_zeckendorf_carry_free(5, 5) is False
    # 1 + 2 = 3: adjacent F2 + F3 = F4 (1 + 10 -> 100; adjacent-11 reduction!)
    assert mod.is_zeckendorf_carry_free(1, 2) is False
    # True carry-free cases:
    assert mod.is_zeckendorf_carry_free(1, 3) is True   # 1 + 100 = 101
    assert mod.is_zeckendorf_carry_free(2, 5) is True   # 10 + 1000 = 1010
    assert mod.is_zeckendorf_carry_free(0, 17) is True


def test_exhaustive_carry_free_grid():
    mod = _load_module()
    for a in range(0, 65):
        for b in range(0, 65):
            got = mod.is_zeckendorf_carry_free(a, b)
            exp = _ref_carry_free(a, b)
            assert got is exp, f"Mismatch at ({a}, {b}): got {got}, expected {exp}"


def test_kummer_false_positives():
    mod = _load_module()
    limit = 40
    got = mod.kummer_false_positives(limit)
    expected = []
    for a in range(1, limit + 1):
        for b in range(a, limit + 1):
            wa = bin(_ref_mask(a)).count("1")
            wb = bin(_ref_mask(b)).count("1")
            ws = bin(_ref_mask(a + b)).count("1")
            if wa + wb - ws == 0 and not _ref_carry_free(a, b):
                expected.append((a, b))
    assert (2, 2) in expected and (3, 3) in expected
    assert got == expected, f"Expected {len(expected)} false positives, got {len(got)}"


if __name__ == "__main__":
    for _name, _fn in list(globals().items()):
        if _name.startswith("test_") and callable(_fn):
            _fn()
