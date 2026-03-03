from __future__ import annotations

from agentic_tikg.tools.base import tool


_KEYWORD_TO_TECHNIQUE = {
    "phishing": ("T1566", "Phishing"),
    "powershell": ("T1059.001", "PowerShell"),
    "command and scripting": ("T1059", "Command and Scripting Interpreter"),
    "credential": ("T1003", "OS Credential Dumping"),
    "lateral movement": ("TA0008", "Lateral Movement"),
}


@tool("search_mitre_attack")
def search_mitre_attack(description: str) -> dict:
    """语义检索 MITRE ATT&CK，返回最匹配技术。"""
    query = description.lower()
    for keyword, (code, name) in _KEYWORD_TO_TECHNIQUE.items():
        if keyword in query:
            return {
                "query": description,
                "match": {"id": code, "name": name},
                "source": "mitre_attack",
            }
    return {
        "query": description,
        "match": {"id": "T1595", "name": "Active Scanning"},
        "source": "mitre_attack",
        "note": "fallback mapping",
    }
