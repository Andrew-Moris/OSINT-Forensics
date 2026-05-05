# core/archivers.py

ARCHIVE_CONFIG = {
    "Wayback_API": {
        "url": "https://archive.org/wayback/available?url={}",
        "action": "discovery",
        "strength": "Identifies historical snapshots for deleted data."
    },
    "Wayback_Save": {
        "url": "https://web.archive.org/save/{}",
        "action": "preservation",
        "strength": "Freezes current evidence for legal chain of custody."
    },
    "ArchivePh_View": {
        "url": "https://archive.ph/{}",
        "action": "fallback",
        "strength": "High-quality visual rendering if Wayback is blocked."
    },
    "CachedView": {
        "url": "https://cachedview.com/en/?url={}",
        "action": "retrieval",
        "strength": "Recovers very recently deleted content via search caches."
    }
}

ARCHIVE_RULES = {
    "RULE_1": "IF platform_status == 'Found' THEN execute 'Wayback_Save'",
    "RULE_2": "IF profile_metadata == 'Missing' THEN execute 'Wayback_API'",
    "RULE_3": "IF wayback_status == '403/Blocked' THEN execute 'ArchivePh_View'",
    "RULE_4": "IF target_type == 'URL' THEN execute 'CachedView' for quick delta check"
}