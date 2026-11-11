import yt_dlp

def getVideos(loop, watchlist, channelName):
    videoIds = []

    ydl_opts = {
        "extract_flat": True,
        "playlistend": 5,
        "quiet": True,
        "skip_download": True
    }
    
    try:
        url = f"{watchlist[channelName]["url"]}/videos"
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            for entry in info["entries"]:
                videoIds.append(entry["id"])
        
        if loop.current_loop == 0:
            videoIds = []
        
        return videoIds

    except Exception as e:
        print(e)
        pass

    return videoIds