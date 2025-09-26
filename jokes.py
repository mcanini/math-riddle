import random, re
KID_SAFE_THEMES = ["SCHOOL","ANIMALS","FOOD","SPORTS","MATH"]
FALLBACK_PUNCHLINES = {
 "BECAUSE IT WAS A PIECE OF CAKE": 'Why did the boy eat his math homework?',
 "TO GET TO THE OTHER SLIDE": 'Why did the kid bring a ladder to school?',
 "BECAUSE THE TEACHER SAID SO": 'Why did the student eat his homework?',
 "BECAUSE IT NEEDED A LITTLE PRACTICE": 'Why did the math book look sad?',
 "BECAUSE THE PENCIL WAS SHARP": 'Why did the pencil break?',
 "SO IT COULD COUNT MORE SHEEP": 'Why did the sheep go to school?',
 "BECAUSE LUNCH WAS A BIG DEAL": 'Why did the kid bring a ladder to school?',
 "TO CATCH UP WITH THE KETCHUP": 'Why did the tomato turn red?',
 "BECAUSE THE MATH WAS ADDICTIVE": 'Why did the student love math?',
 "BECAUSE THE BOOK HAD A COVER": 'Why did the book go to the doctor?',
 "SO THE COOKIE WOULD CRUMBLE": 'Why did the cookie go to the doctor?',
 "TO FIND THE MISSING HOMEWORK": 'Why did the student bring a ladder to school?',
 "BECAUSE THE DESK WAS BUSY": 'Why did the desk break?',
 "SO THE BANANA COULD SPLIT": 'Why did the banana go to the doctor?',
 "BECAUSE THE NOTE HIT THE RIGHT KEY": 'Why did the note go to the doctor?',
 "BECAUSE THE TACO TUESDAY RULES": 'Why did the taco cross the road?',
 "SO THE CHICKEN COULD STUDY EGGS": 'Why did the chicken go to school?',
 "BECAUSE THE PROBLEM WAS SOLVED": 'Why did the math book look sad?',
 "TO MAKE THE PIZZA PROUD": 'Why did the pizza apply for a job?',
 "BECAUSE THE BALL BOUNCED BACK": 'Why did the ball go to school?',
}
_UPPER_ALLOWED_RE = re.compile(r'^[A-Z ]+$')
def _sanitize_punchline(s: str) -> str:
    s = s.upper()
    s = re.sub(r'[^A-Z ]+', ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s
def _valid_punchline(s: str) -> bool:
    if not (15 <= len(s) <= 60): return False
    if not _UPPER_ALLOWED_RE.match(s): return False
    for r in ['HATE','DUMB','STUPID','KILL','DIE','WEAPON','BLOOD']:
        if r in s: return False
    return True
def fetch_kid_joke_punchline(difficulty: str, target_len: int | None, rng: random.Random, llm_callable=None, max_retries: int = 3) -> tuple[str, str]:
    def consider(raw: str) -> str | None:
        s = _sanitize_punchline(raw)
        return s if _valid_punchline(s) else None
    attempts = 0
    prompt = 'Give only the punchline...'
    while llm_callable and attempts < max_retries:
        attempts += 1
        try:
            cand = consider(llm_callable(prompt))
            if cand: return cand, ''
        except Exception:
            pass
    cands = list(FALLBACK_PUNCHLINES.keys()); rng.shuffle(cands)
    for c in cands:
        s = consider(c)
        if s: return s, FALLBACK_PUNCHLINES[s]
    return 'TO GET TO THE OTHER SLIDE', 'Why did the kid bring a ladder to school?'
