"""Run locally only once. Never commit or share the printed JSON."""
import json
from google_auth_oauthlib.flow import InstalledAppFlow
SCOPES=["https://www.googleapis.com/auth/youtube.upload","https://www.googleapis.com/auth/youtube.readonly"]
def main():
    flow=InstalledAppFlow.from_client_secrets_file("client_secret.json",SCOPES)
    creds=flow.run_local_server(port=0,access_type="offline",prompt="consent")
    with open("youtube_token.json","w",encoding="utf-8") as f:f.write(creds.to_json())
    print("youtube_token.json saved locally. Register the ENTIRE file content as GitHub Actions secret YT_TOKEN_JSON. Never post it here.")
if __name__=="__main__":main()
