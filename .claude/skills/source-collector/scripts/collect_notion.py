#!/usr/bin/env python3
"""
노션 페이지를 수집하여 .reference/raw/notion/에 저장

Usage:
    python collect_notion.py --page-id "page-uuid" --output-dir .reference/raw/notion

Requirements:
    pip install notion-client pyyaml

Setup:
    1. https://www.notion.so/my-integrations 에서 Internal Integration 생성
    2. python setup_credentials.py --notion-token "your-token"
    3. 수집할 페이지에 Integration 연결 (페이지 > ... > Connections > 추가)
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
    from notion_client import Client
except ImportError:
    print(json.dumps({"error": "notion-client가 설치되어 있지 않습니다.", "install": "pip install notion-client"}))
    sys.exit(1)


def load_notion_token() -> str:
    """노션 토큰 로드"""
    # 환경 변수
    token = os.environ.get('NOTION_TOKEN')
    if token:
        return token

    # 설정 파일
    config_file = Path.home() / ".config" / "blog-workflow" / "config.yaml"
    if config_file.exists():
        with open(config_file, 'r') as f:
            config = yaml.safe_load(f) or {}
            return config.get('notion_token')

    return None


def extract_text_from_blocks(blocks: list) -> str:
    """블록에서 텍스트 추출"""
    texts = []

    for block in blocks:
        block_type = block.get('type')

        if block_type in ['paragraph', 'heading_1', 'heading_2', 'heading_3', 'bulleted_list_item', 'numbered_list_item', 'quote', 'callout']:
            rich_text = block.get(block_type, {}).get('rich_text', [])
            text = ''.join([t.get('plain_text', '') for t in rich_text])
            if text:
                if block_type.startswith('heading'):
                    level = block_type[-1]
                    texts.append(f"{'#' * int(level)} {text}")
                elif block_type in ['bulleted_list_item', 'numbered_list_item']:
                    texts.append(f"- {text}")
                elif block_type == 'quote':
                    texts.append(f"> {text}")
                else:
                    texts.append(text)

        elif block_type == 'code':
            code = block.get('code', {})
            rich_text = code.get('rich_text', [])
            text = ''.join([t.get('plain_text', '') for t in rich_text])
            language = code.get('language', '')
            texts.append(f"```{language}\n{text}\n```")

        elif block_type == 'divider':
            texts.append("---")

    return '\n\n'.join(texts)


def fetch_notion_page(notion: Client, page_id: str) -> dict:
    """노션 페이지 수집"""
    # 페이지 메타데이터
    page = notion.pages.retrieve(page_id=page_id)

    # 제목 추출
    title = "Untitled"
    properties = page.get('properties', {})
    if 'title' in properties:
        title_prop = properties['title']
        if title_prop.get('title'):
            title = ''.join([t.get('plain_text', '') for t in title_prop['title']])
    elif 'Name' in properties:
        name_prop = properties['Name']
        if name_prop.get('title'):
            title = ''.join([t.get('plain_text', '') for t in name_prop['title']])

    # 블록 내용 수집
    blocks_response = notion.blocks.children.list(block_id=page_id)
    blocks = blocks_response.get('results', [])

    # 페이지네이션 처리
    while blocks_response.get('has_more'):
        blocks_response = notion.blocks.children.list(
            block_id=page_id,
            start_cursor=blocks_response.get('next_cursor')
        )
        blocks.extend(blocks_response.get('results', []))

    content = extract_text_from_blocks(blocks)

    return {
        'page_id': page_id,
        'title': title,
        'content': content,
        'url': page.get('url'),
        'created_time': page.get('created_time'),
        'last_edited_time': page.get('last_edited_time'),
        'created_by': page.get('created_by', {}).get('id'),
        'last_edited_by': page.get('last_edited_by', {}).get('id'),
        'parent': page.get('parent', {})
    }


def convert_to_unified_schema(data: dict) -> dict:
    """통합 스키마로 변환"""
    return {
        'source_type': 'notion',
        'source_id': data['page_id'],
        'title': data['title'],
        'url': data['url'],
        'collected_at': datetime.utcnow().isoformat() + "Z",
        'published_at': data['last_edited_time'],
        'content': {
            'text': data['content'],
            'summary': None
        },
        'metadata': {
            'created_time': data['created_time'],
            'last_edited_time': data['last_edited_time'],
            'created_by': data['created_by'],
            'last_edited_by': data['last_edited_by'],
            'parent_type': data['parent'].get('type'),
            'parent_id': data['parent'].get(data['parent'].get('type', ''), {})
        }
    }


def main():
    parser = argparse.ArgumentParser(description='노션 페이지 수집')
    parser.add_argument('--page-id', required=True, help='노션 페이지 ID')
    parser.add_argument('--output-dir', default='.reference/raw/notion', help='저장 디렉토리')
    args = parser.parse_args()

    token = load_notion_token()
    if not token:
        print(json.dumps({
            "error": "Notion API 토큰이 설정되지 않았습니다.",
            "help": "python setup_credentials.py --notion-token 'your-token' 또는 NOTION_TOKEN 환경변수를 설정하세요."
        }))
        sys.exit(1)

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    result = {
        'collected_at': datetime.utcnow().isoformat() + "Z",
        'page_id': args.page_id,
        'success': False
    }

    try:
        notion = Client(auth=token)
        data = fetch_notion_page(notion, args.page_id)
        unified_data = convert_to_unified_schema(data)

        # 저장
        output_file = output_dir / f"{args.page_id}.yaml"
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
