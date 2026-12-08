"""One-Shot TypeScript Prompt Formula — entry picker.

Goal: a reusable prompt formula (<=1000 chars incl. newline) that
makes an AI coding agent ship a clean TypeScript app in one shot.
Scored on concrete constraints (strict, Result<T,E>, zod), a
test-first verification loop with pasted proof (tsc/eslint/vitest),
reusability via {APP}/{STACK}/{FEATURES}/{MODE} placeholders, and
a fix-the-cause rule when gates fail.
"""

import os

LIMIT = 1000

CANDIDATES = [
    "Write a TypeScript app with clean code, good types and tests. Make sure it works before you finish.",
    "Build {APP} in TypeScript ({STACK}). Non-negotiables: strict:true; no any, as casts or @ts-ignore; model failures as Result<T,E>, never throw across module boundaries; validate every external input with zod at the edge; small pure functions, side effects only in adapters. Work test-first: for each feature in {FEATURES}, write the failing Vitest test, then implement until green. Add no dependency without one line of justification. Done means proof, pasted in your reply: tsc --noEmit clean, eslint clean, vitest run all green, plus a 5-line summary of files changed and risks left. If a requirement is ambiguous, choose the safer default, state it, and continue; do not ask. If any gate fails, fix the cause, never the test, and rerun all three gates.",
    "You are a senior TypeScript engineer. Use strict mode, handle errors explicitly, write unit tests, and verify the build passes before declaring the app shipped.",
    "Build {APP} in TypeScript ({STACK}). Non-negotiables: strict:true; no any, as casts or @ts-ignore; model failures as Result<T,E>, never throw across module boundaries; validate every external input with zod at the edge; small pure functions, side effects only in adapters; files under 200 lines, named by domain. Work test-first: for each feature in {FEATURES}, write the failing Vitest test, then implement until green. Add no dependency without one line of justification. Variants: {MODE=api} adds contract tests, {MODE=ui} adds one Playwright smoke test, {MODE=cli} adds a --help snapshot test. Done means proof, pasted in your reply: tsc --noEmit clean, eslint clean, vitest run all green, plus a 5-line summary of files changed and risks left. If a requirement is ambiguous, choose the safer default, state it, and continue; do not ask. If any gate fails, fix the cause, never the test, and rerun all three gates.",
]

SPECIFIC = ["strict:true", "no any", "result<t,e>", "zod", "vitest", "tsc --noemit", "eslint", "{app}", "{features}"]
TRUE = ["proof", "test-first", "safer default", "never the test"]
BAD = ["clean code", "make sure it works"]


def score(text):
    # Constraints + placeholders + pasted proof beat senior-engineer vibes.
    low = text.lower()
    points = 0
    points += 4 * sum(w in low for w in SPECIFIC)
    points += 4 * sum(w in low for w in TRUE)
    points -= 12 * sum(w in low for w in BAD)
    if len(text) + 1 > LIMIT:  # +1 for the trailing newline in entry.txt
        points -= 1000
    points -= abs(len(text) - 880) // 25
    return points


def main():
    best = max(CANDIDATES, key=score)
    assert 1 <= len(best) + 1 <= LIMIT, f"gate: {len(best)} chars over {LIMIT}"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "entry.txt"), "w", encoding="utf-8") as fh:
            fh.write(best + "\n")
    except OSError:
        with open("entry.txt", "w", encoding="utf-8") as fh:
            fh.write(best + "\n")
    print(best)


if __name__ == "__main__":
    main()
