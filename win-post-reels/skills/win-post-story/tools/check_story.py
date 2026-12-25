"""check_story.py: reads the story folder of one win reel and stops when something in it is not true, not allowed or not private.

  python check_story.py my-story

Nothing to install, nothing is sent anywhere, no file is changed. The folder holds:
  post.txt        the whole post, copied word for word. First line = title. After a line "--- comments ---" the author's own comments
  permission.md   what the author said yes to. It needs the lines  permission: yes  and  covers: (where the reel may be shown)
  facts.md        facts that are not in the post, one per line:  - fact | source
  script.md       the spoken text under the heading "## Script". Sentences of the author stand in "quotation marks"
  private.txt     names, user names and companies that nobody may see or hear, one per line. Never share this file
  post.json       optional: what the card in the film will show

STOP = do not go on.  LOOK = a person has to decide.  OK = fine.
It compares words and numbers. It does not understand the story, so read everything once yourself."""
import json, re, sys
from pathlib import Path

SMALL = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split())}
TENS = {w: 20 + 10 * i for i, w in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split())}
ORDINAL = {"first": None, "second": None, "third": 3, "fourth": 4, "fifth": 5, "sixth": 6, "seventh": 7, "eighth": 8, "ninth": 9, "tenth": 10, "eleventh": 11, "twelfth": 12, "thirteenth": 13, "fourteenth": 14, "fifteenth": 15, "sixteenth": 16, "seventeenth": 17, "eighteenth": 18, "nineteenth": 19, "twentieth": 20, "thirtieth": 30}
BIG = {"hundred": 100, "thousand": 1000, "million": 1_000_000}
MONEY = r"\$|€|£|\b(dollars?|euros?|pounds?|usd|eur|revenue|income|profit|salary|retainer|mrr)\b"
PROMISE = r"\b(guarantee[ds]?|get rich|passive income|financial freedom|quit your job|make money|earn(ing)? more|get paid|your (first|next) (paying )?(client|customer|deal)|same results?|six[- ]figures?|you(?:'ll| will) (earn|make|get|have|win|double|land))\b"


def bare(text):
    return " ".join(re.sub(r"[^\w' ]", " ", text.lower().replace("\u2019", "'").replace("\u2018", "'").replace("_", " ")).split())


def said_in(quote, text):
    """is every part of the quote in the text, word for word and in this order? " ... " marks words that were left out"""
    rest = f" {bare(text)} "
    for part in filter(None, map(bare, re.split(r"\.\.\.|\u2026", quote))):
        i = rest.find(f" {part} ")
        if i < 0: return False
        rest = rest[i + len(part) + 1:]
    return True


def numbers(text):
    """every number in a text, also written in words: "thirty-five hundred" gives 3500. "one" is left out, it is rarely a number"""
    text = text.lower().replace("\u2019", "'"); found = set()
    for n, k in re.findall(r"(\d[\d,]*(?:\.\d+)?)\s*(k\b|m\b)?", text): found.add(float(n.replace(",", "")) * {"k": 1e3, "m": 1e6}.get(k, 1))
    total = part = 0; open_ = False
    for w in re.findall(r"[a-z']+|[.,;:!?]", text.replace("-", " ")) + ["."]:
        value = SMALL.get(w, TENS.get(w))
        if value is not None: part += value; open_ = True
        elif w in BIG and open_:
            if w == "hundred": part = max(part, 1) * 100
            else: total += max(part, 1) * BIG[w]; part = 0
        elif w == "and" and open_: continue
        else:
            if ORDINAL.get(w): part += ORDINAL[w]; open_ = True
            if open_ and total + part != 1: found.add(float(total + part))
            total = part = 0; open_ = False
    return found


def main(folder):
    result = {"STOP": 0, "LOOK": 0}

    def say(kind, text):
        if kind in result: result[kind] += 1
        print(f"{kind:<6}{text}")

    def read(name, needed=True):
        p = folder / name
        if p.is_file(): return p.read_text(encoding="utf-8-sig")
        if needed: say("STOP", f"{name} is missing")
        return ""

    post, script_file, facts, consent = read("post.txt"), read("script.md"), read("facts.md"), read("permission.md")
    own = post.replace("--- comments ---", " ")
    m = re.search(r"^## Script\s*$(.*?)(?=^## |\Z)", script_file, re.S | re.M); script = " ".join((m.group(1) if m else "").split())
    if script_file and not script: say("STOP", 'script.md has no text under the heading "## Script"')

    yes, covers = re.search(r"^permission:\s*yes\b", consent, re.I | re.M), re.search(r"^covers:[ \t]*(\S.*)$", consent, re.I | re.M)
    if consent: say("OK" if yes and covers else "STOP", f"the author said yes to: {covers.group(1).strip()}" if yes and covers else 'permission.md needs the lines "permission: yes" and "covers: ...". Ask first, build later')

    quotes = re.findall(r'["\u201c]([^"\u201c\u201d]+)["\u201d]', script); wrong = [q for q in quotes if not said_in(q, own)]
    for q in wrong: say("STOP", f"not word for word in the post: \"{q}\"")
    if script and not quotes: say("LOOK", "the script has no sentence of the author. Their own words are the best opening")
    elif quotes and not wrong: say("OK", f"{len(quotes)} quotes, all word for word")

    lines = [l.strip()[1:].strip() for l in facts.splitlines() if l.strip().startswith("-")]; sourced = [l for l in lines if "|" in l and l.split("|", 1)[1].strip()]
    for l in lines:
        if l not in sourced: say("STOP", f"fact without a source: {l}")
    known = numbers(own) | numbers(" . ".join(l.split("|", 1)[0] for l in sourced)); free = sorted(numbers(script) - known)
    for n in free: say("STOP", f"the script says {n:g}, but neither the post nor facts.md does")
    if script and not free: say("OK", f"every number has a source: {', '.join(f'{n:g}' for n in sorted(numbers(script))) or 'none in the script'}")

    private = [l.strip() for l in read("private.txt").splitlines() if l.strip() and not l.startswith("#")]; seen = {"script.md": script_file}
    for name in ("post.json", "words.json", "story.js", "storyboard.md"):
        if (folder / name).is_file(): seen[name] = (folder / name).read_text(encoding="utf-8-sig")
    leaks = [(p, n) for p in private for n, text in seen.items() if f" {bare(p)} " in f" {bare(text)} "]
    for p, n in leaks: say("STOP", f"a private word stands in {n}, line {next((i for i, l in enumerate(private, 1) if l == p), 0)} of private.txt")
    if private and not leaks: say("OK", f"none of the {len(private)} private words in {', '.join(seen)}")
    if (folder / "private.txt").is_file() and not private: say("LOOK", "private.txt is empty. Write down the name, the user name and the company of the author")

    if "post.json" in seen:
        card = json.loads(seen["post.json"]); bad = [f for f in ("title", "text") if card.get(f) and not all(said_in(b, own) for b in card[f].split("\n"))]
        say("STOP" if bad else "OK", f"the card shows words that are not in the post: {', '.join(bad)}" if bad else "the card shows only words of the post")

    sentences = re.split(r"(?<=[.!?])\s+|(?<=[.!?][\"\u201d])\s+", script)
    for s in sentences:
        if re.search(PROMISE, s, re.I) and '"' not in s and "\u201c" not in s: say("STOP", f"this sounds like a promise to the viewer: {s}")
    money = [s for s in sentences if re.search(MONEY, s, re.I)]
    for s in money: say("LOOK", f"money: {s}  Platforms limit income claims. The story often works without the amount")
    if script and not money: say("OK", "no amounts of money")

    print(f"\n{result['STOP']} to stop, {result['LOOK']} to look at." if any(result.values()) else "\nNothing found. Now read the script and the post once more, side by side.")
    return 1 if result["STOP"] else 0


if __name__ == "__main__":
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_dir(): sys.exit(__doc__)
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(Path(sys.argv[1])))
