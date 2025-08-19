import os

from spotipy.oauth2 import SpotifyOAuth


def get_user_token():
    auth_manager = SpotifyOAuth(
        scope="playlist-modify-public",
        client_id=os.getenv("SPOTIFY_CLIENT_ID"),
        client_secret=os.getenv("SPOTIFY_CLIENT_SECRET"),
        redirect_uri=os.getenv("SPOTIPY_REDIRECT_URI", "https://github.com/geoffe-ga"),
        show_dialog=True,
    )
    token_info = auth_manager.get_access_token(as_dict=True)
    return token_info["access_token"]
