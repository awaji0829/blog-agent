#!/usr/bin/env python3
"""
웹페이지 콘텐츠를 수집하여 .reference/raw/webpage/에 저장

Usage:
    python collect_webpage.py --url "https://example.com/article" --output-dir .reference/raw/webpage

Requirements:
    pip install requests beautifulsoup4 pyyaml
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
    import requests
except ImportError:
    print(json.dumps({"error": "requests가 설치되어 있지 않습니다.", "install": "pip install requests"}))
    sys.exit(1)

try:
    from bs4 import BeautifulSoup
except ImportError:
    print(json.dumps({"error": "beautifulsoup4가 설치되어 있지 않습니다.", "install": "pip install beautifulsoup4"}))
    sys.exit(1)

try:
    import yaml
except ImportError:
    print(json.dumps({"error": "pyyaml이 설치되어 있지 않습니다.", "install": "pip install pyyaml"}))
    sys.exit(1)


def generate_page_id(url: str) -> str:
    """페이지 고유 ID 생성"""
    return hashlib.md5(url.encode()).hexdigest()[:12]


def extract_metadata(soup: BeautifulSoup, url: str) -> dict:
    """메타데이터 추출"""
    metadata = {'domain': urlparse(url).netloc}

    # Open Graph 메타데이터
    og_tags = ['og:title', 'og:description', 'og:image', 'og:type', 'og:site_name']
    for tag in og_tags:
        element = soup.find('meta', property=tag)
        if element:
            key = tag.replace('og:', 'og_')
            metadata[key] = element.get('content')

    # Twitter 카드
    twitter_tags = ['twitter:title', 'twitter:description', 'twitter:image']
    for tag in twitter_tags:
        element = soup.find('meta', attrs={'name': tag})
        if element:
            key = tag.replace('twitter:', 'twitter_')
            metadata[key] = element.get('content')

    # 기타 메타
    desc = soup.find('meta', attrs={'name': 'description'})
    if desc:
        metadata['meta_description'] = desc.get('content')

    keywords = soup.find('meta', attrs={'name': 'keywords'})
    if keywords:
        metadata['meta_keywords'] = [k.strip() for k in keywords.get('content', '').split(',')]

    # 발행일 추출 시도
    date_meta = soup.find('meta', property='article:published_time')
    if date_meta:
        metadata['published_time'] = date_meta.get('content')

    return metadata


def extract_content(soup: BeautifulSoup) -> str:
    """본문 콘텐츠 추출"""
    # 불필요한 요소 제거
    for element in soup.find_all(['script', 'style', 'nav', 'header', 'footer', 'aside', 'noscript']):
        element.decompose()

    # article 태그 우선 탐색
    article = soup.find('article')
    if article:
        return article.get_text(separator='\n', strip=True)

    # main 태그
    main = soup.find('main')
    if main:
        return main.get_text(separator='\n', strip=True)

    # 일반적인 콘텐츠 컨테이너
    for selector in ['div.content', 'div.post-content', 'div.entry-content', 'div.article-body']:
        content = soup.select_one(selector)
        if content:
            return content.get_text(separator='\n', strip=True)

    # body 전체
    body = soup.find('body')
    if body:
        return body.get_text(separator='\n', strip=True)

    return soup.get_text(separator='\n', strip=True)


def fetch_webpage(url: str) -> dict:
    """웹페이지 수집"""
    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }

    response = requests.get(url, headers=headers, timeout=30)
    response.raise_for_status()

    # 인코딩 처리
    response.encoding = response.apparent_encoding

    soup = BeautifulSoup(response.text, 'html.parser')

    # 제목 추출
    title = None
    og_title = soup.find('meta', property='og:title')
    if og_title:
        title = og_title.get('content')
    if not title:
        title_tag = soup.find('title')
        if title_tag:
            title = title_tag.get_text(strip=True)
    if not title:
        h1 = soup.find('h1')
        if h1:
            title = h1.get_text(strip=True)
    title = title or 'Untitled'

    # 메타데이터 추출
    metadata = extract_metadata(soup, url)

    # 본문 추출
    content = extract_content(soup)

    return {
        'title': title,
        'content': content,
        'metadata': metadata
    }


def convert_to_unified_schema(url: str, data: dict) -> dict:
    """통합 스키마로 변환"""
    domain = urlparse(url).netloc.replace('www.', '')

    return {
        'source_type': 'webpage',
        'source_id': f"{domain.replace('.', '-')}_{generate_page_id(url)}",
        'title': data['title'],
        'url': url,
        'collected_at': datetime.utcnow().isoformat() + "Z",
        'published_at': data['metadata'].get('published_time'),
        'content': {
            'text': data['content'],
            'summary': None
        },
        'metadata': data['metadata']
    }


def main():
    parser = argparse.ArgumentParser(description='웹페이지 수집')
    parser.add_argument('--url', required=True, help='수집할 웹페이지 URL')
    parser.add_argument('--output-dir', default='.reference/raw/webpage', help='저장 디렉토리')
    args = parser.parse_args()

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    result = {
        'collected_at': datetime.utcnow().isoformat() + "Z",
        'url': args.url,
        'success': False
    }

    try:
        data = fetch_webpage(args.url)
        unified_data = convert_to_unified_schema(args.url, data)

        # 도메인별 폴더 생성
        domain = urlparse(args.url).netloc.replace('www.', '').replace('.', '-')
        domain_dir = output_dir / domain
        domain_dir.mkdir(parents=True, exist_ok=True)

        # 파일 저장
        page_id = generate_page_id(args.url)
        output_file = domain_dir / f"{page_id}.yaml"

        with open(output_file, 'w', encoding='utf-8') as f:
            yaml.dump(unified_data, f, allow_unicode=True, default_flow_style=False, sort_keys=False)

        result['success'] = True
        result['title'] = data['title']
        result['file'] = str(output_file)
        result['content_length'] = len(data['content'])

    except Exception as e:
        result['error'] = str(e)

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
