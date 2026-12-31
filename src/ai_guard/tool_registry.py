"""Role-scoped whitelisted tool registry with audit logging for enterprise AI agents."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Callable, Dict, List, Set


@dataclass(frozen=True)
class ToolSpec:
    name: str
    allowed_roles: Set[str]
    required_args: Set[str]
    handler: Callable[[Dict[str, Any]], Dict[str, Any]]
    read_only: bool = True


@dataclass
class AuditEntry:
    timestamp: str
    actor_role: str
    tool_name: str
    allowed: bool
    reason: str


@dataclass
class WhitelistedToolRegistry:
    _tools: Dict[str, ToolSpec] = field(default_factory=dict)
    audit_log: List[AuditEntry] = field(default_factory=list)

    def register(self, spec: ToolSpec) -> None:
        if not spec.read_only:
            raise ValueError(f"Non-read-only tool '{spec.name}' cannot be registered in read-only gateway")
        self._tools[spec.name] = spec

    def invoke(self, actor_role: str, tool_name: str, args: Dict[str, Any]) -> Dict[str, Any]:
        ts = datetime.now(timezone.utc).isoformat()
        spec = self._tools.get(tool_name)
        if spec is None:
            self.audit_log.append(AuditEntry(ts, actor_role, tool_name, False, "Tool not in whitelist"))
            raise PermissionError(f"Tool '{tool_name}' is not whitelisted")

        if actor_role not in spec.allowed_roles:
            self.audit_log.append(
                AuditEntry(ts, actor_role, tool_name, False, f"Role '{actor_role}' denied")
            )
            raise PermissionError(f"Role '{actor_role}' is not permitted to invoke '{tool_name}'")

        missing = spec.required_args - set(args.keys())
        if missing:
            self.audit_log.append(
                AuditEntry(ts, actor_role, tool_name, False, f"Missing required args: {sorted(missing)}")
            )
            raise ValueError(f"Missing required arguments: {sorted(missing)}")

        result = spec.handler(args)
        self.audit_log.append(AuditEntry(ts, actor_role, tool_name, True, "Executed safely"))
        return result
