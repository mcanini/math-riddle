from __future__ import annotations
import random, math
from dataclasses import dataclass
@dataclass
class DifficultyProfile:
    name: str
    min_operand: int
    max_operand: int
    max_result: int
    max_ops: int
    division_even_ratio: float
    allow_negative_default: bool
EASY = DifficultyProfile("easy", 0, 12, 100, 1, 1.0, False)
MEDIUM = DifficultyProfile("medium", 0, 20, 400, 2, 0.9, False)
HARD = DifficultyProfile("hard", 0, 30, 600, 2, 1.0, False)
DISPLAY = {"+": "+", "-": "−", "*": "×", "/": "÷"}
def choose_profile(name: str) -> DifficultyProfile:
    return {'easy': EASY, 'medium': MEDIUM, 'hard': HARD}.get(name, MEDIUM)
def _rand_operand(rng: random.Random, lo: int, hi: int) -> int:
    lo = max(1, lo)
    return rng.randint(lo, hi)
def _valid_result(res: float) -> bool:
    return math.isfinite(res) and abs(res) < 10**9
def generate_expression(profile: DifficultyProfile, rng: random.Random,
                        allow_negative: bool, allow_division_remainder: bool,
                        allowed_ops: set[str] | None = None) -> tuple[str, int]:
    if not allowed_ops:
        allowed_ops = {'+','-','*','/'}
    max_ops = max(1, profile.max_ops)
    for _ in range(800):
        num_ops = rng.randint(1, max_ops)
        ops_seq = [rng.choice(tuple(allowed_ops)) for _ in range(num_ops)]
        vals = [_rand_operand(rng, profile.min_operand, profile.max_operand) for _ in range(num_ops+1)]
        # guard division zeros
        for i,op in enumerate(ops_seq):
            if op == "/" and vals[i+1] == 0:
                vals[i+1] = 1
        res = float(vals[0])
        ok = True
        expr_str = str(vals[0])
        for i,op in enumerate(ops_seq):
            a = res; b = vals[i+1]
            if op == '/':
                if not allow_division_remainder:
                    if abs(a - round(a)) > 1e-9: ok=False; break
                    a = int(round(a)); b = int(b) or 1
                    if b == 0 or (a != 0 and a % b != 0): ok=False; break
                    res = a // b
                else:
                    if b == 0: ok=False; break
                    res = a / b
                    if abs(res - round(res)) > 1e-9: ok=False; break
                    res = int(round(res))
            elif op == '-':
                res = a - b
                if not allow_negative and res < 0: ok=False; break
            elif op == '+':
                res = a + b
            elif op == '*':
                res = a * b
            else:
                ok=False; break
            # Parenthesize current expr_str with op and next value
            expr_str = f'({expr_str} {DISPLAY[op]} {b})'
            if not _valid_result(res) or abs(res) > profile.max_result or abs(res) == 0:
                ok=False; break
        if not ok: continue
        if not allow_negative and res < 0: continue
        if num_ops == 1 and (vals[0] in (1,) or vals[1] in (1,)):
            import random as _r
            if _r.random() < 0.7: continue
        return expr_str, int(res)
    raise RuntimeError('Failed to generate expression meeting constraints.')