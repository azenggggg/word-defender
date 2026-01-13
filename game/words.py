import random

WORD_BANK = {
    "easy": [
        "cat","dog","sun","moon","book","code","rain","tree","milk","fish",
        "blue","green","happy","sad","fast","slow","run","jump","play","game"
    ],
    "medium": [
        "python","visual","memory","object","method","string","random","window","keyboard","function",
        "project","folder","module","import","cursor","update","render","score","health","combo"
    ],
    "hard": [
        "asynchronous","probability","performance","configuration","optimization","responsiveness",
        "architecture","documentation","refactoring","synchronization"
    ]
}

def pick_word(level: int) -> str:
    # naik level -> peluang medium/hard naik
    r = random.random()
    if level <= 2:
        pool = WORD_BANK["easy"] if r < 0.8 else WORD_BANK["medium"]
    elif level <= 5:
        pool = WORD_BANK["easy"] if r < 0.35 else (WORD_BANK["medium"] if r < 0.9 else WORD_BANK["hard"])
    else:
        pool = WORD_BANK["medium"] if r < 0.65 else WORD_BANK["hard"]
    return random.choice(pool)
