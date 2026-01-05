import requests
import json

API_KEY = "AIzaSyBeun72WsesEWsMIOXgX51e8ax96kxtvTA"
channelId = "UCBT8w2wk-qgpTpol_p0PFGg"

url = f"https://www.googleapis.com/youtube/v3/search?key={API_KEY}&channelId={channelId}&part=snippet,id&order=date&maxResults=12"

print("URL:", url)
print("\nTesting YouTube API...")

try:
    r = requests.get(url, timeout=5)
    print("Status:", r.status_code)
    data = r.json()
    print("\nResponse:")
    print(json.dumps(data, indent=2)[:2000])
    
    if 'error' in data:
        print("\n❌ ERROR:", data['error'])
    elif 'items' in data and data['items']:
        print(f"\n✅ Found {len(data['items'])} items")
        for i, item in enumerate(data['items'][:3]):
            print(f"  {i+1}. {item.get('snippet', {}).get('title', 'N/A')}")
            print(f"     VideoId: {item.get('id', {}).get('videoId', 'N/A')}")
    else:
        print("\n⚠️ No items found")
        
except Exception as e:
    print("❌ Error:", e)
