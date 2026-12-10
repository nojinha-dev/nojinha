"""Authorized YouTube uploads; refresh tokens are read ONLY from GitHub Secrets."""
import os,json
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
SCOPES=["https://www.googleapis.com/auth/youtube.upload","https://www.googleapis.com/auth/youtube.readonly"]
def youtube():
    secret=os.environ.get("YT_TOKEN_JSON")
    if not secret:raise RuntimeError("Missing YT_TOKEN_JSON GitHub Actions secret; upload disabled")
    info=json.loads(secret)
    creds=Credentials.from_authorized_user_info(info,scopes=SCOPES)
    if not creds.valid:
        if creds.refresh_token:creds.refresh(Request())
        else:raise RuntimeError("OAuth token expired. Reauthorize.")
    client=build("youtube","v3",credentials=creds,cache_discovery=False)
    me=client.channels().list(part="id",mine=True).execute()
    actual=(me.get("items") or [{}])[0].get("id")
    expected=os.environ.get("EXPECTED_CHANNEL_ID")
    if not actual or (expected and actual!=expected):
        raise RuntimeError(f"Incorrect authorized channel. Expected {expected}; got {actual}")
    return client

def already_uploaded(client,key):
    # Search own recent uploads for durable duplicate guard on workflow re-runs.
    entries=client.channels().list(part="contentDetails",mine=True).execute().get("items",[])
    if not entries:return False
    playlist=entries[0]["contentDetails"]["relatedPlaylists"]["uploads"]
    page=None
    for _ in range(3):
        resp=client.playlistItems().list(part="snippet",playlistId=playlist,maxResults=50,pageToken=page).execute()
        for v in resp.get("items",[]):
            if key in v["snippet"].get("description",""):return True
        page=resp.get("nextPageToken")
        if not page:break
    return False

def upload_video(client,path,item,key,privacy):
    desc="\n".join(item["slides"])+"\n\n자체 제작 정보형/합성 사운드 쇼츠. 개인적 학습 및 휴식용 콘텐츠입니다.\n"+key+"\n#Shorts"
    if item["category"]=="경제 상식":desc+="\n일반 정보 제공이며 투자 권유가 아닙니다."
    body={"snippet":{"title":item["title"]+" | "+item["category"]+" #Shorts","description":desc,"categoryId":"27","defaultLanguage":"ko","tags":["Shorts","상식",item["category"]]},"status":{"privacyStatus":privacy,"selfDeclaredMadeForKids":False}}
    media=MediaFileUpload(str(path),mimetype="video/mp4",chunksize=4*1024*1024,resumable=True)
    req=client.videos().insert(part="snippet,status",body=body,media_body=media)
    result=None
    while result is None:
        _,result=req.next_chunk()
    return "https://www.youtube.com/watch?v="+result["id"]
