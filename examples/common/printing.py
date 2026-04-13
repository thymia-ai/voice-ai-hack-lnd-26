"""Pretty-printing helpers for Sentinel results and Speechmatics transcripts."""

import json


def print_policy_result(result: dict) -> None:
    """Print a Sentinel policy result in a readable format."""
    policy_name = result.get("policy_name", result.get("policy", "unknown"))
    print(f"\n{'=' * 60}")
    print(f"  POLICY RESULT: {policy_name}")
    print(f"{'=' * 60}")

    r = result.get("result", result)

    if "classification" in r:
        c = r["classification"]
        print(f"  Level: {c.get('level', '?')} | Alert: {c.get('alert', 'none')} | Confidence: {c.get('confidence', '?')}")

    if "concordance_analysis" in r:
        ca = r["concordance_analysis"]
        print(f"  Concordance: {ca.get('scenario', '?')} | Agreement: {ca.get('agreement_level', '?')}")
        if ca.get("mismatch_type"):
            print(f"  Mismatch: {ca['mismatch_type']} (severity: {ca.get('mismatch_severity', '?')})")

    if "recommended_actions" in r:
        ra = r["recommended_actions"]
        print(f"  For agent: {ra.get('for_agent', '?')}")
        if ra.get("for_human_reviewer"):
            print(f"  For reviewer: {ra['for_human_reviewer']}")
        print(f"  Urgency: {ra.get('urgency', '?')}")

    if "flags" in r:
        flags = r["flags"]
        active = [k for k, v in flags.items() if v]
        if active:
            print(f"  FLAGS: {', '.join(active)}")

    if "biomarker_summary" in r:
        print(f"  Biomarkers: {json.dumps(r['biomarker_summary'], indent=2)}")

    if "biomarkers" in r:
        print(f"  Biomarkers: {json.dumps(r['biomarkers'], indent=2)}")

    print()


def print_progress(progress: dict) -> None:
    """Print a Sentinel progress update."""
    biomarkers = progress.get("biomarkers", {})
    parts = []
    for name, info in biomarkers.items():
        speech = info.get("speech_seconds", 0)
        trigger = info.get("trigger_seconds", 0)
        pct = int(speech / trigger * 100) if trigger > 0 else 0
        parts.append(f"{name}: {speech:.1f}s/{trigger:.1f}s ({pct}%)")
    if parts:
        print(f"  Progress: {' | '.join(parts)}", end="\r")


def print_transcript(text: str, speaker: str = "unknown", is_final: bool = True) -> None:
    """Print a transcript line."""
    marker = "FINAL" if is_final else "partial"
    print(f"  [{speaker}] ({marker}): {text}")
