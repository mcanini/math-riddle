# Math Riddle Worksheet Generator

Generate printable math riddle worksheets as self‑contained HTML files. Each worksheet shows a grid of arithmetic problems; solving them reveals letters that decode a kid‑friendly joke punchline.

## Features

- Difficulty levels: `easy`, `medium`, `hard`
- Deterministic output with `--seed`
- Control operations with `--ops` (e.g., `"+,*,/"`)
- Options for negatives and division with remainders
- Accessible, print‑friendly HTML output with date and name line

## Quick Start

Requirements: Python 3.9+

Generate a worksheet and write the HTML file path to stdout:

```bash
python main.py --difficulty medium --seed 123 --output worksheet.html
```

Open `worksheet.html` in your browser and print.

## Command Line Options

- `--difficulty {easy,medium,hard}`: Problem difficulty (default: `medium`).
- `--joke_len INT`: Target punchline length if using an external LLM (CLI uses built‑ins by default).
- `--seed INT`: RNG seed for reproducible worksheets.
- `--title TEXT`: Page title (default: `Fun with Math!`).
- `--allow-negative`: Permit negative intermediate/final results.
- `--allow-division-remainder`: Allow division that produces non‑trivial quotients (validated to integers).
- `--num-choices-per-row INT`: Problem grid columns (default: `3`).
- `--locale TEXT`: HTML language tag, e.g. `en-US`.
- `--ops TEXT`: Restrict operations, e.g. `"+,−"` or `"+,*,/"` (symbols `×` and `÷` supported).
- `--show-key`: Include an answer key in output (flag is wired; current template does not render a separate key).
- `--question TEXT`: Optional riddle question shown above the decode area.
- `--output PATH`: Output HTML filename; if omitted, defaults to `worksheet_<difficulty>_<seed|rand>.html`.

Run `python main.py -h` for the auto‑generated help.

## How It Works

- `arithmetic.py`: Generates arithmetic expressions within difficulty constraints.
- `mapping.py`: Builds the number→letter mapping used to decode the punchline.
- `jokes.py`: Supplies kid‑safe fallback punchlines; can integrate an LLM if provided by the caller.
- `render.py`: Produces accessible, print‑friendly HTML for problems and the decode grid.
- `main.py`: CLI wrapper that ties everything together and writes the HTML file.

## Notes and Caveats

- This codebase was AI‑generated using ChatGPT (5 Thinking). Mistakes are possible; review before classroom use.
- Input is validated conservatively when evaluating expressions, but you should still sanity‑check outputs.

## License

Released under the 2‑clause BSD license. See `LICENSE`.
