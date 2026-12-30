import json
import re
from datetime import datetime, timezone
from typing import Dict, Any, Optional

SEVERITY_PATTERNS = {
    "CRITICAL": re.compile(r"\b(CRITICAL|FATAL|PANIC|OUTAGE)\b", re.IGNORECASE),
    "HIGH": re.compile(r"\b(ERROR|FAIL|FAILED|EXCEPTION|TIMEOUT)\b", re.IGNORECASE),
    "MEDIUM": re.compile(r"\b(WARN|WARNING|RETRY|DEGRADED)\b", re.IGNORECASE),
    "LOW": re.compile(r"\b(INFO|DEBUG)\b", re.IGNORECASE),
}

def classify_severity(message: str) -> str:
    """Assign a normalized severity level based on log message keywords."""
    for level, pattern in SEVERITY_PATTERNS.items():
        if pattern.search(message):
            return level
    return "UNKNOWN"

def enrich_log_event(raw_log: str, component: str = "generic-node") -> Dict[str, Any]:
    """Parse a raw log line and return a structured, enriched alarm dictionary."""
    severity = classify_severity(raw_log)
    needs_rca = severity in {"CRITICAL", "HIGH"}

    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "component": component,
        "severity": severity,
        "raw_message": raw_log.strip(),
        "requires_rca": needs_rca,
        "rca_prompt_hint": (
            f"Analyze root cause for {component} alarm: {raw_log.strip()}"
            if needs_rca
            else None
        ),
    }

def process_batch(logs: list[str], component: str = "5g-core-node") -> list[Dict[str, Any]]:
    """Process a batch of raw log lines into enriched JSON-serializable events."""
    return [enrich_log_event(line, component=component) for line in logs if line.strip()]

if __name__ == "__main__":
    sample_logs = [
        "INFO Heartbeat received from node-01",
        "WARN High memory usage detected (84%)",
        "ERROR Connection timeout while reaching upstream service",
        "CRITICAL Service outage detected on interface eth0",
    ]
    enriched = process_batch(sample_logs, component="telemetry-gateway")
    print(json.dumps(enriched, indent=2))
