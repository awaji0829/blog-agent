#!/usr/bin/env python3
"""
RSS 피드에서 기사를 수집하여 .reference/raw/rss/에 저장

Usage:
    python collect_rss.py --feed-url "https://example.com/feed.xml" --output-dir .reference/raw/rss
    python collect_rss.py --all --output-dir .reference/raw/rss --config .reference/config.yaml

Requirements:
    pip install feedparser pyyaml requests
"""

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

try:
    import feedparser
except ImportError:
    print(json.dumps({
        "error": "feedparser가 설치되어 있지 않습니다.",
        "install": "pip install feedparser"
    }))
    sys.exit(1)

try:
    import yaml
except ImportError:
    print(json.dumps({
        "error": "pyyaml이 설치되어 있지 않습니다.",
        "install": "pip install pyyaml"
    }))
    sys.exit(1)

try:
    import requests
except ImportError:
    print(json.dumps({
        "error": "requests가 설치되어 있지 않습니다.",
        "install": "pip install requests"
    }))
    sys.exit(1)


def clean_html(text: str) -> str:
    """HTML 태그 제거"""
    if not text:
        return ""
    clean = re.sub(r'<[^>]+>', '', text)
    clean = re.sub(r'\s+', ' ', clean).strip()
    return clean


def get_feed_name(feed_url: str, feed_title: str = None) -> str:
    """피드 이름 생성"""
    if feed_title:
        name = re.sub(r'[^\w\s-]', '', feed_title.lower())
        name = re.sub(r'[-\s]+', '-', name).strip('-')
        return name[:50]
    parsed = urlparse(feed_url)
    domain = parsed.netloc.replace('www.', '')
    return domain.replace('.', '-')


def generate_article_id(entry) -> str:
    """기사 고유 ID 생성"""
    if hasattr(entry, 'id') and entry.id:
        return hashlib.md5(entry.id.encode()).hexdigest()[:12]
    content = (entry.get('link', '') + entry.get('title', '')).encode()
    return hashlib.md5(content).hexdigest()[:12]


def parse_date(date_str: str) -> str:
    """날짜를 ISO 8601 형식으로 변환"""
    if not date_str:
        return None
    try:
        import email.utils
        parsed = email.utils.parsedate_to_datetime(date_str)
        return parsed.isoformat()
    except Exception:
        return date_str


def fetch_feed(feed_url: str) -> dict:
    """RSS 피드 파싱"""
    headers = {'User-Agent': 'Mozilla/5.0 (compatible; BlogCollector/1.0)'}
    response = requests.get(feed_url, headers=headers, timeout=30)
    response.raise_for_status()
    feed = feedparser.parse(response.content)
    if feed.bozo and not feed.entries:
        raise ValueError(f"피드 파싱 실패: {feed.bozo_exception}")
    return feed


def convert_to_unified_schema(entry, feed_name: str, feed_url: str) -> dict:
    """RSS 항목을 통합 스키마로 변환"""
    content_text = ""
    if hasattr(entry, 'content') and entry.content:
        content_text = entry.content[0].get('value', '')
    elif hasattr(entry, 'summary'):
        content_text = entry.summary
    elif hasattr(entry, 'description'):
        content_text = entry.description
    content_text = clean_html(content_text)

    categories = []
    if hasattr(entry, 'tags'):
        categories = [tag.term for tag in entry.tags if hasattr(tag, 'term')]

    author = None
    if hasattr(entry, 'author'):
        author = entry.author
    elif hasattr(entry, 'author_detail'):
        author = entry.author_detail.get('name')

    return {
        'source_type': 'rss',
        'source_id': f"{feed_name}_{generate_article_id(entry)}",
        'title': entry.get('title', 'Untitled'),
        'url': entry.get('link'),
        'collected_at': datetime.utcnow().isoformat() + "Z",
        'published_at': parse_date(entry.get('published') or entry.get('updated')),
        'author': author,
        'content': {
            'text': content_text,
            'summary': None
        },
        'metadata': {
            'feed_name': feed_name,
            'feed_url': feed_url,
            'categories': categories
        }
    }


def collect_feed(feed_url: str, output_dir: Path, max_results: int = 20) -> dict:
    """단일 피드 수집"""
    result = {'feed_url': feed_url, 'articles_collected': [], 'skipped': 0, 'errors': []}
    try:
        feed = fetch_feed(feed_url)
        feed_name = get_feed_name(feed_url, feed.feed.get('title'))
        feed_dir = output_dir / feed_name
        feed_dir.mkdir(parents=True, exist_ok=True)

        for entry in feed.entries[:max_results]:
            try:
                article_id = generate_article_id(entry)
                output_file = feed_dir / f"{article_id}.yaml"
                if output_file.exists():
                    result['skipped'] += 1
                    continue

                unified_data = convert_to_unified_schema(entry, feed_name, feed_url)
                with open(output_file, 'w', encoding='utf-8') as f:
                    yaml.dump(unified_data, f, allow_unicode=True, default_flow_style=False, sort_keys=False)
                result['articles_collected'].append({
                    'article_id': article_id,
                    'title': entry.get('title'),
                    'file': str(output_file)
                })
            except Exception as e:
                result['errors'].append({'title': entry.get('title', 'Unknown'), 'error': str(e)})

        result['feed_name'] = feed_name
        result['feed_title'] = feed.feed.get('title')
    except Exception as e:
        result['errors'].append({'feed': feed_url, 'error': str(e)})
    return result


def main():
    parser = argparse.ArgumentParser(description='RSS 피드 수집')
    parser.add_argument('--feed-url', help='RSS 피드 URL')
    parser.add_argument('--all', action='store_true', help='설정 파일의 모든 피드')
    parser.add_argument('--output-dir', default='.reference/raw/rss', help='저장 디렉토리')
    parser.add_argument('--config', default='.reference/config.yaml', help='설정 파일')
    parser.add_argument('--max-results', type=int, default=20, help='피드당 최대 수집 개수')
    args = parser.parse_args()

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    feed_urls = []
    if args.feed_url:
        feed_urls.append(args.feed_url)
    elif args.all:
        config_file = Path(args.config)
        if config_file.exists():
            with open(config_file, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f) or {}
                feed_urls = config.get('sources', {}).get('rss', {}).get('feeds', [])

    if not feed_urls:
        print(json.dumps({"error": "처리할 피드가 없습니다.", "help": "--feed-url 옵션을 사용하세요."}))
        sys.exit(1)

    results = {
        'collected_at': datetime.utcnow().isoformat() + "Z",
        'output_dir': str(output_dir),
        'feeds_processed': 0,
        'total_articles': 0,
        'results': []
    }

    for feed_url in feed_urls:
        result = collect_feed(feed_url, output_dir, args.max_results)
        results['feeds_processed'] += 1
        results['total_articles'] += len(result['articles_collected'])
        results['results'].append(result)

    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
