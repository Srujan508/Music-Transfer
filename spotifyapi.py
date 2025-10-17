import spotipy
from spotipy.oauth2 import SpotifyOAuth
from ytmusicapi import YTMusic
import time


sp = spotipy.Spotify(
    auth_manager=SpotifyOAuth(
        client_id="4cc5779bd334403ca044e70f9ba0a2cb",
        client_secret="12960f3a12894baea7ea9faea8240859",
        redirect_uri="http://127.0.0.1:8888/callback",
        scope="playlist-read-private user-library-read"
    )
)

print("1. Liked songs\n2. Playlist")
choice = input("Enter your choice: ")
songs = []

if choice == "1":
    offset = 0
    while True:
        results = sp.current_user_saved_tracks(limit=50, offset=offset)
        if not results['items']:
            break
        for item in results['items']:
            track = item['track']
            songs.append({
                "title": track['name'],
                "artist": track['artists'][0]['name']
            })
        offset += 50

elif choice == "2":
    playlist_url = input("Enter the URL of the playlist: ")
    playlist_id = playlist_url.split("/")[-1].split("?")[0]
    offset = 0
    while True:
        results = sp.playlist_items(playlist_id, limit=50, offset=offset)
        if not results['items']:
            break
        for item in results['items']:
            track = item['track']
            if track: 
                songs.append({
                    "title": track['name'],
                    "artist": track['artists'][0]['name']
                })
        offset += 50

else:
    print("Invalid choice")
    exit(0)

print(f"\nFetched {len(songs)} songs from Spotify")


ytmusic = YTMusic('headers_auth.json')

playlist_name = input("Enter the name of new YouTube playlist: ")
playlist_id = ytmusic.create_playlist(playlist_name, "Transferred from Spotify")
print(f"Created YouTube playlist: {playlist_name}")

added_count = 0
not_found_count = 0

for s in songs:
    query = f"{s['title']} {s['artist']}"
    try:
        results = ytmusic.search(query, filter="songs")
        if results:
            song_id = results[0]['videoId']  
            ytmusic.add_playlist_items(playlist_id, [song_id])
            print(f"✓ Added: {s['title']} - {s['artist']}")
            added_count += 1
        else:
            print(f"✗ Not found on YouTube: {s['title']} - {s['artist']}")
            not_found_count += 1
    except Exception as e:
        print(f"✗ Error with {s['title']} - {s['artist']}: {str(e)}")
        not_found_count += 1
    
    time.sleep(0.5)  

print(f"\n✓ All done!")
print(f"Successfully added: {added_count}/{len(songs)} songs")
print(f"Not found: {not_found_count}/{len(songs)} songs")