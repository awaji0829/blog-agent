# 통합 데이터 스키마

모든 소스에서 수집된 콘텐츠는 아래 스키마를 따릅니다.

## 공통 스키마

```yaml
# 필수 필드
source_type: "youtube|rss|webpage|notion|gdocs|local"
source_id: "고유 식별자 (video_id, article_id, page_id 등)"
title: "콘텐츠 제목"
collected_at: "2025-01-15T10:00:00Z"  # ISO 8601

# 선택 필드
url: "원본 URL"
author: "작성자"
published_at: "발행일"

# 콘텐츠 본문
content:
  text: |
    본문 텍스트 전체
  summary: null  # AI가 나중에 생성

# 소스별 추가 메타데이터
metadata: {}
```

## 소스별 스키마

### YouTube

```yaml
source_type: "youtube"
source_id: "dQw4w9WgXcQ"  # video_id
title: "영상 제목"
url: "https://youtube.com/watch?v=dQw4w9WgXcQ"
collected_at: "2025-01-15T10:00:00Z"
published_at: "2025-01-10T08:00:00Z"

content:
  text: |
    자막 전체 텍스트
  summary: null

metadata:
  channel_id: "UC..."
  channel_handle: "@channelname"
  channel_title: "채널 이름"
  duration: "PT10M30S"
  thumbnail: "https://i.ytimg.com/vi/..."
  description: "영상 설명"
  transcript:
    available: true
    language: "ko"
```

### RSS

```yaml
source_type: "rss"
source_id: "feed-name_article-hash"
title: "기사 제목"
url: "https://example.com/article/123"
collected_at: "2025-01-15T10:00:00Z"
published_at: "2025-01-14T09:00:00Z"
author: "작성자 이름"

content:
  text: |
    기사 본문
  summary: null

metadata:
  feed_name: "example-blog"
  feed_url: "https://example.com/feed.xml"
  categories: ["technology", "ai"]
  enclosures: []  # 첨부 파일
```

### Webpage

```yaml
source_type: "webpage"
source_id: "example-com_abc123"
title: "페이지 제목"
url: "https://example.com/article/page"
collected_at: "2025-01-15T10:00:00Z"
published_at: null  # 추출 가능시

content:
  text: |
    페이지 본문 (HTML 제거된 텍스트)
  summary: null

metadata:
  domain: "example.com"
  og_title: "Open Graph 제목"
  og_description: "Open Graph 설명"
  og_image: "https://..."
  meta_keywords: ["keyword1", "keyword2"]
```

### Notion

```yaml
source_type: "notion"
source_id: "page-id-uuid"
title: "노션 페이지 제목"
url: "https://notion.so/page-id"
collected_at: "2025-01-15T10:00:00Z"
published_at: "2025-01-10T12:00:00Z"  # last_edited_time

content:
  text: |
    노션 페이지 본문 (블록 텍스트 추출)
  summary: null

metadata:
  workspace: "워크스페이스명"
  parent_type: "database|page|workspace"
  parent_id: "부모 ID"
  created_by: "작성자"
  last_edited_by: "마지막 수정자"
  properties: {}  # 데이터베이스 속성
```

### Google Docs

```yaml
source_type: "gdocs"
source_id: "document-id"
title: "문서 제목"
url: "https://docs.google.com/document/d/..."
collected_at: "2025-01-15T10:00:00Z"
published_at: "2025-01-10T12:00:00Z"  # modifiedTime

content:
  text: |
    문서 본문 텍스트
  summary: null

metadata:
  owner: "소유자 이메일"
  last_modified_by: "마지막 수정자"
  created_time: "생성일"
  word_count: 1500
```

### Local

```yaml
source_type: "local"
source_id: "filename-hash"
title: "파일명 또는 추출된 제목"
url: null
collected_at: "2025-01-15T10:00:00Z"
published_at: null

content:
  text: |
    파일 내용
  summary: null

metadata:
  original_path: "/path/to/file.md"
  file_type: "md|txt|pdf|docx"
  file_size: 12345
  modified_time: "파일 수정 시간"
```

## 인사이트 스키마 (insights/)

```yaml
extracted_at: "2025-01-15T10:00:00Z"
source_refs:
  - source_type: "youtube"
    source_id: "abc123"
    title: "영상 제목"
  - source_type: "rss"
    source_id: "feed_article"
    title: "기사 제목"

insights:
  - id: "insight-001"
    status: "pending|selected|rejected"
    title: "인사이트 제목"
    signal: "발견된 시장 신호/트렌드"
    potential_angle: "블로그 글로 발전시킬 각도"
    confidence: "high|medium|low"
    tags: ["ai", "market-trend", "business-model"]
    source_refs:
      - source_type: "youtube"
        source_id: "abc123"
    selected_at: null  # 선정시 timestamp
    notes: null  # 검토자 메모
```

## 리서치 스키마 (research/)

```yaml
topic: "주제명"
topic_slug: "topic-slug"
insight_ref: "insight-001"
researched_at: "2025-01-15T12:00:00Z"

extended_context:
  market_data:
    - point: "시장 규모 $10B (2024)"
      source: "https://..."
  competitor_analysis:
    - company: "Company A"
      insight: "최근 AI 투자 확대"
  statistics:
    - stat: "전년 대비 30% 성장"
      source: "Industry Report 2024"
  expert_opinions:
    - quote: "이 시장은 2년 내 2배 성장할 것"
      source: "John Doe, CEO of X"
  related_trends:
    - trend: "생성형 AI 도입 가속화"
      relevance: "주제와 직접 연관"

sources:
  - url: "https://..."
    title: "참조 문서 제목"
    accessed_at: "2025-01-15"
```

## 개요 스키마 (outlines/)

Markdown 형식으로 저장. YAML frontmatter 포함:

```markdown
---
topic: "주제명"
topic_slug: "topic-slug"
insight_ref: "insight-001"
research_ref: "topic-slug.yaml"
created_at: "2025-01-15T14:00:00Z"
status: "draft|review|approved"
---

# [글 제목]

## 메타 정보
- 타겟 독자: [독자 정의]
- 핵심 논지: [한 문장 요약]
- 예상 분량: [단어 수]
- 톤앤매너: [formal/conversational/etc]

## 구조

### 1. 서론
- Hook: [독자 관심 유발 포인트]
- 문제 제기: [왜 이 주제가 중요한가]
- 글의 방향: [무엇을 다룰 것인가]

### 2. 본론
#### 2.1 [섹션 제목]
- 핵심 포인트: [설명]
- 근거/예시: [데이터, 사례]

### 3. 결론
- 핵심 요약: [2-3문장]
- 시사점/제안: [독자가 가져갈 것]
```

## 초안 스키마 (drafts/)

Markdown 형식으로 저장. YAML frontmatter 포함:

```markdown
---
topic: "주제명"
topic_slug: "topic-slug"
outline_ref: "topic-slug.md"
created_at: "2025-01-15T16:00:00Z"
status: "draft|review|final"
word_count: 1500
---

# 글 제목

[본문 내용...]
```
