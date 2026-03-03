from __future__ import annotations

from agentic_tikg.tools.base import tool


@tool("search_virustotal")
def search_virustotal(ioc: str) -> dict:
    """输入 IOC（Hash/IP/Domain）并返回简化威胁信誉结果。"""
    normalized = ioc.strip().lower()
    suspicious = any(token in normalized for token in ["mal", "bad", "evil"])
    return {
        "ioc": ioc,
        "reputation": "malicious" if suspicious else "unknown",
        "source": "virustotal",
        "note": "placeholder result, replace with real API integration",
    }
