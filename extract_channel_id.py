#!/usr/bin/env python3
import re

# Selon votre URL fournie: https://www.youtube.com/@ThenellaOfficiel/featured
# Les Channel ID YouTube suivent ce format: UCxxxxxxxxxxxxxxxxxxxxxxxx (28 chars, commence par UC)

# Possibilités de Channel ID de Thenella (basé sur le handle):
# Le format YouTube @ = custom handle (depuis 2022), pas directement = Channel ID
# Il faut rechercher ou extraire de la page

# Pour l'instant, utilisons une URL connue ou recherche directe

print("Testing URL patterns...")

# Essayer d'accéder à la page
try:
    import urllib.request
    url = "https://www.youtube.com/@ThenellaOfficiel"
    print(f"Fetching {url}...")
    
    # User-Agent pour éviter les blocages
    req = urllib.request.Request(
        url,
        headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
    )
    with urllib.request.urlopen(req, timeout=5) as response:
        html = response.read().decode('utf-8')
        
        # Chercher channelId dans la page
        match = re.search(r'"channelId":"([^"]+)"', html)
        if match:
            channel_id = match.group(1)
            print(f"✅ Found Channel ID: {channel_id}")
        else:
            # Chercher d'autres patterns
            matches = re.findall(r'UC[a-zA-Z0-9_-]{24}', html)
            if matches:
                print(f"✅ Found potential Channel IDs: {set(matches)}")
            else:
                print("⚠️ Channel ID not found in HTML")
                # Afficher un sample du HTML
                print("\nHTML sample (first 1000 chars):")
                print(html[:1000])
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
