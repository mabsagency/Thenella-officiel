import requests
import json

url = 'http://127.0.0.1:5000/api/youtube?handle=ThenellaOfficiel&max=10'
print(f"Testing URL: {url}")
r = requests.get(url)
print(json.dumps(r.json(), indent=2))
