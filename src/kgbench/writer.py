"""Optional LLM writer: rewrites a template draft into natural prose, then re-verifies it.

The writer model should be stronger than, and not one of, the models being benchmarked.
Documents that still fail verification after the retries keep their template text.
"""
from __future__ import annotations

import anthropic

from .generate import verify

WRITER_MODEL = "claude-opus-5-5"

SYSTEM = """You rewrite fact sheets into short business news articles for an extraction benchmark.

The benchmark depends on exactly which facts are written down and which are left for the \
reader to work out, so the rewrite must preserve the fact sheet's information content precisely:

- Keep every fact in the sheet, attached to the same company or person.
- Add no new facts: no extra numbers, dates, places, job titles, industries or company descriptions.
- Never do the reader's reasoning. If the sheet gives parts, do not write the total. If it gives \
a year and an offset, do not write the resulting year. If it describes what a company or person \
does without naming the industry or job title, do not name it.
- You may reorder, merge sentences, vary the wording and add neutral connective phrasing.
- Keep corrections, former values, predecessors, ranges, rumours and failed or partial deals exactly as \
uncertain or superseded as the sheet has them: do not resolve, drop or sharpen them, and keep a \
partnership or joint venture distinct from an acquisition.
- Keep the unrelated details too (awards, sponsorships, plant sizes and similar); a real article has them.
- Write like a wire-service business report: varied sentence length, natural transitions, no bullet \
points, three to six paragraphs. Refer to people by surname after the first mention.
- Use each company's and person's full name at least once; pronouns are fine after that when \
unambiguous.

Return only the article text, with a headline on the first line."""


def rewrite(doc: dict, client: anthropic.Anthropic | None = None, model: str = WRITER_MODEL,
            retries: int = 2) -> dict:
    client = client or anthropic.Anthropic()
    required = sorted({t for f in doc["facts"] for t in f["tokens"]})
    forbidden = sorted({t for f in doc["facts"] for t in f["forbidden"]})
    prompt = (
        f"<fact_sheet>\n{doc['text']}\n</fact_sheet>\n\n"
        "These strings must appear verbatim, character for character:\n"
        + "\n".join(f"- {t}" for t in required)
        + "\n\nThese strings must not appear anywhere:\n"
        + ("\n".join(f"- {t}" for t in forbidden) or "- (none)")
    )
    feedback = ""
    for _ in range(retries + 1):
        resp = client.beta.messages.create(
            model=model, max_tokens=16000, system=SYSTEM,
            betas=["server-side-fallback-2026-07-01"], fallbacks="default",
            messages=[{"role": "user", "content": prompt + feedback}],
        )
        if resp.stop_reason == "refusal":
            break
        text = "".join(b.text for b in resp.content if b.type == "text").strip()
        problems = verify(text, doc["facts"])
        if not problems:
            return {**doc, "text": text, "writer": resp.model}
        feedback = ("\n\nYour previous attempt broke these constraints; fix them:\n"
                    + "\n".join(f"- {p}" for p in problems))
    return {**doc, "writer": "template_fallback"}
