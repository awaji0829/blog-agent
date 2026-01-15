#!/usr/bin/env python3
"""
API 인증 정보 설정

Usage:
    # 노션 토큰 설정
    python setup_credentials.py --notion-token "secret_xxx"

    # 구글 독스 OAuth 자격증명 설정
    python setup_credentials.py --gdocs-credentials /path/to/credentials.json

    # 현재 설정 확인
    python setup_credentials.py --show

Requirements:
    pip install pyyaml
"""

import argparse
import json
import shutil
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    print(json.dumps({"error": "pyyaml이 설치되어 있지 않습니다.", "install": "pip install pyyaml"}))
    sys.exit(1)


CONFIG_DIR = Path.home() / ".config" / "blog-workflow"
CONFIG_FILE = CONFIG_DIR / "config.yaml"


def load_config() -> dict:
    """설정 파일 로드"""
    if CONFIG_FILE.exists():
        with open(CONFIG_FILE, 'r') as f:
            return yaml.safe_load(f) or {}
    return {}


def save_config(config: dict):
    """설정 파일 저장"""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    with open(CONFIG_FILE, 'w') as f:
        yaml.dump(config, f, default_flow_style=False)


def set_notion_token(token: str):
    """노션 토큰 설정"""
    config = load_config()
    config['notion_token'] = token
    save_config(config)
    print(json.dumps({
        "success": True,
        "message": "Notion 토큰이 설정되었습니다.",
        "config_file": str(CONFIG_FILE)
    }))


def set_gdocs_credentials(credentials_path: str):
    """구글 독스 OAuth 자격증명 설정"""
    source = Path(credentials_path)
    if not source.exists():
        print(json.dumps({
            "error": f"파일을 찾을 수 없습니다: {credentials_path}"
        }))
        sys.exit(1)

    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    dest = CONFIG_DIR / "gdocs_credentials.json"
    shutil.copy(source, dest)

    print(json.dumps({
        "success": True,
        "message": "Google Docs OAuth 자격증명이 설정되었습니다.",
        "credentials_file": str(dest),
        "next_step": "첫 실행시 브라우저에서 Google 로그인이 필요합니다."
    }))


def show_config():
    """현재 설정 표시"""
    config = load_config()

    status = {
        "config_dir": str(CONFIG_DIR),
        "config_file": str(CONFIG_FILE),
        "notion": {
            "configured": bool(config.get('notion_token')),
            "token_preview": config.get('notion_token', '')[:10] + "..." if config.get('notion_token') else None
        },
        "gdocs": {
            "credentials_configured": (CONFIG_DIR / "gdocs_credentials.json").exists(),
            "token_exists": (CONFIG_DIR / "gdocs_token.json").exists()
        }
    }

    print(json.dumps(status, indent=2))


def main():
    parser = argparse.ArgumentParser(description='API 인증 정보 설정')
    parser.add_argument('--notion-token', help='Notion Internal Integration 토큰')
    parser.add_argument('--gdocs-credentials', help='Google OAuth credentials.json 파일 경로')
    parser.add_argument('--show', action='store_true', help='현재 설정 표시')
    args = parser.parse_args()

    if args.show:
        show_config()
    elif args.notion_token:
        set_notion_token(args.notion_token)
    elif args.gdocs_credentials:
        set_gdocs_credentials(args.gdocs_credentials)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
