from __future__ import annotations
import html, datetime
from typing import Dict, List, Tuple, Optional
def _wrap_decode_phrase(punch: str, max_cells_per_row: int = 24) -> List[str]:
    words = punch.split(' '); rows=[]; row=[]; count=0
    for w in words:
        if count and count+len(w)+1>max_cells_per_row:
            rows.append(' '.join(row)); row=[w]; count=len(w)
        else:
            if count==0: row=[w]; count=len(w)
            else: row.append(w); count+=1+len(w)
    if row: rows.append(' '.join(row))
    return rows
def render_html(title: str, difficulty: str, problems: List[Tuple[str,int,str]], mapping: Dict[int,str],
                punchline: str, seed: int | None, version: str, columns: int = 3,
                show_key: bool = False, locale: str = 'en-US',
                decode_numbers: Optional[List[Optional[int]]] = None,
                question_line: Optional[str] = None) -> str:
    text_rows = _wrap_decode_phrase(punchline, max_cells_per_row=24)
    nums = decode_numbers if decode_numbers is not None else []
    flat_idx = 0
    def decode_row_html(row_text: str) -> str:
        nonlocal flat_idx
        cells=[]
        for ch in row_text:
            if ch==' ':
                cells.append('<td class="word-gap" aria-hidden="true"></td>')
            else:
                num = nums[flat_idx] if flat_idx < len(nums) else ''
                flat_idx += 1
                cells.append(f'<td class="cell" aria-label="decode cell"><div class="answer-line"></div><div class="num">{html.escape(str(num))}</div></td>')
        return '<tr>' + ''.join(cells) + '</tr>'
    problem_cards=[]
    for expr, _, tag in problems:
        tag_html = f'<div class="tag" aria-label="letter tag">{html.escape(tag)}</div>' if tag else ''
        problem_cards.append(f'<div class="problem" role="group" aria-label="problem cell">{tag_html}<div class="expr">{html.escape(expr)} =</div><div class="answer-line" aria-label="blank answer"></div></div>')
    now = datetime.date.today().strftime('%b %d, %Y')
    subtitle = f'{difficulty.title()} · Date: {now} · Name: __________________'
    qline = question_line or 'Why did the student …?'
    html_doc = f'''<!DOCTYPE html>
<html lang="{locale}">
<head>
  <meta charset="utf-8" />
  <title>{html.escape(title)}</title>
  <style>
    :root {{ --grid-gap: 10px; }}
    * {{ box-sizing: border-box; }}
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, "Noto Sans", "Liberation Sans", sans-serif; margin: 12mm; color: #000; line-height: 1.35; }}
    h1 {{ font-size: 18pt; margin: 0 0 4px 0; }}
    .subtitle {{ font-size: 10pt; margin-bottom: 10px; }}
    .grid {{ display: grid; grid-template-columns: repeat({columns}, 1fr); gap: var(--grid-gap); }}
    .problem {{ border: 1px solid #000; padding: 10px; min-height: 54px; }}
    .expr {{ font-size: 14pt; }}
    .answer-line {{ border-bottom: 2px solid #000; height: 22px; margin-top: 6px; }}
    .tag {{ float: right; border: 1px solid #000; padding: 2px 6px; font-weight: 700; background: #eee; }}
    .section {{ margin-top: 14px; }}
    .decode table {{ border-collapse: collapse; width: 100%; }}
    .decode .cell {{ border: 1px solid #000; height: 44px; width: 28px; }}
    .decode .num {{ font-size: 10pt; text-align: center; margin-top: 4px; }}
    .word-gap {{ width: 16px; }}
    .instruction {{ margin: 8px 0 6px; }}
    .qline {{ font-size: 12pt; margin-top: 6px; }}
    footer {{ margin-top: 16px; font-size: 8pt; color: #000; }}
  </style>
</head>
<body>
  <header>
    <h1>{html.escape(title)}</h1>
    <div class="subtitle">{html.escape(subtitle)}</div>
  </header>
  <section class="section" aria-label="problems">
    <div class="grid">
      {''.join(problem_cards)}
    </div>
  </section>
  <section class="section decode" aria-label="riddle">
    <h2 style="font-size:14pt; margin: 10px 0 0 0;">Riddle:</h2>
    <div class="qline"><b>{html.escape(qline)}</b></div>
    <div class="instruction">Write the letters that match the answers above to find out.</div>
    <table role="table" aria-label="decode table">
      {''.join(decode_row_html(r) for r in text_rows)}
    </table>
  </section>
  <footer>
    Seed: {html.escape(str(seed) if seed is not None else 'random')} · Version: {html.escape(version)}
  </footer>
</body>
</html>'''
    return html_doc