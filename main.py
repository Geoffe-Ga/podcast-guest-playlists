import os
from base64 import b64encode
from collections import Counter

import requests

from spotify_oauth import get_user_token


def get_token():
    base_url = "https://accounts.spotify.com/api/token"
    secret = os.environ.get("SPOTIFY_SECRET")
    client = os.environ.get("SPOTIFY_CLIENT_ID")
    token_auth = f"{client}:{secret}"
    token_auth = b64encode(token_auth.encode("ascii")).decode("ascii")
    token_headers = {"Authorization": "Basic " + token_auth}

    r = requests.post(
        url=base_url, headers=token_headers, data={"grant_type": "client_credentials"}
    )
    r.raise_for_status()
    return r.json()["access_token"]


def get_user_id(token):
    r = requests.get(
        "https://api.spotify.com/v1/me", headers={"Authorization": f"Bearer {token}"}
    )
    r.raise_for_status()
    return r.json()["id"]


def get_podcast_show_id():
    url = input("Enter Podcast Spotify URL: ")
    return url.split("/")[-1]


def get_show_metadata(token, show_id):
    r = requests.get(
        f"https://api.spotify.com/v1/shows/{show_id}?market=ES",
        headers={"Authorization": f"Bearer {token}"},
    )
    r.raise_for_status()
    return r.json()["name"]


def get_all_episodes(token, show_id):
    episodes = []
    base_url = f"https://api.spotify.com/v1/shows/{show_id}/episodes"
    headers = {"Authorization": "Bearer " + token}
    params = {"market": "ES", "limit": 50, "offset": 0}

    while True:
        r = requests.get(base_url, headers=headers, params=params)
        r.raise_for_status()
        data = r.json()
        episodes.extend(data["items"])
        if data["next"] is None:
            break
        base_url = data["next"]
        params = None  # URL already includes params when using 'next'

    return episodes


# Hardcoded stopwords list (basic)
STOPWORDS = set(
    """
a about above after again against all am an and any are aren't as at be because been before being below between both
but by can can't cannot could couldn't did didn't do does doesn't doing don't down during each few for from further had
hadn't has hasn't have haven't having he he'd he'll he's her here here's hers herself him himself his how how's i i'd
i'll i'm i've if in into is isn't it it's its itself let's me more most mustn't my myself no nor not of off on once only
or other ought our ours ourselves out over own same shan't she she'd she'll she's should shouldn't so some such than
that that's the their theirs them themselves then there there's these they they'd they'll they're they've this those
through to too under until up very was wasn't we we'd we'll we're we've were weren't what what's when when's where
where's which while who who's whom why why's with won't would wouldn't you you'd you'll you're you've your yours yourself
yourselves
""".split()
)


def find_repeated_guests_or_topics(episodes):
    all_bigrams = []
    to_analyze = []

    for ep in episodes:
        words = [
            word.lower()
            for word in ep["name"].split()
            if word.isalpha() and word.lower() not in STOPWORDS
        ]
        bigrams = list(zip(words, words[1:]))  # (first, last) name guess
        all_bigrams.extend(bigrams)
        to_analyze.append(
            {
                "id": ep["id"],
                "name": ep["name"],
                "date": ep["release_date"],
                "name_bigrams": bigrams,
            }
        )

    freqs = Counter(all_bigrams)
    frequent_guests = set(gram for gram, count in freqs.items() if count >= 5)

    print("Frequent guests or topics (5+ mentions):")
    for guest in frequent_guests:
        print(" ".join(guest))

    return to_analyze, frequent_guests


def prepare_playlist_payload(to_analyze, frequent_guests, show_name):
    playlists = {}
    for ep in to_analyze:
        matches = frequent_guests.intersection(set(ep["name_bigrams"]))
        for guest in matches:
            playlist_name = f'{show_name} ALL-STARS - {" ".join(guest)}'
            playlists.setdefault(playlist_name, []).append(ep["id"])
    return playlists


def create_playlists(to_playlists, headers, user_id, show_name):
    created = []
    url = f"https://api.spotify.com/v1/users/{user_id}/playlists"

    for name, episodes in to_playlists.items():
        payload = {
            "name": name,
            "description": f"Frequent guest compilation from {show_name}",
            "public": True,
        }
        r = requests.post(url, headers=headers, json=payload)
        r.raise_for_status()
        playlist_id = r.json()["id"]
        created.append({"name": name, "id": playlist_id})
        print(f"Created playlist: {name}")

    return created


def add_episodes_to_playlists(playlists, to_playlists, headers):
    url_template = "https://api.spotify.com/v1/playlists/{}/tracks"

    for playlist in playlists:
        episode_ids = to_playlists[playlist["name"]]
        uris = [f"spotify:episode:{eid}" for eid in episode_ids]
        chunks = [uris[i : i + 100] for i in range(0, len(uris), 100)]
        for chunk in chunks:
            payload = {"uris": chunk}
            r = requests.post(
                url_template.format(playlist["id"]), headers=headers, json=payload
            )
            print(
                f"Added {len(chunk)} episodes to {playlist['name']}: status {r.status_code}"
            )


def main():
    token = get_token()
    show_id = get_podcast_show_id()
    show_name = get_show_metadata(token, show_id)
    episodes = get_all_episodes(token, show_id)
    to_analyze, frequent_guests = find_repeated_guests_or_topics(episodes)
    to_playlists = prepare_playlist_payload(to_analyze, frequent_guests, show_name)

    if not to_playlists:
        print("No guests with 5+ appearances. Exiting.")
        return

    user_token = get_user_token()
    headers = {
        "Authorization": f"Bearer {user_token}",
        "Content-Type": "application/json",
    }

    user_id = get_user_id(user_token)
    created = create_playlists(to_playlists, headers, user_id, show_name)
    add_episodes_to_playlists(created, to_playlists, headers)


if __name__ == "__main__":
    main()
