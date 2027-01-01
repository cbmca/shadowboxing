"""Can looking two guesses deep finish page 1 without the solver? Reports how far it gets."""
import time
from walk1 import CELLS, SHADED, EMPTY, Contradiction, orbit, put, propagate, what_if

state = {}
propagate(state)
start = time.time()


def settle(s):
    while (f := what_if(s)):
        put(s, [f[0]], f[1])
        propagate(s)


settle(state)
progress = True
while progress and time.time() - start < 500:
    progress = False
    for g in [g for g in CELLS if g == min(orbit(g, (16, 16)))]:
        if g in state or time.time() - start > 500:
            continue
        for guess in (SHADED, EMPTY):
            trial = dict(state)
            try:
                put(trial, [g], guess)
                propagate(trial)
                settle(trial)
            except Contradiction:
                put(state, [g], 1 - guess)
                propagate(state)
                settle(state)
                progress = True
                print(f"{time.time() - start:5.0f}s  {len(CELLS) - len(state)} cells open", flush=True)
                break
print("stopped with", len(CELLS) - len(state), "open")
