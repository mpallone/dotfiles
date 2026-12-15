---
name: pr-walkthrough
description: >-
  Walk a reader through a pull request, branch, or commit range in
  prerequisite order, one short message at a time. Every explained point gets
  a clickable file link, line numbers, and the complete source snippet
  inline. Use for "walk me through this PR", "help me understand these
  changes", or "what should I read first". For comprehension only: not for
  review verdicts, fixes, or a one-shot summary.
---

# PR walkthrough

Teach the change well enough that the reader can review it. Order by concept:
if understanding C requires A and B, present A and B first. Stay read-only.

## Hard rules

1. **At most 2,000 readable characters per message.** Count only what the
   reader reads. Exclude link markup (IDE citation tags and the URL half of
   Markdown links) and any to-do footer, such as the one `track-to-dos`
   appends. Check every draft with
   `scripts/count_readable.py --width <pane width>` (rule 4) before sending.
   When a step doesn't fit, split it into parts. This applies to detours and
   answers too.
2. **Show step counts.** The first message lists every numbered step. Start
   each later message with `**Step X of N · <title>**`, adding
   `(part a of b)` when a step is split. Keep N stable; if the plan changes,
   say so.
3. **Link every file you mention.**
   - Devin: use IDE citations, `<ref_snippet file="<absolute path>"
     lines="<a>-<b>" />` or `<ref_file file="<absolute path>" />`, pointing at
     a local copy that matches the head revision (see Setup).
   - Codex CLI: use commit-pinned GitHub links,
     `<repo URL>/blob/<head SHA>/<path>#L<a>-L<b>`.
   - Other tools: use commit-pinned web links, unless the tool renders
     clickable local file links.
   If you can't link a file, don't name it; describe it instead.
4. **Print a snippet for everything you explain.** Give the file, the line
   numbers, and the complete source snippet in the chat. Number lines from
   the head revision. Mark added lines `+` and removed lines `-` (removed lines
   have no number); leave unchanged lines unmarked. Generate snippets with
   `scripts/snippet.py` instead of retyping code. Pick tight line ranges
   rather than eliding lines inside a snippet. When a point relies on a
   snippet from an earlier message, name that step.

   **Tag each snippet's code fence with its language** (`go`, `python`,
   `java`, `yaml`, ...) so the chat renders syntax colors. Keep the `NN +` /
   `NN -` line-number and marker prefix that `snippet.py` emits inside the
   fence.

   **Pane width: 120 characters** per code-block line, counting the
   line-number and marker prefix (tabs expand to 4-column stops). Every line
   inside a fence, code or comment, must fit.

   **Explain inside the snippet, above the code it explains.** The chat pane
   is narrow, so never append comments to the end of a code line. Put each
   explanation on its own unnumbered comment line (`//`, `#`, `--` for the
   snippet's language) directly above the line or block it explains,
   indented to match. Wrap longer comments onto more comment lines to fit the
   pane width. Annotate only the lines that matter, and change the source
   only in whitespace, as described below. Use prose after the snippet only
   for points that span lines or snippets: why, behavior changes,
   inferences, and cross-references.

   ```go
        // pin the fetch to the bundle's commit
   22 + 		Version: commit,
        // reject a response for a different commit
   29 + 	if res.Msg.GetVersion() != commit {
   ```

   **Re-break lines wider than the pane width; never let them soft-wrap.**
   Break where a formatter (gofmt, black, prettier) would: after commas in
   argument lists, at `||` and `&&` (on the side the language's formatter
   puts them: line end in Go, line start in Python), or between chained
   calls. Indent continuation lines one level. Only whitespace and line
   breaks may change: keep every token, in order, and never rename, drop, or
   reorder code. The first physical line keeps the head line number and
   marker. Continuation lines get no number but keep the marker column (`+`,
   `-`, or blank for unchanged lines), so added and removed code stay
   distinguishable. You may trim leading indentation to the snippet's
   minimum indent; say so when it matters. After a reformatted snippet, add
   a sentence saying it differs from the file's layout only in whitespace.

   Before, too wide for the pane:

   ```go
   52 + 	if !strings.HasSuffix(sourcePath, ".proto") || path.IsAbs(sourcePath) || path.Clean(sourcePath) != sourcePath || strings.HasPrefix(sourcePath, "../") || strings.ContainsAny(sourcePath, `\:#?`) {
   ```

   After, with indentation trimmed and a break at each `||`:

   ```go
   52 + if !strings.HasSuffix(sourcePath, ".proto") ||
      +     path.IsAbs(sourcePath) ||
      +     path.Clean(sourcePath) != sourcePath ||
      +     strings.HasPrefix(sourcePath, "../") ||
      +     strings.ContainsAny(sourcePath, `\:#?`) {
   ```

5. **Show concrete values for the variables that drive the explanation.**
   Follow one realistic input through the relevant intermediate values and
   result. Use values from tests or fixtures when they illustrate the point.
   Otherwise, use representative values and label them as examples. Keep the
   source text intact. Prefer short comment lines labeled `example` above
   the line, such as `// example: 12 * 3 = 36` above `const total = price * quantity;`.
   Put longer examples just below the snippet and tie them to the relevant
   variables or line numbers.
6. **`N` means next.** Treat `N`, `n`, `next`, and `continue` as "advance one
   message." End every message with `Reply **N** for <what comes next>.`

## Setup, before the first message

- Resolve the change set: a PR URL or number, a branch plus its base, or a
  commit range. Ask when the base is ambiguous.
- For a PR, read its description from the host. Treat a body that is empty
  after trimming whitespace as missing. If the lookup fails, report that
  you couldn't verify whether a description exists.
- Record the base, head, and merge-base SHAs. Use the PR's head commit, not a
  synthetic merge commit.
- Fetch read-only. Never check out, stash, or reset over the user's working
  tree. If the local checkout isn't at the head (a different branch or local
  edits), extract a copy for IDE links and verify a few line numbers in it:
  `git archive <head> <paths> | tar -x -C "${TMPDIR:-/tmp}/pr-<id>/head"`.
- Read the full diff, each changed file at the head, and the unchanged code
  the change relies on: callers, configuration binding, and deployment
  config. Read the commit history too; how a PR evolved often explains
  odd-looking code.
- Separate what the code supports from what is deployed or enabled. Check
  deployment config before saying a system "uses" something, and say so when
  you couldn't check.

## Plan the order

Order ideas by dependency, not files by path:

1. Domain concepts the reader lacks, such as an unfamiliar auth protocol. No
   files are needed. Infer the reader's level from what they say they know,
   and don't re-teach what they already know.
2. Existing behavior the change builds on, shown from unchanged code.
3. The changes, in dependency order: dependencies and build, then data model
   and validation, then the logic that consumes them, then configuration and
   wiring, then tests.
4. What the change does not do: rollout, deployment config, and the
   infrastructure it depends on.
5. Questions worth asking the author. These are for understanding, not
   verdicts.

Every changed file belongs to some step. Purely mechanical edits, such as a
new constructor argument at each call site, can share one message; say that
they are mechanical.

## Opening message

If the PR has no description, open with **Suggested PR description** and
draft one to three sentences from the diff and commit history. State what
changed and why it matters when the evidence supports it. Keep the draft in
the session. Follow it with the numbered walkthrough plan and the usual
`Reply **N** for ...` prompt. The full opening follows the 2,000-character
limit in rule 1.

## Each message

- Header with the step count.
- Each snippet with its link and line numbers, in a language-tagged fence
  fitted to the pane width, with plain-language explanations as comment
  lines above the lines they explain (rule 4), plus brief prose only for
  cross-line points.
- Explain why when the code, tests, or commit history show it, and label
  inferences as inferences.
- `Reply **N** for ...`, then the to-do footer if one is active.

## Detours

Answer questions under the same size, link, and snippet rules, then resume at
the same checkpoint. When an answer corrects something said earlier, say so
plainly. Research that would take a while can go to a background sub-agent
while the walkthrough continues. When the reader ends early, stop without a
recap unless they ask for one.

## Don't

- Approve, reject, score, or post review comments.
- Modify the repository under review.
- Guess paths, line numbers, versions, or deployed state. Verify them.

## Scripts

- `scripts/snippet.py --repo <path> --base <merge-base> --head <head> <file>
  <a-b> [<a-b> ...]` prints numbered, `+`/`-`-marked lines for each range,
  separated by `~~~`.
- `scripts/count_readable.py [--width <pane width>] [draft.md]` prints the
  readable character count and exits 1 when it's over 2,000. With `--width`,
  it also lists each line inside a code fence wider than the pane width and
  exits 2 when there are any (and the count is within the limit).
