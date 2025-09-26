from __future__ import annotations
import random, math
from typing import Dict, List, Tuple, Set
from arithmetic import generate_expression, choose_profile
def build_multi_map(letter_counts: Dict[str,int], difficulty: str, rng: random.Random,
                    allow_negative: bool, allow_div_remainder: bool,
                    allowed_ops: set[str] | None = None,
                    max_per_number: int = 3) -> tuple[Dict[int,str], List[tuple[str,int,str]], Dict[str, List[int]]]:
    profile = choose_profile(difficulty)
    used_numbers: Set[int] = set()
    mapping: Dict[int, str] = {}
    problems: List[Tuple[str,int,str]] = []
    letter_to_numbers: Dict[str, List[int]] = {}
    for L, cnt in letter_counts.items():
        needed = max(1, math.ceil(cnt / max_per_number))
        nums_for_L: List[int] = []
        for _ in range(needed):
            for _try in range(800):
                expr, val = generate_expression(profile, rng, allow_negative, allow_div_remainder, allowed_ops)
                if val in used_numbers: continue
                used_numbers.add(val); mapping[val] = L
                problems.append((expr, val, L)); nums_for_L.append(val); break
            else:
                raise RuntimeError(f'Could not generate enough unique numbers for letter {L}')
        letter_to_numbers[L] = nums_for_L
    return mapping, problems, letter_to_numbers