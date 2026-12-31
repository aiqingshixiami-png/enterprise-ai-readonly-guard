"""Anti-hallucination grounding validator for regulated codes and price quotes."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import List, Sequence

# Patterns for high-risk factual tokens in healthcare/commercial replies:
# 1) Chinese drug approval numbers (e.g., 国药准字H20990101)
# 2) Medical insurance uniform codes (e.g., X01AA01001A001010100101 -> 15+ alphanum code)
# 3) Explicit currency prices (e.g., ¥46.00 or ￥18.20)
_CODE_PATTERN = re.compile(r"(?:国药准字[A-Z]\d{8}|[A-Z]{1,3}\d{2}[A-Z0-9]{10,24})")
_PRICE_PATTERN = re.compile(r"[¥￥]\s*(\d+(?:\.\d{1,2})?)")


@dataclass(frozen=True)
class GroundingReport:
    grounded: bool
    ungrounded_codes: List[str]
    ungrounded_prices: List[str]


def verify_response_grounding(draft_text: str, evidence_chunks: Sequence[str]) -> GroundingReport:
    """Verify every regulatory code and currency price in draft_text exists in evidence_chunks."""
    corpus = "\n".join(evidence_chunks)
    corpus_prices = set(_PRICE_PATTERN.findall(corpus))

    cited_codes = sorted(set(_CODE_PATTERN.findall(draft_text)))
    cited_prices = sorted(set(_PRICE_PATTERN.findall(draft_text)))

    bad_codes = [c for c in cited_codes if c not in corpus]
    bad_prices = [p for p in cited_prices if p not in corpus_prices]

    return GroundingReport(
        grounded=(not bad_codes and not bad_prices),
        ungrounded_codes=bad_codes,
        ungrounded_prices=bad_prices,
    )
