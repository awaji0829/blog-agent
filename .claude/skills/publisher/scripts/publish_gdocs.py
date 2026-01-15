#!/usr/bin/env python3
"""
Markdown 파일을 구글 독스로 발행

Usage:
    python publish_gdocs.py --file ".reference/drafts/topic.md" --folder-id "xxx"

Requirements:
    pip install google-auth google-auth-oauthlib google-api-python-client pyyaml
"""

import argparse
import json
import sys
from pathlib import Path

try:
    import yaml
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
except ImportError as e:
    print(json.dumps({"error": f"필요한 패키지 설치 필요: {e}"}))
    sys.exit(1)


SCOPES = ['https://www.googleapis.com/auth/documents', 'https://www.googleapis.com/auth/drive.file']
CONFIG_DIR = Path.home() / ".config" / "blog-workflow"


def get_credentials():
    creds = None
    token_file = CONFIG_DIR / "gdocs_token.json"
    credentials_file = CONFIG_DIR / "gdocs_credentials.json"

    if token_file.exists():
        creds = Credentials.from_authorized_user_file(str(token_file), SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        elif credentials_file.exists():
            flow = InstalledAppFlow.from_client_secrets_file(str(credentials_file), SCOPES)
            creds = flow.run_local_server(port=0)
            with open(token_file, 'w') as f:
                f.write(creds.to_json())
        else:
            return None

    return creds


def parse_markdown(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    if content.startswith('---'):
        parts = content.split('---', 2)
        if len(parts) >= 3:
            frontmatter = yaml.safe_load(parts[1])
            body = parts[2].strip()
            return frontmatter, body

    return {}, content


def main():
    parser = argparse.ArgumentParser(description='구글 독스로 발행')
    parser.add_argument('--file', required=True, help='발행할 Markdown 파일')
    parser.add_argument('--folder-id', help='저장할 구글 드라이브 폴더 ID')
    args = parser.parse_args()

    creds = get_credentials()
    if not creds:
        print(json.dumps({"error": "Google API 인증 정보가 없습니다."}))
        sys.exit(1)

    frontmatter, body = parse_markdown(args.file)
    title = frontmatter.get('topic', Path(args.file).stem)

    try:
        docs_service = build('docs', 'v1', credentials=creds)

        # 문서 생성
        doc = docs_service.documents().create(body={'title': title}).execute()
        doc_id = doc['documentId']

        # 본문 삽입
        requests = [{'insertText': {'location': {'index': 1}, 'text': body}}]
        docs_service.documents().batchUpdate(documentId=doc_id, body={'requests': requests}).execute()

        # 폴더로 이동 (선택)
        if args.folder_id:
            drive_service = build('drive', 'v3', credentials=creds)
            drive_service.files().update(
                fileId=doc_id,
                addParents=args.folder_id,
                fields='id, parents'
            ).execute()

        print(json.dumps({
            "success": True,
            "doc_id": doc_id,
            "url": f"https://docs.google.com/document/d/{doc_id}",
            "title": title
        }))

    except Exception as e:
        print(json.dumps({"error": str(e)}))
        sys.exit(1)


if __name__ == "__main__":
    main()
