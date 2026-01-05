import requests
import json

API_KEY = "AIzaSyBeun72WsesEWsMIOXgX51e8ax96kxtvTA"
handle = "ThenellaOfficiel"

# Search for the channel by handle
url = f"https://www.googleapis.com/youtube/v3/search?key={API_KEY}&q=@{handle}&type=channel&part=snippet&maxResults=1"

print(f"Searching for channel @{handle}...")
print("URL:", url[:100] + "...\n")

try:
    r = requests.get(url, timeout=5)
    print("Status:", r.status_code)
    data = r.json()
    
    if 'error' in data:
        print("❌ ERROR:", json.dumps(data['error'], indent=2))
    elif 'items' in data and data['items']:
        channel = data['items'][0]
        channel_id = channel['snippet']['channelId']
        title = channel['snippet']['title']
        print(f"✅ Found channel: {title}")
        print(f"   Channel ID: {channel_id}")
        
        # Now get videos from this channel
        print(f"\n📹 Fetching videos from {channel_id}...")
        search_url = f"https://www.googleapis.com/youtube/v3/search?key={API_KEY}&channelId={channel_id}&part=snippet,id&order=date&maxResults=12"
        r2 = requests.get(search_url, timeout=5)
        data2 = r2.json()
        
        if 'items' in data2:
            print(f"✅ Found {len(data2['items'])} videos:")
            for i, item in enumerate(data2['items'][:5]):
                if item.get('id', {}).get('videoId'):
                    print(f"   {i+1}. {item['snippet']['title'][:50]}")
        else:
            print("⚠️ No videos found")
            print(json.dumps(data2, indent=2)[:500])
    else:
        print("⚠️ Channel not found")
        print(json.dumps(data, indent=2)[:500])
        
except Exception as e:
    print("❌ Error:", e)
    import traceback
    traceback.print_exc()
