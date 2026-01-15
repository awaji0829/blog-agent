---
name: source-collector
description: 블로그 리서치를 위한 다양한 소스에서 콘텐츠 수집. YouTube, RSS, 웹페이지, 노션, 구글독스, 로컬파일에서 콘텐츠를 수집하여 .reference/raw/에 저장. /collect 명령어나 리소스 수집 요청시 사용.
---

# Source Collector

블로그 콘텐츠 생성을 위한 다양한 소스에서 리소스를 수집합니다.

## 지원 소스

| 소스 | 명령어 | 설명 |
|------|--------|------|
| YouTube | `/collect youtube @handle` | 유튜브 채널 영상 수집 |
| RSS | `/collect rss <feed-url>` | RSS 피드 기사 수집 |
| Webpage | `/collect webpage <url>` | 웹페이지 콘텐츠 수집 |
| Notion | `/collect notion <page-id>` | 노션 페이지 수집 (API 필요) |
| Google Docs | `/collect gdocs <doc-id>` | 구글독스 수집 (API 필요) |
| Local | `/collect local <path>` | 로컬 파일 처리 |

## 사전 요구사항

### 필수 패키지

```bash
pip install pyyaml requests beautifulsoup4 feedparser
```

### YouTube 수집시 추가 패키지

```bash
pip install google-api-python-client youtube-transcript-api
```

YouTube API 키 설정은 youtube-collector 스킬의 `setup_api_key.py` 사용:
```bash
python3 .claude/skills/youtube-collector/scripts/setup_api_key.py
```

### Notion/Google Docs 수집시

별도 API 인증 설정 필요. `scripts/setup_credentials.py` 참조.

## 사용법

### YouTube 채널 수집

```bash
# 특정 채널 수집
python3 scripts/collect_youtube.py --channel-handle @channelname --output-dir .reference/raw/youtube --max-results 10

# channels.yaml에 등록된 모든 채널 수집
python3 scripts/collect_youtube.py --all --output-dir .reference/raw/youtube
```

### RSS 피드 수집

```bash
# 단일 피드 수집
python3 scripts/collect_rss.py --feed-url "https://example.com/feed.xml" --output-dir .reference/raw/rss

# 설정 파일의 모든 피드 수집
python3 scripts/collect_rss.py --all --output-dir .reference/raw/rss
```

### 웹페이지 수집

```bash
python3 scripts/collect_webpage.py --url "https://example.com/article" --output-dir .reference/raw/webpage
```

### 로컬 파일 처리

```bash
# 단일 파일
python3 scripts/collect_local.py --file "/path/to/document.md" --output-dir .reference/raw/local

# 디렉토리 내 모든 파일
python3 scripts/collect_local.py --dir "/path/to/docs/" --output-dir .reference/raw/local
```

## 데이터 저장 구조

```
.reference/raw/
├── youtube/{channel_handle}/{video_id}.yaml
├── rss/{feed_name}/{article_id}.yaml
├── webpage/{domain}/{page_id}.yaml
├── notion/{page_id}.yaml
├── gdocs/{doc_id}.yaml
└── local/{filename}.yaml
```

## 통합 데이터 스키마

모든 소스의 수집 데이터는 통일된 YAML 스키마를 따릅니다.
상세 스키마: [references/data-schema.md](references/data-schema.md)

```yaml
# 공통 필드
source_type: "youtube|rss|webpage|notion|gdocs|local"
source_id: "고유 식별자"
title: "콘텐츠 제목"
url: "원본 URL (해당시)"
collected_at: "2025-01-15T10:00:00Z"
content:
  text: "본문 텍스트"
  summary: null  # AI가 생성
metadata:
  # 소스별 추가 메타데이터
```

## 워크플로우

1. **수집 실행**: `/collect [source] [target]` 명령으로 콘텐츠 수집
2. **결과 확인**: `.reference/raw/` 폴더에 YAML 파일 생성됨
3. **다음 단계**: `/extract-insights`로 인사이트 추출 진행

## 에러 처리

| 상황 | 안내 메시지 |
|------|------------|
| API 키 미설정 | "API 키가 필요합니다. setup 스크립트를 실행해주세요." |
| 네트워크 오류 | "네트워크 연결을 확인해주세요." |
| 파싱 실패 | "콘텐츠를 파싱할 수 없습니다. URL을 확인해주세요." |
| 권한 없음 | "접근 권한이 없습니다. 인증을 확인해주세요." |
