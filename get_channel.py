import requests, re
r = requests.get('https://www.youtube.com/@ThenellaOfficiel')
print('status', r.status_code)
data = r.text
m = re.search(r'"channelId":"([^"]+)"', data)
if m:
    print('channelId=', m.group(1))
else:
    m2 = re.search(r'channelId=([A-Za-z0-9_-]+)', data)
    print('meta?', m2.group(1) if m2 else 'no')
