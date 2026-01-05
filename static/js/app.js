const texts = {
	fr:{title:'Artiste',songs_title:'Musiques & Vidéos',footer:'Site créé pour l\'artiste.'},
	en:{title:'Artist',songs_title:'Music & Videos',footer:'Site created for the artist.'},
	es:{title:'Artista',songs_title:'Música y Videos',footer:'Sitio creado para la artista.'},
	de:{title:'Künstlerin',songs_title:'Musik & Videos',footer:'Website für die Künstlerin erstellt.'}
};

function setLang(l){
	document.getElementById('title').textContent = texts[l].title;
	document.getElementById('songs_title').textContent = texts[l].songs_title;
	document.getElementById('footer_text').textContent = texts[l].footer;
}

// Utility functions
function formatNumber(num) {
	if (num >= 1000000) return (num / 1000000).toFixed(1) + 'M';
	if (num >= 1000) return (num / 1000).toFixed(1) + 'K';
	return num.toString();
}

function parseDuration(duration) {
	if (!duration || typeof duration !== 'string') return 'N/A';
	const match = duration.match(/PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?/);
	if (!match) return 'N/A';
	const hours = parseInt(match[1] || 0);
	const minutes = parseInt(match[2] || 0);
	const seconds = parseInt(match[3] || 0);
	if (hours > 0) return `${hours}:${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
	return `${minutes}:${seconds.toString().padStart(2, '0')}`;
}

async function fetchSpotifyTracks(artistId){
	if(!artistId) return [];
	const res = await fetch(`/api/tracks?artist_id=${artistId}`);
	const data = await res.json();
	return data.tracks || [];
}

async function fetchYouTubeVideos({channelId, playlistId, handle, videoIds, max=24}){
	const params = new URLSearchParams();
	if(channelId) params.set('channel_id', channelId);
	if(playlistId) params.set('playlist_id', playlistId);
	if(handle) params.set('handle', handle);
	if(videoIds) params.set('video_ids', videoIds);
	params.set('max', String(max));
	const url = `/api/youtube?${params.toString()}`;
	console.log('[fetchYouTubeVideos] Calling:', url);
	const res = await fetch(url);
	console.log('[fetchYouTubeVideos] Response status:', res.status);
	const data = await res.json();
	console.log('[fetchYouTubeVideos] Data received:', data);
	// If server returned an error from YouTube API, show it in the UI
	if(data && data.error){
		const msg = data.error.message || (typeof data.error === 'string' ? data.error : JSON.stringify(data.error));
		console.error('[fetchYouTubeVideos] YouTube API error:', msg);
		const container = document.getElementById('youtube_grid');
		if(container) container.innerHTML = `<p class="youtube-error">Erreur YouTube : ${msg}</p>`;
		return [];
	}
	return data.videos || [];
}

// Direct client-side YouTube fetch (fallback if server endpoint fails)
// NOTE: Clé retirée pour sécurité — utilise TOUJOURS le serveur
async function fetchYouTubeDirect({handle='ThenellaOfficiel', max=48} = {}){
	console.warn('Client-side YouTube fetch disabled for security. Using server endpoint instead.');
	return [];
}

function renderSpotify(tracks){
	const container = document.getElementById('spotify_list');
	container.innerHTML = '';
	if(!tracks.length){ container.innerHTML = '<p>Aucun morceau trouvé.</p>'; return; }
	tracks.forEach(track => {
		const card = document.createElement('div');
		card.className = 'spotify-card';
		const trackId = track.id;
		const embed = `<iframe src="https://open.spotify.com/embed/track/${trackId}" width="100%" height="80" frameborder="0" allow="encrypted-media"></iframe>`;
		card.innerHTML = `<div class="spotify-meta"><strong>${track.name}</strong><div class="spotify-artists">${track.artists.map(a=>a.name).join(', ')}</div></div>${embed}`;
		container.appendChild(card);
	});
}

function renderYouTube(videos){
	const container = document.getElementById('youtube_grid');
	container.innerHTML = '';
	if(!videos.length){
		container.innerHTML = '<div class="col-span-full text-center py-20"><div class="text-gray-400 text-xl mb-2">Aucune vidéo trouvée</div><div class="text-gray-500">Vérifiez votre connexion internet ou réessayez plus tard.</div></div>';
		return;
	}

	videos.forEach(v => {
		const card = document.createElement('div');
		card.className = 'group relative bg-dark-light/50 backdrop-blur-sm rounded-2xl overflow-hidden shadow-xl border border-primary/20 hover:border-primary/40 transition-all duration-300 transform hover:scale-105 hover:shadow-2xl';

		const viewCount = v.viewCount ? formatNumber(v.viewCount) + ' vues' : '';
		const publishedAt = v.publishedAt ? new Date(v.publishedAt).toLocaleDateString('fr-FR') : '';

		// Create iframe for direct video embedding
		const iframe = document.createElement('iframe');
		iframe.src = `https://www.youtube.com/embed/${v.id}?rel=0`;
		iframe.title = v.title;
		iframe.frameBorder = '0';
		iframe.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture';
		iframe.allowFullscreen = true;
		iframe.loading = 'lazy';
		iframe.className = 'w-full aspect-video';

		// Add quality badge
		const qualityBadge = v.duration ? `<div class="absolute top-3 right-3 bg-black/80 text-white px-2 py-1 rounded text-xs font-medium">HD</div>` : '';

		// Add play overlay
		const playOverlay = `
			<div class="absolute inset-0 bg-black/20 opacity-0 group-hover:opacity-100 transition-opacity duration-300 flex items-center justify-center pointer-events-none">
				<div class="w-12 h-12 bg-primary rounded-full flex items-center justify-center transform scale-75 group-hover:scale-100 transition-transform duration-300">
					<i class="fas fa-play text-dark text-sm ml-0.5"></i>
				</div>
			</div>
		`;

		// Duration badge
		const durationBadge = v.duration ? `<div class="absolute bottom-3 right-3 bg-black/80 text-white px-2 py-1 rounded text-xs font-medium">${parseDuration(v.duration)}</div>` : '';

		// Build the card HTML
		const cardHTML = `
			<div class="relative aspect-video overflow-hidden">
				${iframe.outerHTML}
				${qualityBadge}
				${playOverlay}
				${durationBadge}
			</div>
			<div class="p-4">
				<h3 class="text-white font-semibold text-base mb-2 line-clamp-2 group-hover:text-primary transition-colors duration-300 leading-tight">${v.title}</h3>
				<div class="flex items-center justify-between text-xs text-gray-400">
					${viewCount ? `<span class="flex items-center"><i class="fas fa-eye mr-1"></i>${viewCount}</span>` : ''}
					${publishedAt ? `<span class="flex items-center"><i class="fas fa-calendar mr-1"></i>${publishedAt}</span>` : ''}
				</div>
			</div>
		`;

		// Set the inner HTML
		card.innerHTML = cardHTML;

		container.appendChild(card);
	});
}

// Fallback: embed the channel's uploads playlist in an iframe
function generateUploadsPlaylistId(channelId){
	if(!channelId) return null;
	// Standard uploads playlist id can be made by replacing UC prefix with UU
	if(channelId.startsWith('UC')){
		return 'UU' + channelId.substring(2);
	}
	return null;
}

function addIframeFallback(channelId, playlistId){
	const container = document.getElementById('youtube_grid');
	if(!container) return;
	let listId = playlistId || generateUploadsPlaylistId(channelId);
	if(!listId){
		container.innerHTML = '<p>Aucune vidéo disponible.</p>';
		return;
	}
	const iframe = document.createElement('iframe');
	iframe.width = '100%';
	iframe.height = '480';
	iframe.src = `https://www.youtube.com/embed?listType=playlist&list=${listId}`;
	iframe.frameBorder = '0';
	iframe.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture';
	iframe.allowFullscreen = true;
	container.innerHTML = '';
	container.appendChild(iframe);
}

async function loadMedia(){
	const spotifyId = document.getElementById('spotify_id').value.trim();
	console.log('[loadMedia] Starting - Spotify ID:', spotifyId);
	document.getElementById('spotify_list').innerHTML = '<p>Chargement...</p>';
	document.getElementById('youtube_grid').innerHTML = '<p>Chargement des vidéos YouTube...</p>';

	const [tracks, serverVideos] = await Promise.all([
		fetchSpotifyTracks(spotifyId),
		(async ()=>{ try{ return await fetchYouTubeVideos({max:48}); }catch(e){ console.warn('server fetch failed',e); return []; } })()
	]);

	console.log('[loadMedia] Tracks:', tracks.length, 'Videos (server):', serverVideos.length);
	let videos = [];
	if(serverVideos && serverVideos.length){
		videos = serverVideos;
	} else {
		// attempt client-side fallback iframe (no API key required)
		const ch = document.getElementById('youtube_id') ? document.getElementById('youtube_id').value.trim() : '';
		const pl = document.getElementById('youtube_playlist_id') ? document.getElementById('youtube_playlist_id').value.trim() : '';
		console.log('[loadMedia] No server videos, using iframe fallback with channel:', ch, 'playlist:', pl);
		addIframeFallback(ch || null, pl || null);
	}

	console.log('[loadMedia] Final videos count:', videos.length);
	renderSpotify(tracks);
	if(videos && videos.length) renderYouTube(videos);
}

// Auto-load if artist id is present in URL querystring
// Removed DOMContentLoaded as controls are not present on this page
