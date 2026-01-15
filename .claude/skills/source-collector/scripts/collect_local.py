#!/usr/bin/env python3
"""
로컬 파일을 수집하여 .reference/raw/local/에 저장

지원 형식: .md, .txt, .html

Usage:
    python collect_local.py --file /path/to/document.md --output-dir .reference/raw/local
    python collect_local.py --dir /path/to/docs/ --output-dir .reference/raw/local

Requirements:
    pip install pyyaml
"""

import argparse
import hashlib
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

try:
    import yaml
except ImportError:
    print(json.dumps({"error": "pyyaml이 설치되어 있지 않습니다.", "install": "pip install pyyaml"}))
    sys.exit(1)


SUPPORTED_EXTENSIONS = {'.md', '.txt', '.html', '.htm'}


def generate_file_id(file_path: str) -> str:
    """파일 고유 ID 생성"""
    return hashlib.md5(file_path.encode()).hexdigest()[:12]


def extract_title_from_content(content: str, file_name: str) -> str:
    """콘텐츠에서 제목 추출"""
    # Markdown 제목 (#으로 시작)
    match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
    if match:
        return match.group(1).strip()

    # HTML 제목
    match = re.search(r'<title>(.+?)</title>', content, re.IGNORECASE)
    if match:
        return match.group(1).strip()

    match = re.search(r'<h1[^>]*>(.+?)</h1>', content, re.IGNORECASE | re.DOTALL)
    if match:
        return re.sub(r'<[^>]+>', '', match.group(1)).strip()

    # 파일명 사용
    return Path(file_name).stem


def clean_content(content: str, file_type: str) -> str:
    """콘텐츠 정리"""
    if file_type in {'.html', '.htm'}:
        # HTML 태그 제거
        content = re.sub(r'<script[^>]*>.*?</script>', '', content, flags=re.DOTALL | re.IGNORECASE)
        content = re.sub(r'<style[^>]*>.*?</style>', '', content, flags=re.DOTALL | re.IGNORECASE)
        content = re.sub(r'<[^>]+>', '', content)
        content = re.sub(r'\s+', ' ', content).strip()

    return content


def process_file(file_path: Path) -> dict:
    """단일 파일 처리"""
    file_type = file_path.suffix.lower()

    if file_type not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"지원하지 않는 파일 형식: {file_type}")

    # 파일 읽기
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # 파일 정보
    stat = file_path.stat()

    # 제목 추출
    title = extract_title_from_content(content, file_path.name)

    # 콘텐츠 정리
    cleaned_content = clean_content(content, file_type)

    return {
        'source_type': 'local',
        'source_id': f"local_{generate_file_id(str(file_path))}",
        'title': title,
        'url': None,
        'collected_at': datetime.utcnow().isoformat() + "Z",
        'published_at': None,
        'content': {
            'text': cleaned_content,
            'summary': None
        },
        'metadata': {
            'original_path': str(file_path.absolute()),
            'file_name': file_path.name,
            'file_type': file_type,
            'file_size': stat.st_size,
            'modified_time': datetime.fromtimestamp(stat.st_mtime).isoformat()
        }
    }


def main():
    parser = argparse.ArgumentParser(description='로컬 파일 수집')
    parser.add_argument('--file', help='수집할 파일 경로')
    parser.add_argument('--dir', help='수집할 디렉토리 경로')
    parser.add_argument('--output-dir', default='.reference/raw/local', help='저장 디렉토리')
    parser.add_argument('--recursive', action='store_true', help='하위 디렉토리 포함')
    args = parser.parse_args()

    if not args.file and not args.dir:
        print(json.dumps({"error": "--file 또는 --dir 옵션이 필요합니다."}))
        sys.exit(1)

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # 처리할 파일 목록
    files_to_process = []

    if args.file:
        files_to_process.append(Path(args.file))
    elif args.dir:
        dir_path = Path(args.dir)
        if args.recursive:
            for ext in SUPPORTED_EXTENSIONS:
                files_to_process.extend(dir_path.rglob(f"*{ext}"))
        else:
            for ext in SUPPORTED_EXTENSIONS:
                files_to_process.extend(dir_path.glob(f"*{ext}"))

    results = {
        'collected_at': datetime.utcnow().isoformat() + "Z",
        'output_dir': str(output_dir),
        'files_processed': 0,
        'files_collected': [],
        'errors': []
    }

    for file_path in files_to_process:
        try:
            if not file_path.exists():
                results['errors'].append({'file': str(file_path), 'error': '파일이 존재하지 않습니다.'})
                continue

            unified_data = process_file(file_path)

            # 저장
            file_id = generate_file_id(str(file_path))
            output_file = output_dir / f"{file_id}.yaml"

            with open(output_file, 'w', encoding='utf-8') as f:
                yaml.dump(unified_data, f, allow_unicode=True, default_flow_style=False, sort_keys=False)

            results['files_processed'] += 1
            results['files_collected'].append({
                'original': str(file_path),
                'title': unified_data['title'],
                'file': str(output_file)
            })

        except Exception as e:
            results['errors'].append({'file': str(file_path), 'error': str(e)})

    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
