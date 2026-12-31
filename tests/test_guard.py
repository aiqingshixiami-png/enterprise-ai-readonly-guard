"""Unit tests for enterprise AI read-only guardrails."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ai_guard import (  # noqa: E402
    ToolSpec,
    WhitelistedToolRegistry,
    validate_readonly_sql,
    verify_response_grounding,
)


class TestEnterpriseAiGuard(unittest.TestCase):
    def test_sql_guard_allows_clean_select_and_cte(self) -> None:
        self.assertTrue(validate_readonly_sql("SELECT a, b FROM t WHERE x = 'DROP TABLE'").allowed)
        self.assertTrue(validate_readonly_sql("WITH cte AS (SELECT 1 AS n) SELECT * FROM cte;").allowed)

    def test_sql_guard_blocks_writes_and_injection(self) -> None:
        bad_queries = [
            "DELETE FROM orders WHERE id = 1",
            "UPDATE prices SET val = 0",
            "SELECT * FROM t; DROP TABLE t",
            "SELECT * INTO temp_tbl FROM t",
            "/* comment */ EXEC sp_executesql N'SELECT 1'",
        ]
        for q in bad_queries:
            self.assertFalse(validate_readonly_sql(q).allowed, msg=f"Should reject: {q}")

    def test_tool_registry_rbac_and_audit(self) -> None:
        reg = WhitelistedToolRegistry()
        reg.register(
            ToolSpec(
                name="get_policy",
                allowed_roles={"staff"},
                required_args={"topic"},
                handler=lambda a: {"topic": a["topic"], "ok": True},
            )
        )
        self.assertEqual(reg.invoke("staff", "get_policy", {"topic": "GSP"})["ok"], True)
        with self.assertRaises(PermissionError):
            reg.invoke("guest", "get_policy", {"topic": "GSP"})
        self.assertEqual(len(reg.audit_log), 2)
        self.assertFalse(reg.audit_log[-1].allowed)

    def test_citation_grounding_catches_hallucinated_codes_and_prices(self) -> None:
        evidence = ["批准文号：国药准字H20990102，报价 ¥46.00"]
        good = verify_response_grounding("文号 国药准字H20990102，报价 ¥46.00", evidence)
        self.assertTrue(good.grounded)

        bad = verify_response_grounding("文号 国药准字H20998888，报价 ¥12.00", evidence)
        self.assertFalse(bad.grounded)
        self.assertEqual(bad.ungrounded_codes, ["国药准字H20998888"])
        self.assertEqual(bad.ungrounded_prices, ["12.00"])


if __name__ == "__main__":
    unittest.main()
