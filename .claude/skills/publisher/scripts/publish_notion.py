#!/usr/bin/env python3
"""
Markdown 파일을 노션 페이지로 발행

Usage:
    python publish_notion.py --file ".reference/drafts/topic.md" --database-id "xxx"

Requirements:
    pip install notion-client pyyaml
"""

import argparse
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

try:
    import yaml
    from notion_client import Client
except ImportError as e:
    print(json.dumps({"error": f"필요한 패키지 설치 필요: {e}", "install": "pip install notion-client pyyaml"}))
    sys.exit(1)


def load_token():
    config_file = Path.home() / ".config" / "blog-workflow" / "config.yaml"
    if config_file.exists():
        with open(config_file, 'r') as f:
            return yaml.safe_load(f).get('notion_token')
    return os.environ.get('NOTION_TOKEN')


def parse_markdown(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # YAML frontmatter 분리
    if content.startswith('---'):
        parts = content.split('---', 2)
        if len(parts) >= 3:
            frontmatter = yaml.safe_load(parts[1])
            body = parts[2].strip()
            return frontmatter, body

    return {}, content


def markdown_to_notion_blocks(markdown):
    """간단한 Markdown to Notion 블록 변환"""
    blocks = []
    lines = markdown.split('\n')

    for line in lines:
        if line.startswith('# '):
            blocks.append({"type": "heading_1", "heading_1": {"rich_text": [{"text": {"content": line[2:]}}]}})
        elif line.startswith('## '):
            blocks.append({"type": "heading_2", "heading_2": {"rich_text": [{"text": {"content": line[3:]}}]}})
        elif line.startswith('### '):
            blocks.append({"type": "heading_3", "heading_3": {"rich_text": [{"text": {"content": line[4:]}}]}})
        elif line.startswith('- '):
            blocks.append({"type": "bulleted_list_item", "bulleted_list_item": {"rich_text": [{"text": {"content": line[2:]}}]}})
        elif line.startswith('---'):
            blocks.append({"type": "divider", "divider": {}})
        elif line.strip():
            blocks.append({"type": "paragraph", "paragraph": {"rich_text": [{"text": {"content": line}}]}})

    return blocks


def main():
    parser = argparse.ArgumentParser(description='노션으로 발행')
    parser.add_argument('--file', required=True, help='발행할 Markdown 파일')
    parser.add_argument('--database-id', help='노션 데이터베이스 ID (선택)')
    parser.add_argument('--parent-page-id', help='부모 페이지 ID (선택)')
    args = parser.parse_args()

    token = load_token()
    if not token:
        print(json.dumps({"error": "Notion 토큰이 설정되지 않았습니다."}))
        sys.exit(1)

    frontmatter, body = parse_markdown(args.file)
    title = frontmatter.get('topic', Path(args.file).stem)
    blocks = markdown_to_notion_blocks(body)

    notion = Client(auth=token)

    try:
        if args.database_id:
            page = notion.pages.create(
                parent={"database_id": args.database_id},
                properties={"Name": {"title": [{"text": {"content": title}}]}},
                children=blocks[:100]  # Notion API 제한
            )
        elif args.parent_page_id:
            page = notion.pages.create(
                parent={"page_id": args.parent_page_id},
                properties={"title": [{"text": {"content": title}}]},
                children=blocks[:100]
            )
        else:
            print(json.dumps({"error": "--database-id 또는 --parent-page-id 필요"}))
            sys.exit(1)

        print(json.dumps({
            "success": True,
            "page_id": page['id'],
            "url": page['url'],
            "title": title
        }))

    except Exception as e:
        print(json.dumps({"error": str(e)}))
        sys.exit(1)


if __name__ == "__main__":
    main()
