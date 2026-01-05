from flask import Flask, render_template, jsonify, request
import requests, os
import json
from dotenv import load_dotenv

# Thenella's YouTube Channel ID (found via search: Thenella Officiel)
THENELLA_CHANNEL_ID = "UCBT8w2wk-qgpTpol_p0PFGg"

load_dotenv()

app = Flask(__name__)

SPOTIFY_CLIENT_ID = os.getenv('SPOTIFY_CLIENT_ID')
SPOTIFY_CLIENT_SECRET = os.getenv('SPOTIFY_CLIENT_SECRET')
YOUTUBE_API_KEY = os.getenv('YOUTUBE_API_KEY')

def get_spotify_token():
    url = 'https://accounts.spotify.com/api/token'
    headers = {'Content-Type': 'application/x-www-form-urlencoded'}
    data = {'grant_type': 'client_credentials'}
    res = requests.post(url, headers=headers, data=data, auth=(SPOTIFY_CLIENT_ID, SPOTIFY_CLIENT_SECRET))
    return res.json().get('access_token')

def get_youtube_videos(channel_id=None, playlist_id=None, max_results=50, video_ids=None):
    if not YOUTUBE_API_KEY:
        return {'error': 'Missing YOUTUBE_API_KEY in environment', 'videos': []}

    # If video_ids are provided, fetch specific videos
    if video_ids:
        videos = []
        # Get video details
        url = 'https://www.googleapis.com/youtube/v3/videos'
        params = {'part': 'snippet,statistics,contentDetails', 'id': ','.join(video_ids), 'key': YOUTUBE_API_KEY}
        res = requests.get(url, params=params)
        data = res.json()
        if 'error' in data:
            print(f"YouTube API Error (videos): {data['error']}")
            return {'error': data['error'], 'videos': []}
        for item in data.get('items', []):
            snip = item.get('snippet', {})
            videos.append({
                'id': item['id'],
                'title': snip.get('title'),
                'description': snip.get('description'),
                'thumbnail': snip.get('thumbnails', {}).get('high', {}).get('url'),
                'publishedAt': snip.get('publishedAt'),
                'duration': item.get('contentDetails', {}).get('duration'),
                'viewCount': item.get('statistics', {}).get('viewCount', '0'),
                'likeCount': item.get('statistics', {}).get('likeCount', '0')
            })
        return {'videos': videos}

    # If channel_id is provided, get the uploads playlist id
    if channel_id and not playlist_id:
        url = 'https://www.googleapis.com/youtube/v3/channels'
        params = {'part': 'contentDetails', 'id': channel_id, 'key': YOUTUBE_API_KEY}
        res = requests.get(url, params=params)
        data = res.json()
        # Propagate API errors back to caller so client can show a helpful message
        if 'error' in data:
            print(f"YouTube API Error (channels): {data['error']}")
            return {'error': data['error'], 'videos': []}
        items = data.get('items', [])
        if not items:
            return {'videos': []}
        uploads = items[0]['contentDetails']['relatedPlaylists']['uploads']
        playlist_id = uploads

    if not playlist_id:
        return {'videos': []}

    videos = []
    url = 'https://www.googleapis.com/youtube/v3/playlistItems'
    params = {'part': 'snippet,contentDetails', 'playlistId': playlist_id, 'maxResults': min(50, max_results), 'key': YOUTUBE_API_KEY}
    nextPageToken = None
    video_ids_list = []
    while True:
        if nextPageToken:
            params['pageToken'] = nextPageToken
        res = requests.get(url, params=params)
        data = res.json()
        
        # Check for errors in response and return them
        if 'error' in data:
            print(f"YouTube API Error (playlistItems): {data['error']}")
            return {'error': data['error'], 'videos': videos}
        
        for item in data.get('items', []):
            snip = item.get('snippet', {})
            resource = snip.get('resourceId', {})
            video_id = resource.get('videoId')
            if not video_id:
                continue
            video_ids_list.append(video_id)
            videos.append({
                'id': video_id,
                'title': snip.get('title'),
                'description': snip.get('description'),
                'thumbnail': snip.get('thumbnails', {}).get('high', {}).get('url'),
                'publishedAt': snip.get('publishedAt'),
                'duration': item.get('contentDetails', {}).get('duration')
            })
        nextPageToken = data.get('nextPageToken')
        if not nextPageToken or len(videos) >= max_results:
            break
    
    # Get statistics for videos
    if video_ids_list:
        stats_url = 'https://www.googleapis.com/youtube/v3/videos'
        stats_params = {'part': 'statistics', 'id': ','.join(video_ids_list[:50]), 'key': YOUTUBE_API_KEY}
        stats_res = requests.get(stats_url, params=stats_params)
        stats_data = stats_res.json()
        if 'error' not in stats_data and 'items' in stats_data:
            stats_dict = {item['id']: item.get('statistics', {}) for item in stats_data['items']}
            for video in videos:
                video['viewCount'] = stats_dict.get(video['id'], {}).get('viewCount', '0')
                video['likeCount'] = stats_dict.get(video['id'], {}).get('likeCount', '0')
    
    return {'videos': videos[:max_results]}

def get_channel_id_by_handle(handle):
    """Convert YouTube handle (@username) to channel ID"""
    if not YOUTUBE_API_KEY:
        print("ERROR: Missing YOUTUBE_API_KEY")
        return None
    
    # Try searching by handle first
    print(f"Searching for handle: @{handle}")
    url = 'https://www.googleapis.com/youtube/v3/search'
    params = {'part': 'snippet', 'q': handle, 'type': 'channel', 'key': YOUTUBE_API_KEY, 'maxResults': 5}
    res = requests.get(url, params=params)
    data = res.json()
    print(f"Search response: {json.dumps(data, indent=2)[:500]}")
    items = data.get('items', [])
    
    # Find the matching channel (exact match or partial)
    if items:
        for item in items:
            title = item['snippet']['title'].lower()
            handle_lower = handle.lower()
            if handle_lower in title or title == handle_lower:
                channel_id = item['snippet']['channelId']
                print(f"Found channel ID: {channel_id}")
                return channel_id
        # If no exact match, return first result
        channel_id = items[0]['snippet']['channelId']
        print(f"Using first result channel ID: {channel_id}")
        return channel_id
    
    print(f"No channel found for handle: {handle}")
    return None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/tracks')
def api_tracks():
    artist_id = request.args.get('artist_id')
    token = get_spotify_token()
    headers = {'Authorization': f'Bearer {token}'}
    url = f'https://api.spotify.com/v1/artists/{artist_id}/top-tracks?market=FR'
    res = requests.get(url, headers=headers)
    return jsonify(res.json())


@app.route('/api/youtube')
def api_youtube():
    channel_id = request.args.get('channel_id')
    playlist_id = request.args.get('playlist_id')
    handle = request.args.get('handle')
    video_ids = request.args.get('video_ids')
    max_results = int(request.args.get('max', 50))
    
    # Default to Thenella's channel if no ID provided
    if not channel_id and not playlist_id and not handle and not video_ids:
        channel_id = THENELLA_CHANNEL_ID
    
    print(f"YouTube API call - channel_id: {channel_id}, handle: {handle}, playlist_id: {playlist_id}, video_ids: {video_ids}, max_results: {max_results}")
    
    # If handle is provided, resolve it to channel_id (but don't block if it fails)
    if handle and not channel_id:
        resolved_id = get_channel_id_by_handle(handle)
        if resolved_id:
            channel_id = resolved_id
            print(f"Resolved handle to channel_id: {channel_id}")
        else:
            print(f"Failed to resolve handle: {handle}, using default channel")
            channel_id = THENELLA_CHANNEL_ID
    
    if video_ids:
        video_ids_list = video_ids.split(',')
    else:
        video_ids_list = None
    
    data = get_youtube_videos(channel_id=channel_id, playlist_id=playlist_id, max_results=max_results, video_ids=video_ids_list)
    return jsonify(data)

@app.route('/video-gallery')
def video_gallery():
    return render_template('video_gallery.html')

if __name__ == '__main__':
    app.run(debug=True)
