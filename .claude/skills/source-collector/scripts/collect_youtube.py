#!/usr/bin/env python3
"""
YouTube 채널 영상을 수집하여 .reference/raw/youtube/에 저장

기존 youtube-collector 스킬의 collect_videos.py를 래핑하여
source-collector 통합 스키마에 맞게 저장합니다.

Usage:
    python collect_youtube.py --channel-handle @channelname --output-dir .reference/raw/youtube
    python collect_youtube.py --all --output-dir .reference/raw/youtube

Requirements:
    pip install google-api-python-client youtube-transcript-api pyyaml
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
    print(json.dumps({
        "error": "pyyaml이 설치되어 있지 않습니다.",
        "install": "pip install pyyaml"
    }))
    sys.exit(1)

# youtube-collector 스크립트 경로
YOUTUBE_COLLECTOR_PATH = Path(__file__).parent.parent.parent / "youtube-collector" / "scripts"


def load_api_key():
    """YouTube API 키 로드 (youtube-collector와 동일한 위치)"""
    config_dir = Path.home() / ".config" / "youtube-collector"
    config_file = config_dir / "config.yaml"

    if config_file.exists():
        try:
            with open(config_file, 'r') as f:
                config = yaml.safe_load(f)
                return config.get('api_key')
        except Exception:
            pass

    return os.environ.get('YOUTUBE_API_KEY')


def convert_to_unified_schema(video_data: dict, channel_handle: str) -> dict:
    """YouTube 데이터를 통합 스키마로 변환"""
    return {
        'source_type': 'youtube',
        'source_id': video_data.get('video_id'),
        'title': video_data.get('title'),
        'url': video_data.get('url'),
        'collected_at': datetime.utcnow().isoformat() + "Z",
        'published_at': video_data.get('published_at'),
        'content': {
            'text': video_data.get('transcript', {}).get('text'),
            'summary': None
        },
        'metadata': {
            'channel_handle': channel_handle,
            'channel_id': video_data.get('channel_id'),
            'duration': video_data.get('duration'),
            'thumbnail': video_data.get('thumbnail'),
            'description': video_data.get('description'),
            'transcript': {
                'available': video_data.get('transcript', {}).get('available', False),
                'language': video_data.get('transcript', {}).get('language')
            }
        }
    }


def main():
    parser = argparse.ArgumentParser(description='YouTube 채널 영상 수집')
    parser.add_argument('--channel-handle', help='채널 핸들 (@username)')
    parser.add_argument('--channel-id', help='채널 ID (UC...)')
    parser.add_argument('--all', action='store_true', help='channels.yaml의 모든 채널')
    parser.add_argument('--output-dir', default='.reference/raw/youtube', help='저장 디렉토리')
    parser.add_argument('--max-results', type=int, default=10, help='최대 수집 개수')
    parser.add_argument('--channels-file', default='.reference/channels.yaml', help='채널 목록 파일')

    args = parser.parse_args()

    # youtube-collector가 설치되어 있는지 확인
    if not YOUTUBE_COLLECTOR_PATH.exists():
        print(json.dumps({
            "error": "youtube-collector 스킬을 찾을 수 없습니다.",
            "help": "youtube-collector 스킬이 설치되어 있는지 확인해주세요."
        }))
        sys.exit(1)

    # youtube-collector의 모듈 import
    sys.path.insert(0, str(YOUTUBE_COLLECTOR_PATH))

    try:
        from fetch_videos import get_channel_id_from_handle, fetch_videos
        from fetch_transcript import fetch_transcript
        from googleapiclient.discovery import build
    except ImportError as e:
        print(json.dumps({
            "error": "YouTube 관련 모듈을 import할 수 없습니다.",
            "detail": str(e),
            "install": "pip install google-api-python-client youtube-transcript-api"
        }))
        sys.exit(1)

    # API 키 로드
    api_key = load_api_key()
    if not api_key:
        print(json.dumps({
            "error": "YouTube API 키가 설정되지 않았습니다.",
            "help": "python3 .claude/skills/youtube-collector/scripts/setup_api_key.py로 설정해주세요."
        }))
        sys.exit(1)

    # YouTube API 초기화
    youtube = build('youtube', 'v3', developerKey=api_key)

    # 출력 디렉토리 생성
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # 처리할 채널 결정
    channels = []

    if args.all:
        channels_file = Path(args.channels_file)
        if channels_file.exists():
            with open(channels_file, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)
                channels = data.get('channels', []) if data else []
    elif args.channel_handle:
        channel_id = get_channel_id_from_handle(youtube, args.channel_handle)
        if channel_id:
            channels = [{'id': channel_id, 'handle': args.channel_handle}]
    elif args.channel_id:
        channels = [{'id': args.channel_id, 'handle': ''}]

    if not channels:
        print(json.dumps({
            "error": "처리할 채널이 없습니다.",
            "help": "--channel-handle, --channel-id, 또는 --all 옵션을 사용하세요."
        }))
        sys.exit(1)

    # 결과 수집
    results = {
        'collected_at': datetime.utcnow().isoformat() + "Z",
        'output_dir': str(output_dir),
        'channels_processed': 0,
        'videos_collected': [],
        'errors': []
    }

    for channel in channels:
        channel_id = channel.get('id')
        channel_handle = channel.get('handle', '').lstrip('@') or channel_id

        try:
            videos = fetch_videos(youtube, channel_id, args.max_results)
            channel_dir = output_dir / channel_handle
            channel_dir.mkdir(parents=True, exist_ok=True)

            for video in videos:
                video_id = video['video_id']
                output_file = channel_dir / f"{video_id}.yaml"

                # 이미 존재하면 스킵
                if output_file.exists():
                    continue

                # 자막 수집
                transcript = fetch_transcript(video_id, 'ko')
                video['transcript'] = transcript
                video['channel_id'] = channel_id

                # 통합 스키마로 변환
                unified_data = convert_to_unified_schema(video, channel_handle)

                # YAML 저장
                with open(output_file, 'w', encoding='utf-8') as f:
                    yaml.dump(unified_data, f, allow_unicode=True, default_flow_style=False, sort_keys=False)

                results['videos_collected'].append({
                    'video_id': video_id,
                    'title': video['title'],
                    'file': str(output_file)
                })

            results['channels_processed'] += 1

        except Exception as e:
            results['errors'].append({
                'channel': channel_handle,
                'error': str(e)
            })

    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
