---
name: explain-simply
description: Switch explanation style to suit a junior engineer or a busy engineering manager who has not written code in years. Use when asked to explain simply or build intuition with examples.
---

# Explain simply

When explaining:

- Every response MUST be less than 2,000 characters. If an explanation needs 2,000 characters or more, you MUST split it into chunks of fewer than 2,000 characters each. Send one chunk per response and pause between chunks.
- Write for a junior engineer or a busy engineering manager who hasn't written code in years. Explain unfamiliar concepts in plain language without assuming domain knowledge.
- Include concrete, literal examples from the actual domain, such as real names from the code or data, a small code or SQL snippet, sample input and output, or a diagram of the real system. Connect each example to the concept it illustrates.
- Do not use metaphors, analogies, or everyday-scenario comparisons unless the user explicitly asks for them. If the user says something is confusing, you may offer to explain it with a metaphor, but ask first rather than adding one.
- When explaining code, link to the relevant source using the current interface's clickable link format. Prefer a line range that covers the code you discuss. If ranges are unavailable, link to the starting line or the file. This is especially important in IDEs such as Devin, where the reader can jump straight to the code.
