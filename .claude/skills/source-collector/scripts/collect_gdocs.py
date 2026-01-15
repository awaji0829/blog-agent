#!/usr/bin/env python3
"""
구글 독스 문서를 수집하여 .reference/raw/gdocs/에 저장

Usage:
    python collect_gdocs.py --doc-id "document-id" --output-dir .reference/raw/gdocs

Requirements:
    pip install google-auth google-auth-oauthlib google-api-python-client pyyaml

Setup:
    1. Google Cloud Console에서 프로젝트 생성
    2. Google Docs API 활성화
    3. OAuth 2.0 클라이언트 ID 생성 (데스크톱 앱)
    4. credentials.json 다운로드
    5. python setup_credentials.py --gdocs-credentials /path/to/credentials.json
"""

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path

try:
    import yaml
except ImportError:
    print(json.dumps({"error": "pyyaml이 설치되어 있지 않습니다.", "install": "pip install pyyaml"}))
    sys.exit(1)

try:
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
except ImportError:
    print(json.dumps({
        "error": "Google API 패키지가 설치되어 있지 않습니다.",
        "install": "pip install google-auth google-auth-oauthlib google-api-python-client"
    }))
    sys.exit(1)


SCOPES = ['https://www.googleapis.com/auth/documents.readonly', 'https://www.googleapis.com/auth/drive.metadata.readonly']
CONFIG_DIR = Path.home() / ".config" / "blog-workflow"


def get_credentials():
    """Google API 인증 정보 로드"""
    creds = None
    token_file = CONFIG_DIR / "gdocs_token.json"
    credentials_file = CONFIG_DIR / "gdocs_credentials.json"

    if token_file.exists():
        creds = Credentials.from_authorized_user_file(str(token_file), SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not credentials_file.exists():
                return None
            flow = InstalledAppFlow.from_client_secrets_file(str(credentials_file), SCOPES)
            creds = flow.run_local_server(port=0)

        # 토큰 저장
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        with open(token_file, 'w') as f:
            f.write(creds.to_json())

    return creds


def extract_text_from_content(content: list) -> str:
    """문서 콘텐츠에서 텍스트 추출"""
    texts = []

    for element in content:
        if 'paragraph' in element:
            paragraph = element['paragraph']
            para_text = ''
            for elem in paragraph.get('elements', []):
                if 'textRun' in elem:
                    para_text += elem['textRun'].get('content', '')
            if para_text.strip():
                texts.append(para_text.strip())

        elif 'table' in element:
            # 테이블은 간단히 처리
            texts.append("[Table]")

        elif 'sectionBreak' in element:
            texts.append("---")

    return '\n\n'.join(texts)


def fetch_gdocs(doc_id: str, creds) -> dict:
    """구글 독스 문서 수집"""
    docs_service = build('docs', 'v1', credentials=creds)
    drive_service = build('drive', 'v3', credentials=creds)

    # 문서 내용
    document = docs_service.documents().get(documentId=doc_id).execute()

    # 파일 메타데이터 (Drive API)
    file_meta = drive_service.files().get(
        fileId=doc_id,
        fields='id,name,createdTime,modifiedTime,owners,lastModifyingUser'
    ).execute()

    # 텍스트 추출
    content = document.get('body', {}).get('content', [])
    text = extract_text_from_content(content)

    return {
        'doc_id': doc_id,
        'title': document.get('title'),
        'content': text,
        'url': f"https://docs.google.com/document/d/{doc_id}",
        'created_time': file_meta.get('createdTime'),
        'modified_time': file_meta.get('modifiedTime'),
        'owner': file_meta.get('owners', [{}])[0].get('emailAddress'),
        'last_modified_by': file_meta.get('lastModifyingUser', {}).get('emailAddress')
    }


def convert_to_unified_schema(data: dict) -> dict:
    """통합 스키마로 변환"""
    return {
        'source_type': 'gdocs',
        'source_id': data['doc_id'],
        'title': data['title'],
        'url': data['url'],
        'collected_at': datetime.utcnow().isoformat() + "Z",
        'published_at': data['modified_time'],
        'content': {
            'text': data['content'],
            'summary': None
        },
        'metadata': {
            'created_time': data['created_time'],
            'modified_time': data['modified_time'],
            'owner': data['owner'],
            'last_modified_by': data['last_modified_by'],
            'word_count': len(data['content'].split())
        }
    }


def main():
    parser = argparse.ArgumentParser(description='구글 독스 수집')
    parser.add_argument('--doc-id', required=True, help='구글 독스 문서 ID')
    parser.add_argument('--output-dir', default='.reference/raw/gdocs', help='저장 디렉토리')
    args = parser.parse_args()

    creds = get_credentials()
    if not creds:
        print(json.dumps({
            "error": "Google API 인증 정보가 없습니다.",
            "help": "python setup_credentials.py --gdocs-credentials /path/to/credentials.json 으로 설정하세요."
        }))
        sys.exit(1)

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    result = {
        'collected_at': datetime.utcnow().isoformat() + "Z",
        'doc_id': args.doc_id,
        'success': False
    }

    try:
        data = fetch_gdocs(args.doc_id, creds)
        unified_data = convert_to_unified_schema(data)

        # 저장
        output_file = output_dir / f"{args.doc_id}.yaml"
        with open(output_file, 'w', encoding='utf-8') as f:
            yaml.dump(unified_data, f, allow_unicode=True, default_flow_style=False, sort_keys=False)

        result['success'] = True
        result['title'] = data['title']
        result['file'] = str(output_file)

    except Exception as e:
        result['error'] = str(e)

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
