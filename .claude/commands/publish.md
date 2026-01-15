---
description: 노션 또는 구글독스로 발행
argument-hint: [topic-slug] [notion|gdocs]
allowed-tools: Bash(python3:*)
---

publisher 스킬을 사용하여 최종 글을 발행합니다.

대상: $1 (topic-slug)
목적지: $2 (notion 또는 gdocs)

**Notion 발행:**
```bash
python3 .claude/skills/publisher/scripts/publish_notion.py --file ".reference/drafts/$1.md" --output-dir .reference/published
```

**Google Docs 발행:**
```bash
python3 .claude/skills/publisher/scripts/publish_gdocs.py --file ".reference/drafts/$1.md" --output-dir .reference/published
```
