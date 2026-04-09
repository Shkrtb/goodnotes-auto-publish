import os
import io
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload
from pdf2image import convert_from_path

# 読み取り専用権限
SCOPES = ['https://www.googleapis.com/auth/drive.readonly']

# 🎯 先ほどの「軌跡- 逆.pdf」のファイルIDを指定
TARGET_FILE_ID = '138xLBAydatarfedoOyrOBm_pQx5-u8Wx'

DOWNLOAD_PDF_NAME = 'temp_note.pdf' # 一時的に保存するPDFの名前
OUTPUT_DIR = 'output_images'        # 画像を保存するフォルダ名

def main():
    # 1. 認証トークンの読み込み（先ほど作られたtoken.jsonを使います）
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    else:
        print("エラー: token.jsonが見つかりません。先に test_drive.py を実行してください。")
        return

    service = build('drive', 'v3', credentials=creds)

    # 2. PDFのダウンロード
    print("Google DriveからPDFをダウンロード中...")
    request = service.files().get_media(fileId=TARGET_FILE_ID)
    
    with io.FileIO(DOWNLOAD_PDF_NAME, 'wb') as fh:
        downloader = MediaIoBaseDownload(fh, request)
        done = False
        while done is False:
            status, done = downloader.next_chunk()
            print(f"ダウンロード進捗: {int(status.progress() * 100)}%")
    
    print("ダウンロード完了！")

    # 3. 画像保存用フォルダの作成
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # 4. PDFを画像に変換
    print("\nPDFを画像に変換しています...")
    try:
        # dpi=200でWeb用に十分な画質を確保します
        images = convert_from_path(DOWNLOAD_PDF_NAME, dpi=200)
        
        for i, image in enumerate(images):
            # ページごとに連番で保存 (例: page_1.png, page_2.png)
            image_path = os.path.join(OUTPUT_DIR, f'page_{i+1}.png')
            image.save(image_path, 'PNG')
            print(f"保存しました: {image_path}")
            
        print("\n すべての変換が完了しました！")
        
    except Exception as e:
        print(f"\n 画像変換エラー: {e}")
        print("※もしPoppler関連のエラーが出た場合は、環境変数（Path）が反映されていないか、PCの再起動が必要です。")

if __name__ == '__main__':
    main()