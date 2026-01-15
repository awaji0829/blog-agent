---
description: 블로그 콘텐츠 파이프라인 현황 확인
---

# 블로그 파이프라인 현황

현재 블로그 콘텐츠 생성 파이프라인의 상태를 확인합니다.

## 확인 항목

다음 폴더들의 콘텐츠 상태를 확인하고 보고하세요:

### 1. 수집된 리소스 (`.reference/raw/`)

각 소스 타입별 수집된 콘텐츠 개수:
- `.reference/raw/youtube/` - YouTube 영상
- `.reference/raw/rss/` - RSS 기사
- `.reference/raw/webpage/` - 웹페이지
- `.reference/raw/notion/` - 노션 페이지
- `.reference/raw/gdocs/` - 구글 독스
- `.reference/raw/local/` - 로컬 파일

### 2. 추출된 인사이트 (`.reference/insights/`)

- 총 인사이트 파일 개수
- 각 파일 내 인사이트 개수 및 상태 (pending/selected/rejected)

### 3. 심화 리서치 (`.reference/research/`)

- 완료된 리서치 주제 목록

### 4. 글 개요 (`.reference/outlines/`)

- 작성된 개요 목록 및 상태 (draft/review/approved)

### 5. 글 초안 (`.reference/drafts/`)

- 작성된 초안 목록 및 상태 (draft/review/final)

## 출력 형식

```
## 블로그 파이프라인 현황

### 1. 수집된 리소스
| 소스 | 개수 | 최근 수집일 |
|------|------|------------|
| YouTube | X개 | YYYY-MM-DD |
| RSS | X개 | YYYY-MM-DD |
...

### 2. 인사이트
- 총 X개 인사이트
- 선정됨: X개
- 대기중: X개

### 3. 리서치 완료
- topic-a
- topic-b

### 4. 개요 작성 완료
- topic-a (approved)
- topic-b (review)

### 5. 초안 작성 완료
- topic-a (final)

## 다음 추천 액션
- [현재 단계에서 수행할 수 있는 액션 제안]
```

## 다음 추천 액션 기준

- 수집된 리소스가 있고 인사이트가 없으면 → `/extract-insights`
- 선정된 인사이트가 있고 리서치가 없으면 → `/deep-research [topic]`
- 리서치가 있고 개요가 없으면 → `/outline [topic]`
- 승인된 개요가 있고 초안이 없으면 → `/write-draft [topic]`
- final 초안이 있으면 → `/publish [topic] [dest]`
