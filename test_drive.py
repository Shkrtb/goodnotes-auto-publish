import os.path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# Google Driveの読み取り専用権限を要求
SCOPES = ['https://www.googleapis.com/auth/drive.readonly']

def main():
    creds = None
    # すでに認証済みのトークン（鍵）があれば読み込む
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    
    # トークンがない、または期限切れの場合は再認証する
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            # ここで credentials.json を読み込んでブラウザ認証を起動
            flow = InstalledAppFlow.from_client_secrets_file(
                'credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        # 次回以降のためにトークンを保存
        with open('token.json', 'w') as token:
            token.write(creds.to_json())

    # Google Drive APIのサービスを構築
    try:
        service = build('drive', 'v3', credentials=creds)

        # ドライブ内のPDFファイルを更新日時の新しい順に5件取得
        print("Google DriveからPDFを検索中...")
        results = service.files().list(
            q="mimeType='application/pdf'",
            orderBy="modifiedTime desc",
            pageSize=5,
            fields="nextPageToken, files(id, name, modifiedTime)"
        ).execute()
        
        items = results.get('files', [])

        if not items:
            print('PDFファイルが見つかりませんでした。')
            return
        
        print("\n=== 最近更新されたPDFファイル トップ5 ===")
        for item in items:
            print(f"ファイル名: {item['name']}")
            print(f"  更新日時: {item['modifiedTime']}")
            print(f"  ファイルID: {item['id']}")
            print("-" * 40)

    except Exception as e:
        print(f"エラーが発生しました: {e}")

if __name__ == '__main__':
    main()