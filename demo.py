"""Runnable CLI demonstration for enterprise-ai-readonly-guard."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from ai_guard import (  # noqa: E402
    ToolSpec,
    WhitelistedToolRegistry,
    validate_readonly_sql,
    verify_response_grounding,
)


def main() -> None:
    print("=== 1. Layer 1: SQL Read-Only Isolation Guard ===")
    queries = [
        "SELECT sku_id, quote_price FROM demo_catalog WHERE sku_id = 'DEMO-002'",
        "SELECT * FROM demo_catalog; DROP TABLE demo_catalog;--",
        "UPDATE demo_catalog SET quote_price = 1.0 WHERE sku_id = 'DEMO-002'",
    ]
    for q in queries:
        res = validate_readonly_sql(q)
        print(f"allowed={str(res.allowed):<5} | {res.reason:<48} | {q[:52]}")

    print("\n=== 2. Layer 2: Role-Scoped Whitelisted Tool Registry ===")
    reg = WhitelistedToolRegistry()
    reg.register(
        ToolSpec(
            name="lookup_demo_quote",
            allowed_roles={"sales_clerk", "ops_manager"},
            required_args={"sku_id"},
            handler=lambda a: {
                "sku_id": a["sku_id"],
                "approval_no": "国药准字H20990102",
                "quote_price": "¥46.00",
            },
        )
    )
    ok_res = reg.invoke("sales_clerk", "lookup_demo_quote", {"sku_id": "DEMO-002"})
    print("sales_clerk call ->", ok_res)
    try:
        reg.invoke("external_guest", "lookup_demo_quote", {"sku_id": "DEMO-002"})
    except PermissionError as exc:
        print("external_guest call -> BLOCKED:", exc)

    print("\n=== 3. Layer 3: Anti-Hallucination Citation Grounding ===")
    evidence = ["SKU=DEMO-002 | 批准文号=国药准字H20990102 | 参考报价=¥46.00"]
    good_draft = "核实结果：该示范品种批准文号为 国药准字H20990102，当前参考报价 ¥46.00。"
    bad_draft = "该品种批准文号为 国药准字H20999999，促销价 ¥19.90。"
    print("Good draft ->", verify_response_grounding(good_draft, evidence))
    print("Hallucinated draft ->", verify_response_grounding(bad_draft, evidence))


if __name__ == "__main__":
    main()
