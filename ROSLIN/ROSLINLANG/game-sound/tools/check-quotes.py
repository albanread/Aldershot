# SPDX-License-Identifier: MIT OR Apache-2.0
"""Check that the code quoted in this book is still in ROSLIN's source.

    python3 -I ROSLINLANG/game-sound/tools/check-quotes.py

A quotation is a code block after a line "From `FILE`:". Its text must be in
FILE, the same but for spaces and new lines. A comment that ends a long line
may stand before it instead. A line of only "..." divides a
block into pieces, each looked for by itself. FILE starts from src/ROSLIN, or
from src/A7232ToolChain if it starts with "rosgd/". The pieces of blast.py in
making/03-six-steps.md must together be the whole program."""
import pathlib
import re
import sys

BOOK = pathlib.Path(__file__).resolve().parent.parent
ROSLIN = BOOK.parent.parent
bad = count = 0


def squeeze(s):
    return " ".join(s.split())


def moved(piece, source):
    """Whether the piece is in the source with each comment line put back at the end of the next statement."""
    rest = "".join(line for line in piece.splitlines(True) if not re.fullmatch(r"\s*/\*.*\*/\s*", line))
    notes = [squeeze(line) for line in piece.splitlines() if re.fullmatch(r"\s*/\*.*\*/\s*", line)]
    bare = re.sub(r"/\*.*?\*/", "", source, flags=re.S)
    return bool(notes) and squeeze(re.sub(r"/\*.*?\*/", "", rest)) in squeeze(bare) and all(n in squeeze(source) for n in notes)


for page in sorted(BOOK.rglob("*.md")):
    text = page.read_text()
    if text.count("From `") != len(re.findall(r"^From `[^`]+`:\n\n```\w+\n", text, re.M)):
        print(f"{page.name}: a From line has no code block"), sys.exit(1)
    for name, code in re.findall(r"^From `([^`]+)`:\n\n```\w+\n(.*?)^```", text, re.M | re.S):
        path = (ROSLIN.parent / "A7232ToolChain" if name.startswith("rosgd/") else ROSLIN) / name
        source = path.read_bytes().replace(b"\r\n", b"\n").replace(b"\r", b"\n").decode("utf-8", "replace")
        for piece in re.split(r"^\.\.\.\n", code, flags=re.M):
            count += 1
            if squeeze(piece) not in squeeze(source) and not moved(piece, source):
                bad += 1
                print(f"{page.relative_to(BOOK)}: not in {name}:\n{piece}")
program = (BOOK / "examples/blast.py").read_text()
steps = "".join(re.findall(r"^```python\n(.*?)^```", (BOOK / "making/03-six-steps.md").read_text(), re.M | re.S))
if re.sub(r"\n+", "\n", steps) != re.sub(r"\n+", "\n", program):
    bad += 1
    print("making/03-six-steps.md does not hold the whole of blast.py")
print(f"{count} quotations, {bad} wrong")
sys.exit(bad != 0)
