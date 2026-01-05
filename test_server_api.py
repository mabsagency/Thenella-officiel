import requests
import time

time.sleep(2)
try:
    r = requests.get('http://localhost:5000/api/youtube?handle=ThenellaOfficiel&max=5')
    print('Status:', r.status_code)
    data = r.json()
    print('Videos found:', len(data.get('videos', [])))
    if data.get('videos'):
        print('First video title:', data['videos'][0]['title'][:50])
except Exception as e:
    print('Error:', e)