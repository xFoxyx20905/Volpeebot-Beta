import os
import requests

from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

ttv_client_id = os.getenv("TWITCH_CLIENT_ID", "no id found")
ttv_client_secret = os.getenv("TWITCH_CLIENT_SECRET", "no secret found")
ttv_access_token = os.getenv("TWITCH_ACCESS_TOKEN", "no token found")

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
ENV_DIR = os.path.join(ROOT_DIR, '.env')

def getAccessToken():
    params = {
        'client_id': ttv_client_id,
        'client_secret': ttv_client_secret,
        'grant_type': 'client_credentials'
    }

    response = requests.post('https://id.twitch.tv/oauth2/token', params=params)
    accessToken = response.json().get('access_token')

    if accessToken:
        updateEnvFile(accessToken)
        return accessToken
    else:
        raise Exception("Failed to retrieve Twitch access token")

def updateEnvFile(token):
    with open(ENV_DIR, 'r') as envFile:
        lines = envFile.readlines()

    with open(ENV_DIR, 'w') as envFile:
        token_updated = False
        for line in lines:
            if line.startswith("TWITCH_ACCESS_TOKEN"):
                envFile.write(f"TWITCH_ACCESS_TOKEN={token}\n")
                token_updated = True
            else:
                envFile.write(line)
        if not token_updated:
            envFile.write(f"TWITCH_ACCESS_TOKEN={token}\n")

def getUsers(loginNames):
    params = {
        "login": loginNames
    }
    headers = {
        "Authorization": f"Bearer {ttv_access_token}",
        'Client-Id': ttv_client_id
    }

    response = requests.get('https://api.twitch.tv/helix/users', params=params, headers=headers)

    userData = response.json().get("data", [])
    userIDs = {entry['login']: entry['id'] for entry in userData}
    profileImage = {entry['login']: entry['profile_image_url'] for entry in userData}

    return userIDs, profileImage

def getStreams(users):
    params = {
        "user_id": list(users.values())
    }
    headers = {
        "Authorization": f"Bearer {ttv_access_token}",
        "Client-Id": ttv_client_id
    }

    response = requests.get('https://api.twitch.tv/helix/streams', params=params, headers=headers)

    streamData = response.json().get('data', [])
    for stream in streamData:
        stream['thumbnail_url'] = stream['thumbnail_url'].replace('{width}', '320').replace('{height}', '180')

    return {entry['user_login']: entry for entry in streamData}

onlineUsers = {}

def getNotifications(watchlist):
    users, profileImage = getUsers(watchlist)
    streams = getStreams(users)

    notifications = []
    for userName in watchlist:
        if userName not in onlineUsers:
            onlineUsers[userName]  = datetime.now()

        if userName not in streams:
            onlineUsers[userName] = None
        else:
            startedAt = datetime.strptime(streams[userName]['started_at'], '%Y-%m-%dT%H:%M:%SZ')
            if onlineUsers[userName] is None or startedAt > onlineUsers[userName]:
                notification = streams[userName]
                notification['profile_image_url'] = profileImage[userName]
                notifications.append(notification)
                onlineUsers[userName] = startedAt
    
    return notifications