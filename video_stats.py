import requests
import json
import os
from dotenv import load_dotenv      

load_dotenv('C:\\Youtube_Data\\.env')         # Load environment variables from .env file
API_KEY = os.getenv("YOUTUBE_API_KEY")
handler = "MrBeast"

def getplaylist_id():
    try:
        url = f'https://youtube.googleapis.com/youtube/v3/channels?part=contentDetails&forHandle=@{handler}&key={API_KEY}'
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()          
        channel_items = data["items"][0]

        channel_playlistId = channel_items["contentDetails"]["relatedPlaylists"][
            "uploads"
        ]
        print(channel_playlistId)
        return channel_playlistId
    except requests.exceptions.RequestException as e:
        raise e


if __name__ == "__main__":
    getplaylist_id()