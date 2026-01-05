import requests, json
from dotenv import load_dotenv
import os

load_dotenv()
API = os.getenv('YOUTUBE_API_KEY')
if not API:
    print("ERROR: YOUTUBE_API_KEY not found in .env")
    exit(1)

q='@ThenellaOfficiel'
url=f'https://www.googleapis.com/youtube/v3/search?part=snippet&type=channel&maxResults=1&q={q}&key={API}'
print('URL:', url)
r=requests.get(url)
print('status', r.status_code)
try:
    print(json.dumps(r.json(), indent=2)[:1000])
except Exception as e:
    print('json error', e)
