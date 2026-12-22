"""Simple line icons (24x24 viewBox, stroke only). icon("jd", 44) -> inline <svg>."""
from __future__ import annotations

from .brand import TEAL_L

ICON = {
    "oma": '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
    "strategy": '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="4"/><circle cx="12" cy="12" r=".6"/>',
    "jd": '<path d="M7 3h7l5 5v13H7z"/><path d="M14 3v5h5M10 13h6M10 17h6"/>',
    "recruiter": '<circle cx="12" cy="8" r="4"/><path d="M4 21c1.5-4 4.5-6 8-6s6.5 2 8 6"/>',
    "lifecycle": '<path d="M20 12a8 8 0 1 1-2.3-5.7"/><path d="M20 4v5h-5"/>',
    "performance": '<path d="M3 17l6-6 4 4 8-8"/><path d="M15 7h6v6"/>',
    "tna": '<path d="M4 5h7a3 3 0 0 1 3 3v12a2.5 2.5 0 0 0-2.5-2.5H4zM20 5h-6"/><path d="M20 5v12.5h-6"/>',
    "payroll": '<rect x="3" y="6" width="18" height="13" rx="2"/><path d="M3 10h18M7 15h4"/>',
    "check": '<path d="M5 12.5l4.2 4.2L19 7"/>',
    "bell": '<path d="M6 16V11a6 6 0 0 1 12 0v5l2 2H4z"/><path d="M10 21h4"/>',
    "door": '<path d="M4 21h16M6 21V4h9v17"/><path d="M15 12h5m-2-2 2 2-2 2"/>',
    "coins": '<ellipse cx="12" cy="7" rx="7" ry="3"/><path d="M5 7v5c0 1.7 3.1 3 7 3s7-1.3 7-3V7M5 12v5c0 1.7 3.1 3 7 3s7-1.3 7-3v-5"/>',
    "vacancy": '<rect x="4" y="7" width="16" height="12" rx="2"/><path d="M9 7V5h6v2M12 11v4M10 13h4"/>',
    "power": '<path d="M12 3v8"/><path d="M6.3 7.5a8 8 0 1 0 11.4 0"/>',
}


def icon(name: str, size: int = 44, stroke: float = 2.2, color: str = TEAL_L) -> str:
    return (f'<svg viewBox="0 0 24 24" width="{size}" height="{size}" fill="none" stroke="{color}" stroke-width="{stroke}" '
            f'stroke-linecap="round" stroke-linejoin="round">{ICON[name]}</svg>')


# the 8 Gattai agents (label, icon)
AGENTS = [("OMA", "oma"), ("AI Strategy", "strategy"), ("Job Description", "jd"), ("AI Recruiter", "recruiter"),
          ("Employee Lifecycle", "lifecycle"), ("Performance", "performance"), ("TNA", "tna"), ("Payroll", "payroll")]
