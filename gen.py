"""Pre-renders every reachable tic-tac-toe position into one Markdown file.

There is no server and no GitHub Action. Each empty cell is a link to the
anchor holding the position that follows, so the whole game is just anchors
inside a single README. The visitor plays X; O replies with minimax, so O
never loses.

Standard library only.
"""
from functools import lru_cache

WIN = [(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]
X, O, E = "X", "O", "."

def winner(b):
    for a, c, d in WIN:
        if b[a] != E and b[a] == b[c] == b[d]:
            return b[a]
    return None

def full(b):
    return E not in b

def put(b, i, p):
    return b[:i] + p + b[i+1:]

@lru_cache(maxsize=None)
def score(b, turn):
    """Minimax from O's point of view: +1 O wins, -1 X wins, 0 draw."""
    w = winner(b)
    if w == O: return 1
    if w == X: return -1
    if full(b): return 0
    moves = [score(put(b, i, turn), X if turn == O else O)
             for i in range(9) if b[i] == E]
    return max(moves) if turn == O else min(moves)

def best_o(b):
    """O's reply: maximise, breaking ties toward the lowest index for determinism."""
    return max((i for i in range(9) if b[i] == E),
               key=lambda i: (score(put(b, i, O), X), -i))

# Walk every position where it is X's turn, under optimal O play.
states, order = set(), []
def walk(b):
    if b in states: return
    states.add(b); order.append(b)
    if winner(b) or full(b): return
    for i in range(9):
        if b[i] != E: continue
        nb = put(b, i, X)                      # the visitor moves
        if not winner(nb) and not full(nb):
            nb = put(nb, best_o(nb), O)        # O replies at once
        walk(nb)

walk(E * 9)

def anchor(b):
    return "s" + b.replace(".", "_")

CELL = {X: "❌", O: "⭕"}

def render(b):
    """One position: a 3x3 grid where empty cells are links to the next state.

    A finished board is drawn without links. Rendering them would point at
    positions that can never be reached, because the game stopped here.
    """
    over = bool(winner(b)) or full(b)
    rows = []
    for r in range(3):
        cells = []
        for c in range(3):
            i = r * 3 + c
            if b[i] != E:
                cells.append(CELL[b[i]])
            elif over:
                cells.append("⬜")
            else:
                nb = put(b, i, X)
                if not winner(nb) and not full(nb):
                    nb = put(nb, best_o(nb), O)
                cells.append(f"[⬜](#{anchor(nb)})")
        rows.append(" | ".join(cells))
    return "\n".join(f"| {r} |" for r in rows)

out = ["""# Tic-tac-toe, with no server and no Actions

You are ❌. Click an empty square. There is no backend, no workflow and no
database — every reachable position is pre-rendered into this file, and each
square is a link to the anchor holding the position that follows.

⭕ plays minimax, so it will never lose. A draw is the best result available
to you. That is not a bug; it is what the game is.

[**Start a new game**](#s_________)

---
"""]

for b in order:
    w = winner(b)
    head = "**You win.**" if w == X else "**⭕ wins.**" if w == O else \
           "**A draw**, which is the best anyone gets against perfect play." if full(b) else "Your move."
    out.append(f'<a name="{anchor(b)}"></a>\n\n{head}\n\n{render(b)}\n')
    if w or full(b):
        out.append("[Play again](#s_________)\n")
    out.append("---\n")

out.append(f"\n<sub>{len(order)} positions, generated once. "
           "Idea from <a href='https://github.com/kylepls'>kylepls</a>.</sub>\n")

open("README.md", "w").write("\n".join(out))
print(f"positions: {len(order)}  bytes: {len(open('README.md').read()):,}")
