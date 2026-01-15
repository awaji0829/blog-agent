---
description: 다양한 소스에서 콘텐츠 수집 (youtube, rss, webpage, notion, gdocs, local)
argument-hint: [source-type] [target]
allowed-tools: Bash(python3:*)
---

# 콘텐츠 수집

source-collector 스킬을 사용하여 지정된 소스에서 콘텐츠를 수집합니다.

## 사용법

```
/collect youtube @channelhandle    # YouTube 채널
/collect rss https://feed.url      # RSS 피드
/collect webpage https://page.url  # 웹페이지
/collect notion page-id            # 노션 페이지
/collect gdocs doc-id              # 구글 독스
/collect local /path/to/file       # 로컬 파일
```

## 인자

- 소스 타입: $1
- 대상 (URL, ID, 경로): $2

## 실행

소스 타입에 따라 적절한 수집 스크립트를 실행하세요:

**YouTube:**
```bash
python3 .claude/skills/source-collector/scripts/collect_youtube.py --channel-handle "$2" --output-dir .reference/raw/youtube --max-results 10
```

**RSS:**
```bash
python3 .claude/skills/source-collector/scripts/collect_rss.py --feed-url "$2" --output-dir .reference/raw/rss
```

**Webpage:**
```bash
python3 .claude/skills/source-collector/scripts/collect_webpage.py --url "$2" --output-dir .reference/raw/webpage
```

**Notion:**
```bash
python3 .claude/skills/source-collector/scripts/collect_notion.py --page-id "$2" --output-dir .reference/raw/notion
```

**Google Docs:**
```bash
python3 .claude/skills/source-collector/scripts/collect_gdocs.py --doc-id "$2" --output-dir .reference/raw/gdocs
```

**Local:**
```bash
python3 .claude/skills/source-collector/scripts/collect_local.py --file "$2" --output-dir .reference/raw/local
```

## 결과

- 수집된 콘텐츠는 `.reference/raw/{source-type}/` 폴더에 YAML 파일로 저장됩니다.
- 수집 결과를 JSON으로 출력하여 사용자에게 보고합니다.
- 에러 발생시 적절한 안내 메시지를 제공합니다.

## 다음 단계

수집이 완료되면 `/extract-insights` 명령으로 인사이트 추출을 진행할 수 있습니다.
