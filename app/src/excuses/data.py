"""The finest excuses in the industry, by category."""

EXCUSES: dict[str, list[str]] = {
    "dns": [
        "It's not DNS. There's no way it's DNS. It was DNS.",
        "The record is correct, it just hasn't propagated to reality yet.",
        "Someone set the TTL to a week 'for performance'.",
    ],
    "deployment": [
        "It passed in staging, and staging is basically production if you squint.",
        "The pipeline is green, so technically this is a feature.",
        "We deployed on Friday at 16:59 to test our incident process.",
        "The rollback worked perfectly. The roll-forward is the problem.",
    ],
    "cloud": [
        "The region is having a moment.",
        "Autoscaling scaled, just in the wrong direction.",
        "That resource was tagged 'temporary' in 2019.",
        "We hit a quota nobody knew existed.",
    ],
    "networking": [
        "The firewall rule exists, it's just facing the other way.",
        "Packets are being dropped for their own safety.",
        "It's an MTU issue. It's always an MTU issue when it isn't DNS.",
    ],
    "monitoring": [
        "The dashboard is green because the exporter is down.",
        "We were alerted. We were alerted 4,000 times. We muted it.",
        "The logs would tell us, but they rotated an hour ago.",
    ],
    "code": [
        "It works on my machine, so we're shipping my machine.",
        "That's not a bug, it's an undocumented SLA.",
        "The cache is fine. The cache is always fine. Please stop asking about the cache.",
    ],
}
