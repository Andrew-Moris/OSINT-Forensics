# core/platforms.py

PLATFORM_CONFIG = {
    # --- Social & Communication ---
    "Facebook": {"url": "https://www.facebook.com/{}", "format": "none"},
    "Instagram": {"url": "https://www.instagram.com/{}/", "format": "none"},
    "X": {"url": "https://x.com/{}", "format": "none"},
    "Threads": {"url": "https://www.threads.net/@{}", "format": "none"},
    "TikTok": {"url": "https://www.tiktok.com/@{}", "format": "none"},
    "Snapchat": {"url": "https://www.snapchat.com/add/{}", "format": "none"},
    "Telegram": {"url": "https://t.me/{}", "format": "none"},
    "Discord": {"url": "https://discord.com/invite/{}", "format": "none"},
    "Reddit": {"url": "https://www.reddit.com/user/{}/", "format": "none"},
    "VK": {"url": "https://vk.com/{}", "format": "none"},
    "Bluesky": {"url": "https://bsky.app/profile/{}", "format": "none"},
    "Mastodon.social": {"url": "https://mastodon.social/@{}", "format": "none"},
    "Mastodon.xyz": {"url": "https://mastodon.xyz/@{}", "format": "none"},
    "Mstdn.social": {"url": "https://mstdn.social/@{}", "format": "none"},
    "Clubhouse": {"url": "https://www.clubhouse.com/@{}", "format": "none"},
    "BeReal": {"url": "https://bere.al/{}", "format": "lowercase"},
    "Myspace": {"url": "https://myspace.com/{}", "format": "none"},
    "Periscope": {"url": "https://www.pscp.tv/{}", "format": "none"},

    # --- Content & Blogging ---
    "Medium": {"url": "https://medium.com/@{}", "format": "none"},
    "Blogger": {"url": "https://{}.blogspot.com", "format": "none"},
    "WordPress": {"url": "https://{}.wordpress.com", "format": "none"},
    "WordPress.org": {"url": "https://profiles.wordpress.org/{}/", "format": "none"},
    "Substack": {"url": "https://{}.substack.com", "format": "none"},
    "Tumblr": {"url": "https://{}.tumblr.com", "format": "none"},
    "LiveJournal": {"url": "https://{}.livejournal.com", "format": "none"},
    "Ghost": {"url": "https://{}.ghost.io", "format": "none"},
    "Write.as": {"url": "https://write.as/{}", "format": "none"},
    "Teletype": {"url": "https://teletype.in/@{}", "format": "none"},
    "Habr": {"url": "https://habr.com/ru/users/{}/", "format": "none"},
    "Pikabu": {"url": "https://pikabu.ru/@{}", "format": "none"},

    # --- Video & Streaming ---
    "YouTube": {"url": "https://www.youtube.com/@{}", "format": "none"},
    "Twitch": {"url": "https://www.twitch.tv/{}", "format": "none"},
    "Kick": {"url": "https://kick.com/{}", "format": "none"},
    "Vimeo": {"url": "https://vimeo.com/{}", "format": "none"},
    "DailyMotion": {"url": "https://www.dailymotion.com/user/{}", "format": "none"},
    "Odysee": {"url": "https://odysee.com/@{}", "format": "none"},
    "Rumble": {"url": "https://rumble.com/user/{}", "format": "none"},

    # --- Professional & Coding ---
    "LinkedIn": {"url": "https://www.linkedin.com/in/{}/", "format": "hyphen"},
    "GitHub": {"url": "https://github.com/{}", "format": "none"},
    "GitLab": {"url": "https://gitlab.com/{}", "format": "none"},
    "StackOverflow": {"url": "https://stackoverflow.com/users/{}", "format": "none"},
    "CodePen": {"url": "https://codepen.io/{}", "format": "none"},
    "Dev.to": {"url": "https://dev.to/{}", "format": "none"},
    "Hashnode": {"url": "https://hashnode.com/@{}", "format": "none"},
    "LeetCode": {"url": "https://leetcode.com/{}", "format": "none"},
    "CodeChef": {"url": "https://www.codechef.com/users/{}", "format": "none"},
    "HackerRank": {"url": "https://www.hackerrank.com/{}", "format": "none"},
    "HackerOne": {"url": "https://hackerone.com/{}", "format": "none"},
    "Freelancer.com": {"url": "https://www.freelancer.com/u/{}", "format": "none"},
    "Fiverr": {"url": "https://www.fiverr.com/{}", "format": "none"},
    "Upwork": {"url": "https://www.upwork.com/freelancers/~{}", "format": "none"},
    "Toptal": {"url": "https://www.toptal.com/resume/{}", "format": "none"},
    "Behance": {"url": "https://www.behance.net/{}", "format": "none"},
    "Dribbble": {"url": "https://dribbble.com/{}", "format": "none"},
    "Figma": {"url": "https://www.figma.com/@{}", "format": "none"},

    # --- Music & Audio ---
    "Spotify": {"url": "https://open.spotify.com/user/{}", "format": "none"},
    "SoundCloud": {"url": "https://soundcloud.com/{}", "format": "none"},
    "Mixcloud": {"url": "https://www.mixcloud.com/{}", "format": "none"},
    "Last.fm": {"url": "https://www.last.fm/user/{}", "format": "none"},
    "Bandcamp": {"url": "https://bandcamp.com/{}", "format": "none"},
    "ReverbNation": {"url": "https://www.reverbnation.com/{}", "format": "none"},
    "Audiomack": {"url": "https://audiomack.com/{}", "format": "none"},
    "Smule": {"url": "https://www.smule.com/{}", "format": "none"},

    # --- Gaming ---
    "Steam": {"url": "https://steamcommunity.com/id/{}/", "format": "none"},
    "Steam Groups": {"url": "https://steamcommunity.com/groups/{}", "format": "none"},
    "Xbox": {"url": "https://www.xbox.com/en-US/play/user/{}", "format": "none"},
    "PlayStation": {"url": "https://my.playstation.com/profile/{}", "format": "none"},
    "GOG": {"url": "https://www.gog.com/u/{}", "format": "none"},
    "Itch.io": {"url": "https://{}.itch.io", "format": "none"},
    "Speedrun.com": {"url": "https://www.speedrun.com/user/{}", "format": "none"},
    "MyAnimeList": {"url": "https://myanimelist.net/profile/{}", "format": "none"},
    "Chess.com": {"url": "https://www.chess.com/member/{}", "format": "none"},

    # --- Design & Art ---
    "ArtStation": {"url": "https://www.artstation.com/{}", "format": "none"},
    "DeviantART": {"url": "https://www.deviantart.com/{}", "format": "none"},
    "Pixelfed": {"url": "https://pixelfed.org/{}", "format": "none"},
    "500px": {"url": "https://500px.com/p/{}", "format": "none"},
    "Flickr": {"url": "https://www.flickr.com/people/{}", "format": "none"},
    "Imgur": {"url": "https://imgur.com/user/{}", "format": "none"},

    # --- Knowledge & Scholarly ---
    "Wikipedia": {"url": "https://en.wikipedia.org/wiki/User:{}", "format": "none"},
    "Google Scholar": {"url": "https://scholar.google.com/citations?user={}", "format": "none"},
    "Academia.edu": {"url": "https://{}.academia.edu", "format": "none"},
    "ResearchGate": {"url": "https://www.researchgate.net/profile/{}", "format": "none"},
    
    # --- Others ---
    "PayPal": {"url": "https://www.paypal.me/{}", "format": "none"},
    "Venmo": {"url": "https://venmo.com/{}", "format": "none"},
    "About.me": {"url": "https://about.me/{}", "format": "none"},
    "Couchsurfing": {"url": "https://www.couchsurfing.com/people/{}", "format": "none"},
    "Pinterest": {"url": "https://www.pinterest.com/{}", "format": "none"},
    "Quora": {"url": "https://www.quora.com/profile/{}", "format": "none"},
    "Wattpad": {"url": "https://www.wattpad.com/user/{}", "format": "none"},
    "GoodReads": {"url": "https://www.goodreads.com/{}", "format": "none"},
    "BuyMeACoffee": {"url": "https://www.buymeacoffee.com/{}", "format": "none"},
    "Kickstarter": {"url": "https://www.kickstarter.com/profile/{}", "format": "none"},
    "OpenStreetMap": {"url": "https://www.openstreetmap.org/user/{}", "format": "none"},
    "Launchpad": {"url": "https://launchpad.net/~{}", "format": "none"},
    "SourceForge": {"url": "https://sourceforge.net/u/{}/profile", "format": "none"},
    "NPM": {"url": "https://www.npmjs.com/~{}", "format": "none"},
    "Scribd": {"url": "https://www.scribd.com/{}", "format": "none"},
    "Gumroad": {"url": "https://gumroad.com/{}", "format": "none"},
    "DigitalOcean": {"url": "https://community.digitalocean.com/users/{}", "format": "none"},
    "HuggingFace": {"url": "https://huggingface.edu/{}", "format": "none"},
    "Pastebin": {"url": "https://pastebin.com/u/{}", "format": "none"},
    "ArchiveOfOurOwn": {"url": "https://archiveofourown.org/users/{}", "format": "none"},
    "TradingView": {"url": "https://www.tradingview.com/u/{}/", "format": "none"},
    "Duolingo": {"url": "https://www.duolingo.com/profile/{}", "format": "none"},

    # --- More Others ---
    "Threads Alt": {"url": "https://www.threads.net/@{}", "format": "none"},
    "Linktree": {"url": "https://linktr.ee/{}", "format": "none"},
    "Carrd": {"url": "https://{}.carrd.co", "format": "none"},
    "Beacons": {"url": "https://beacons.ai/{}", "format": "none"},
    "AllMyLinks": {"url": "https://allmylinks.com/{}", "format": "none"},
    "Solo.to": {"url": "https://solo.to/{}", "format": "none"},
    "Taplink": {"url": "https://taplink.cc/{}", "format": "none"},
    "Mssg.me": {"url": "https://mssg.me/{}", "format": "none"},
    "Many.link": {"url": "https://many.link/{}", "format": "none"},

    # --- More Coding / Dev ---
    "Gitea": {"url": "https://gitea.com/{}", "format": "none"},
    "Codeberg": {"url": "https://codeberg.org/{}", "format": "none"},
    "GitHub Gist": {"url": "https://gist.github.com/{}", "format": "none"},
    "Replit": {"url": "https://replit.com/@{}", "format": "none"},
    "Codewars": {"url": "https://www.codewars.com/users/{}", "format": "none"},
    "AtCoder": {"url": "https://atcoder.jp/users/{}", "format": "none"},
    "FreeCodeCamp": {"url": "https://www.freecodecamp.org/news/author/{}/", "format": "none"},
    "Packagist": {"url": "https://packagist.org/users/{}/", "format": "none"},
    "RubyGems": {"url": "https://rubygems.org/profiles/{}", "format": "none"},
    "Observable": {"url": "https://observablehq.com/@{}", "format": "none"},
    "HackMD": {"url": "https://hackmd.io/@{}", "format": "none"},

    # --- More Writing / Blogging ---
    "Note": {"url": "https://note.com/{}", "format": "none"},
    "Paragraph": {"url": "https://paragraph.com/@{}", "format": "none"},
    "Hive Blog": {"url": "https://hive.blog/@{}", "format": "none"},
    "Steemit": {"url": "https://steemit.com/@{}", "format": "none"},
    "DailyKos": {"url": "https://www.dailykos.com/user/{}", "format": "none"},
    "LessWrong": {"url": "https://www.lesswrong.com/users/{}", "format": "none"},

    # --- More Video / Streaming ---
    "PeerTube": {"url": "https://video.social/@{}", "format": "none"},
    "TwitchTracker": {"url": "https://twitchtracker.com/{}", "format": "none"},
    "Slides": {"url": "https://slides.com/{}", "format": "none"},
    "SpeakerDeck": {"url": "https://speakerdeck.com/{}", "format": "none"},

    # --- More Art / Design / Photo ---
    "VSCO": {"url": "https://vsco.co/{}", "format": "none"},
    "Picsart": {"url": "https://picsart.com/u/{}", "format": "none"},
    "YouPic": {"url": "https://youpic.com/photographer/{}/", "format": "none"},
    "ViewBug": {"url": "https://www.viewbug.com/member/{}", "format": "none"},
    "Pixelfed.social": {"url": "https://pixelfed.social/{}/", "format": "none"},
    "FurAffinity": {"url": "https://www.furaffinity.net/user/{}", "format": "none"},

    # --- Gaming More ---
    "Lichess": {"url": "https://lichess.org/@/{}", "format": "none"},
    "osu!": {"url": "https://osu.ppy.sh/users/{}", "format": "none"},
    "PlanetMinecraft": {"url": "https://www.planetminecraft.com/member/{}/", "format": "none"},
    "ModDB": {"url": "https://www.moddb.com/members/{}", "format": "none"},
    "Kongregate": {"url": "https://www.kongregate.com/accounts/{}", "format": "none"},
    "Roblox": {"url": "https://www.roblox.com/users/profile?username={}", "format": "none"},
    "Minecraft UUID": {"url": "https://api.mojang.com/users/profiles/minecraft/{}", "format": "none"},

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