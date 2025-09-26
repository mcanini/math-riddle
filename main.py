from __future__ import annotations
import argparse, random, re
from typing import List, Set, Optional
from jokes import fetch_kid_joke_punchline
from mapping import build_multi_map
from render import render_html
VERSION = "1.2.2"
def parse_args(argv: List[str] | None = None):
    ap = argparse.ArgumentParser(description='Math Riddle Worksheet generator')
    ap.add_argument('--difficulty', choices=['easy','medium','hard'], default='medium')
    ap.add_argument('--joke_len', type=int, default=None)
    ap.add_argument('--seed', type=int, default=None)
    ap.add_argument('--title', type=str, default='Fun with Math!')
    ap.add_argument('--allow-negative', action='store_true', default=False)
    ap.add_argument('--allow-division-remainder', action='store_true', default=False)
    ap.add_argument('--num-choices-per-row', type=int, default=3, help='Columns in problem grid')
    ap.add_argument('--locale', type=str, default='en-US')
    ap.add_argument('--ops', type=str, default=None, help="Restrict ops, e.g., '+,-' or '+,*,/'")
    ap.add_argument('--show-key', action='store_true', default=False)
    ap.add_argument('--question', type=str, default=None, help='Optional riddle question to display above the decode')
    ap.add_argument('--output', type=str, default=None, help='Output HTML filename')
    return ap.parse_args(argv)
def _eval_expr(expr: str) -> int:
    s = expr.replace('×', '*').replace('÷', '/').replace('−', '-')
    if not re.fullmatch(r'[0-9+\-*/() ]+', s):
        raise ValueError(f'Unsafe expression: {expr}')
    val = eval(s, {'__builtins__': {}}, {})
    if abs(val - round(val)) > 1e-9:
        raise AssertionError(f'Non-integer result during validation for: {expr} = {val}')
    return int(round(val))
def generate_worksheet(difficulty: str = 'medium',
                       joke_len: int | None = None,
                       seed: int | None = None,
                       title: str = 'Add, Subtract, Multiply, or Divide',
                       allow_negative: bool = False,
                       allow_div_rem: bool = False,
                       columns: int = 3,
                       locale: str = 'en-US',
                       ops: str | None = None,
                       show_key: bool = False,
                       question: Optional[str] = None,
                       llm_callable=None) -> str:
    rng = random.Random(seed)
    punch, question = fetch_kid_joke_punchline(difficulty, joke_len, rng, llm_callable=llm_callable)
    allowed_ops: Set[str] | None = None
    if ops:
        allowed_ops = set([o.strip() for o in ops.split(',') if o.strip()])
        rep = { 'x':'*', '×':'*', '÷':'/' }
        allowed_ops = set(rep.get(o, o) for o in allowed_ops)
    from collections import Counter, defaultdict
    counts = Counter([c for c in punch if c != ' '])
    mapping, problems, letter_to_numbers = build_multi_map(
        dict(counts), difficulty, rng, allow_negative, allow_div_rem, allowed_ops, max_per_number=3
    )
    per_number_used = defaultdict(int)
    decode_numbers = []
    for ch in punch:
        if ch == ' ':
            continue
        nums = letter_to_numbers[ch]
        pick = min(nums, key=lambda n: per_number_used[n])
        if per_number_used[pick] >= 3:
            from arithmetic import choose_profile, generate_expression
            profile = choose_profile(difficulty)
            for _try in range(800):
                expr_new, val_new = generate_expression(profile, rng, allow_negative, allow_div_rem, allowed_ops)
                if val_new in mapping:
                    continue
                mapping[val_new] = ch
                problems.append((expr_new, val_new, ch))
                letter_to_numbers[ch].append(val_new)
                pick = val_new
                break
        decode_numbers.append(pick)
        per_number_used[pick] += 1
    used_set = set(decode_numbers)
    first_for_num = {}
    for expr, val, tag in problems:
        if val in used_set and val not in first_for_num:
            first_for_num[val] = (expr, val, tag)
    problems = [first_for_num[n] for n in used_set if n in first_for_num]
    for expr, val, tag in problems:
        if _eval_expr(expr) != val:
            raise AssertionError(f'Validation failed: {expr} != {val}')
    qline = question
    html = render_html(title, difficulty, problems, mapping, punch, seed, VERSION, columns, show_key, locale,
                       decode_numbers=decode_numbers, question_line=qline)
    return html
def main(argv: List[str] | None = None):
    args = parse_args(argv)
    html = generate_worksheet(
        difficulty=args.difficulty,
        joke_len=args.joke_len,
        seed=args.seed,
        title=args.title,
        allow_negative=args.allow_negative,
        allow_div_rem=args.allow_division_remainder,
        columns=args.num_choices_per_row,
        locale=args.locale,
        ops=args.ops,
        show_key=args.show_key,
        question=args.question,
        llm_callable=None,
    )
    out = args.output or f'worksheet_{args.difficulty}_{args.seed if args.seed is not None else "rand"}.html'
    with open(out, 'w', encoding='utf-8') as f:
        f.write(html)
    print(out)
if __name__ == '__main__':
    main()