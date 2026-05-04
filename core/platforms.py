# core/platforms.py

PLATFORM_CONFIG = {
    "Facebook": {"url": "https://www.facebook.com/{}", "format": "none"},
    "Instagram": {"url": "https://www.instagram.com/{}/", "format": "none"},
    "X": {"url": "https://x.com/{}", "format": "none"},
    "Threads": {"url": "https://www.threads.net/@{}", "format": "none"},
    "TikTok": {"url": "https://www.tiktok.com/@{}", "format": "none"},
    "BeReal": {"url": "https://bere.al/{}", "format": "lowercase"},
    "YouTube": {"url": "https://www.youtube.com/@{}", "format": "none"},
    "Twitch": {"url": "https://www.twitch.tv/{}", "format": "none"},
    "Kick": {"url": "https://kick.com/{}", "format": "none"},
    "Dailymotion": {"url": "https://www.dailymotion.com/user/{}", "format": "none"},
    "Telegram": {"url": "https://t.me/{}", "format": "none"},
    "Reddit": {"url": "https://www.reddit.com/user/{}/", "format": "none"},
    "Forbes": {"url": "https://www.forbes.com/profile/{}/", "format": "hyphen"},
    "GitHub": {"url": "https://github.com/{}", "format": "none"},
    "GitLab": {"url": "https://gitlab.com/{}", "format": "none"},
    "Steam": {"url": "https://steamcommunity.com/id/{}/", "format": "none"},
    "LinkedIn": {"url": "https://www.linkedin.com/in/{}/", "format": "hyphen"},
    "Snapchat": {"url": "https://www.snapchat.com/add/{}", "format": "none"},
    "PSNProfiles": {"url": "https://psnprofiles.com/{}", "format": "none"},
    "Kaggle": {"url": "https://www.kaggle.com/{}", "format": "none"},
    "CodePen": {"url": "https://codepen.io/{}", "format": "none"},
    "Pinterest": {"url": "https://www.pinterest.com/{}", "format": "none"},
    "Flickr": {"url": "https://www.flickr.com/people/{}", "format": "none"},
    "Behance": {"url": "https://www.behance.net/{}", "format": "none"},
    "Dribbble": {"url": "https://dribbble.com/{}", "format": "none"},
    "SoundCloud": {"url": "https://soundcloud.com/{}", "format": "none"},
    "Mixcloud": {"url": "https://www.mixcloud.com/user/{}", "format": "none"},
    "Letterboxd": {"url": "https://letterboxd.com/{}/", "format": "none"},
    "500px": {"url": "https://500px.com/p/{}", "format": "none"},
    "DeviantArt": {"url": "https://www.deviantart.com/{}", "format": "none"},
    "ProductHunt": {"url": "https://www.producthunt.com/@{}", "format": "none"},
    "Mastodon": {"url": "https://mastodon.social/@{}", "format": "none"},
    "Medium": {"url": "https://medium.com/@{}", "format": "none"},
    "Tumblr": {"url": "https://www.tumblr.com/{}", "format": "none"},
    "ReverbNation": {"url": "https://www.reverbnation.com/{}", "format": "none"},
    "Xbox": {"url": "https://www.xbox.com/en-US/play/user/{}", "format": "none"},
    "Audiomack": {"url": "https://audiomack.com/{}", "format": "none"},
    "BandLab": {"url": "https://www.bandlab.com/{}", "format": "none"},
    "LastFM": {"url": "https://www.last.fm/user/{}", "format": "none"},
    "Couchsurfing": {"url": "https://www.couchsurfing.com/people/{}", "format": "none"},
    "Academia": {"url": "https://independent.academia.edu/{}", "format": "none"},
    "ArchiveOfOurOwn": {"url": "https://archiveofourown.org/users/{}", "format": "none"},
    "Rumble": {"url": "https://rumble.com/c/{}", "format": "none"},
    "TruthSocial": {"url": "https://truthsocial.com/@{}", "format": "none"},
    "Plurk": {"url": "https://www.plurk.com/{}", "format": "none"},
    "ArtStation": {"url": "https://www.artstation.com/{}", "format": "none"},
    "VK": {"url": "https://vk.com/{}", "format": "none"},
    "Substack": {"url": "https://substack.com/@{}", "format": "none"},
    "Quora": {"url": "https://www.quora.com/topic/{}", "format": "none"},
    "Odysee": {"url": "https://odysee.com/@{}", "format": "none"},
    "BitChute": {"url": "https://www.bitchute.com/channel/{}", "format": "none"},
    "DevTo": {"url": "https://dev.to/{}", "format": "none"},
    "Hashnode": {"url": "https://hashnode.com/@{}", "format": "none"},
    "Spotify": {"url": "https://open.spotify.com/user/{}", "format": "none"},
    "Bandcamp": {"url": "https://bandcamp.com/{}", "format": "none"},
    "Mixlr": {"url": "https://mixlr.com/{}", "format": "none"},
    "HearThis": {"url": "https://hearthis.at/{}/", "format": "none"},
    "Smule": {"url": "https://www.smule.com/{}", "format": "none"},
    "Freesound": {"url": "https://www.freesound.org/people/{}/", "format": "none"},
    "Vimeo": {"url": "https://vimeo.com/{}", "format": "none"},
}

def restyle_username(name, style):
    """Restyles a human name into a platform-specific username."""
    if style == "lowercase":
        return name.replace(" ", "").lower()
    elif style == "hyphen":
        return name.replace(" ", "-").lower()
    elif style == "underscore":
        return name.replace(" ", "_").lower()
    return name.replace(" ", "") # Default: remove spaces