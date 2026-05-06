# core/archiving.py

ARCHIVE_SERVICES = {
    "Wayback_List": "https://web.archive.org/web/*/{}",
    "Wayback_Latest": "https://web.archive.org/web/{}",
    "Wayback_API": "https://archive.org/wayback/available?url={}",
    "ArchivePh_View": "https://archive.ph/{}",
    "CachedView": "https://cachedview.com/en/?url={}",
    "Google_Cache": "https://www.google.com/search?q=cache:{}",
}

def generate_archive_links(target_url):
    """Generates all forensic links for a specific profile URL."""
    return {service: pattern.format(target_url) for service, pattern in ARCHIVE_SERVICES.items()}