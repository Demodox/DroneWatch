def build_explanation(rule_reason: str, scene_description: str) -> str:
    """Keep the alert grounded in deterministic rules and visible scene evidence."""
    scene = (scene_description or "No additional scene description available.").strip()
    return f"{rule_reason} Visual context: {scene}"
