import scrapetube

def getVideos(loop, watchlist, old_videos):
    new_videos = []

    for channelName in watchlist:
        videos = scrapetube.get_channel(channel_url=watchlist[channelName]["url"], limit=5)
        videoIds = [video["videoId"] for video in videos]
        
        if loop.current_loop == 0:
            old_videos[channelName] = videoIds
            new_videos.append((channelName, "Empty"))
            return new_videos, videoIds

        for videoID in videoIds:
            if videoID not in old_videos[channelName]:
                url = f"https://youtu.be/{videoID}"

                new_videos.append((channelName, url))

    return new_videos, videoIds