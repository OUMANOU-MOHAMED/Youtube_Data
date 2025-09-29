import requests
import json
import os
from dotenv import load_dotenv  
from datetime import datetime   

load_dotenv('C:\\Youtube_Data\\.env')    # Load environment variables from .env file
API_KEY = os.getenv("YOUTUBE_API_KEY")
handler = "Mrbeast"   # YouTube channel handle
maxResults = 50

def getplaylist_id():
    try:
        url = f'https://youtube.googleapis.com/youtube/v3/channels?part=contentDetails&forHandle=@{handler}&key={API_KEY}'
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()          
        channel_items = data["items"][0]

        channel_playlistId = channel_items["contentDetails"]["relatedPlaylists"]["uploads"]
        print("Playlist ID fetched successfully.")
        return channel_playlistId
    except requests.exceptions.RequestException as e:
        raise e


def get_video_ids(playlistId):

    video_ids = []

    pageToken = None

    base_url = f"https://youtube.googleapis.com/youtube/v3/playlistItems?part=contentDetails&maxResults={maxResults}&playlistId={playlistId}&key={API_KEY}"

    try:

        while True:

            url = base_url
            
            if pageToken:
                url += f"&pageToken={pageToken}"

            response = requests.get(url)
            response.raise_for_status()
            data = response.json()

            for item in data.get("items", []):
                video_id = item["contentDetails"]["videoId"]
                video_ids.append(video_id)

            pageToken = data.get("nextPageToken")

            if not pageToken:
                break
        print("Video IDs fetched successfully.")      
        return video_ids
    
    except requests.exceptions.RequestException as e:
        raise e



def get_video_details(video_ids):
    video_details = []
    base_url = f"https://youtube.googleapis.com/youtube/v3/videos?part=contentDetails&part=snippet&part=statistics&key={API_KEY}"
    
    def batch_list(lst, n):
        for i in range(0, len(lst), n):
            yield lst[i:i + n]
    
    try:
        for batch in batch_list(video_ids, maxResults):
            ids = ",".join(batch)
            url = f"{base_url}&id={ids}"
            response = requests.get(url)
            response.raise_for_status()
            data = response.json()
        
            for item in data.get("items", []):
                video_id = item["id"]
                title = item["snippet"]["title"]    
                published_at = item["snippet"]["publishedAt"]
                view_count = item["statistics"].get("viewCount", 0)
                like_count = item["statistics"].get("likeCount", 0) 
                comment_count = item["statistics"].get("commentCount", 0) 
                duration = item["contentDetails"]["duration"]
                
                video_data = {" Video ID ": video_id,
                            " Title ": title, 
                            " Published At ": published_at,
                            " Views ": view_count, 
                            " Likes ": like_count, 
                            " Comments ": comment_count, 
                            " Duration ": duration
                            }
            
                video_details.append(video_data)      
        
        return video_details
    
    except requests.exceptions.RequestException as e:
        raise e

def save_to_json(data):
    text = f"# YouTube Channel Video Data for @{handler}\n# Total Videos: {len(data)}\n"
    file_path = f"./data/youtube_data_{datetime.today().strftime('%Y%m%d_%H%M%S')}.json"
    with open(file_path, "w" , encoding= "utf-8" ) as f:
        json.dump(data, f, indent=4 , ensure_ascii= False)
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(text + "\n" + content)    
    
    print("Data saved to JSON file successfully.")


if __name__ == "__main__":
    
    playlistId = getplaylist_id()
    video_ids = get_video_ids(playlistId)
    video_details = get_video_details(video_ids)
    save_to_json(video_details)