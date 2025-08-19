# 🎙️ Spotify Podcast Guest Playlist Generator

This Python script creates Spotify playlists for podcast shows featuring recurring guests.

It works by:
1. Analyzing the episode titles of a Spotify podcast.
2. Identifying repeated bigrams (likely first + last names) in those titles.
3. Creating a playlist for each "frequent guest" (5+ appearances).
4. Adding all their episodes into a dedicated playlist.

> Example: If someone like "Malcolm Gladwell" appears in 6 episode titles, a playlist titled `The Daily ALL-STARS - Malcolm Gladwell` will be created with all their episodes.

---

## 🔧 Requirements

- Python 3.7+
- Spotify Developer Account (for API credentials)
- Spotipy for handling the OAuth flow
- A valid OAuth token (generated automatically using Spotipy)
- NLTK no longer required — uses pure Python for text parsing

---

## 📦 Installation
To make your own playlists
```bash
git clone https://github.com/Geoffe-Ga/podcast-guest-playlists.git
cd podcast-guest-playlists
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

If you are doing your own development work, you can also
```bash
pip install -r requirements-dev.txt
pre-commit install
pre-commit run --all-files
```

**Environment variables (required):**

Create a `.env` file or export manually:

```bash
export SPOTIPY_CLIENT_ID='your_spotify_client_id'
export SPOTIPY_CLIENT_SECRET='your_spotify_client_secret'
export SPOTIPY_REDIRECT_URI='http://127.0.0.1:8888/callback'
```

> ✅ Note: `http://127.0.0.1:8888/callback` **must be registered** as a redirect URI in your Spotify Developer Dashboard. `localhost` may not work. See below for instructions.

---

## 🔑 Spotify Credentials Setup

To interact with the Spotify Web API (for reading podcast data and creating playlists), you need to:

### 1. Create a Spotify App

- Go to https://developer.spotify.com/dashboard
- Create an app
- Copy your **Client ID** and **Client Secret**
- In **Edit Settings**, add this Redirect URI exactly:

```
http://127.0.0.1:8888/callback
```

Save your settings.

### 2. Spotipy OAuth Flow

This project uses `spotipy` to handle the full OAuth redirect flow. When the script runs, it will:

- Launch a local web server on port `8888`
- Open your browser to ask you to log in and approve access
- Automatically grab a token with the `playlist-modify-public` scope
- Cache the token in a `.cache` file for reuse

No need to copy/paste **tokens** manually!

---

## ▶️ Usage

```bash
python main.py
```

You’ll be prompted to:
1. Paste a Spotify URL to a podcast show (e.g. https://open.spotify.com/show/abc123)
2. Log in via the browser window Spotipy opens
3. Let the script create playlists for recurring guests

---

## 💡 Notes

- Podcast guests are inferred by counting repeated **first+last name pairs** in episode titles.
- Only guests with **5 or more episodes** are playlisted.
- This script uses both the Spotify Web API (via `requests`) and Spotipy (only for OAuth).

---

## 📜 License

MIT License

---

Happy playlisting!
