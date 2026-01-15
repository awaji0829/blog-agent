---
name: publisher
description: 블로그 글을 노션/구글독스로 발행. /publish 명령시 사용.
---

# Publisher

완성된 블로그 글을 노션 또는 구글독스로 발행합니다.

## 사전 설정

```bash
# 인증 설정
python3 scripts/setup_credentials.py --notion-token "your-token"
python3 scripts/setup_credentials.py --gdocs-credentials /path/to/credentials.json
```

## 사용법

```bash
# 노션 발행
python3 scripts/publish_notion.py --file ".reference/drafts/topic.md"

# 구글독스 발행
python3 scripts/publish_gdocs.py --file ".reference/drafts/topic.md"
```
