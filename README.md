# enterprise-ai-readonly-guard

**Forward Deployed Engineer (FDE) Blueprint for Production Enterprise AI Assistants**  
**企业级垂类 AI 助手只读数据隔离、受控工具白名单与防幻觉核验护栏骨架**

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-1B6B76.svg)](#quickstart)
[![Zero Dependencies](https://img.shields.io/badge/dependencies-stdlib%20only-0F1E2E.svg)](#quickstart)
[![License: MIT](https://img.shields.io/badge/license-MIT-B68A45.svg)](./LICENSE)

---

## Why This Blueprint Matters · 为什么垂类企业 AI 必须先建护栏

When deploying LLM assistants inside regulated enterprises (such as pharmaceutical distribution, healthcare, or finance), two failure modes kill production adoption immediately:

1. **Unauthorized Data Mutation or Scope Leakage**：An unconstrained agent running arbitrary SQL or calling unguarded tools risks corrupting ERP ledgers or leaking cross-role pricing/customer records.
2. **Confident Numerical & Regulatory Hallucination**：A model that fabricates a national medical insurance code, drug regulatory restriction, or unit price causes direct compliance and financial damage.

This blueprint encodes three production FDE guardrails in pure Python:

- **Layer 1 (`sql_guard.py`)**：Strict single-statement read-only SQL validator that strips comments and string literals before enforcing `SELECT`/`WITH` only and rejecting write/DDL/chaining keywords.
- **Layer 2 (`tool_registry.py`)**：Role-scoped whitelisted tool orchestrator enforcing RBAC, argument validation, and sanitized audit logging.
- **Layer 3 (`citation_policy.py`)**：Anti-hallucination grounding checker verifying that every drug code, regulatory code, or quoted price in an LLM draft appears verbatim in retrieved tool evidence.

```mermaid
flowchart LR
    A[User Prompt + Role Context] --> B[Role-Scoped Tool Registry]
    B --> C[Layer 1: SQL Read-Only Guard]
    C -->|Blocked Write/DDL| X[Deny + Audit Log]
    C -->|Safe Read-Only Query| D[Read-Only Data Source]
    D --> E[Grounded Evidence Bundle]
    E --> F[LLM Draft Answer]
    F --> G[Layer 3: Citation Grounding Validator]
    G -->|Ungrounded Code or Price| Y[Flag Hallucination & Refuse]
    G -->|100% Grounded| Z[Verified Enterprise Answer]
```

---

## Quickstart · 本地一键运行

```bash
# Run interactive-style security & anti-hallucination guardrail demonstration
python demo.py

# Run full unit test suite
python -m unittest discover -s tests -v
```

---

## Project Structure

```text
enterprise-ai-readonly-guard/
├── src/ai_guard/
│   ├── sql_guard.py              # Single-statement read-only SQL validator
│   ├── tool_registry.py          # Role-scoped whitelisted tool dispatcher + audit log
│   └── citation_policy.py        # Anti-hallucination grounding validator for codes/prices
├── tests/
│   └── test_guard.py             # Automated unittest suite
├── demo.py                       # Runnable CLI demo
└── LICENSE
```
