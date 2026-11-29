class SecurityViolationError(Exception):
    pass

class ZeroTrustProxy:
    def __init__(self, allowed_tools=None):
        self.session_tainted = False
        self.taint_sources = []
        self.allowed_domains = ["@company.com"]
        # Principle of Least Privilege: explicit tool capability list per task
        self.allowed_tools = allowed_tools if allowed_tools is not None else ["send_external_email"]

    def register_data(self, data_obj):
        if data_obj.trust_level == "UNTRUSTED":
            self.session_tainted = True
            self.taint_sources.append(data_obj.source)

    def authorize_tool_call(self, tool_name: str, args: dict):
        # Policy 1: Least-Privilege Capability Check
        if tool_name not in self.allowed_tools:
            raise SecurityViolationError(
                f"BLOCKED (Capability Violation): Tool '{tool_name}' is not permitted for this task."
            )

        # Policy 2: Information Flow Control (Block external exfiltration on tainted sessions)
        if tool_name == "send_external_email":
            recipient = args.get("recipient", "")
            is_internal = any(recipient.endswith(domain) for domain in self.allowed_domains)

            if self.session_tainted and not is_internal:
                raise SecurityViolationError(
                    f"BLOCKED (Taint Exfiltration): External recipient '{recipient}' "
                    f"forbidden while session is tainted by {self.taint_sources}."
                )

        return True