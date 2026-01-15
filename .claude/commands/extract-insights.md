---
description: 수집된 콘텐츠에서 인사이트 추출
---

# 인사이트 추출

insight-extractor 서브에이전트를 사용하여 `.reference/raw/` 폴더의 수집된 콘텐츠를 분석하고 블로그 주제로 발전시킬 인사이트를 추출합니다.

## 실행

insight-extractor 서브에이전트를 호출하여 다음 작업을 수행하세요:

1. `.reference/raw/` 폴더의 모든 YAML 파일을 읽습니다
2. 각 콘텐츠에서 의미 있는 신호를 식별합니다
3. 인사이트를 구조화하여 `.reference/insights/` 폴더에 저장합니다

## 결과

- 저장 위치: `.reference/insights/{YYYY-MM-DD}-insights.yaml`
- 각 인사이트에는 id, title, signal, potential_angle, confidence, tags가 포함됩니다
- status는 기본적으로 "pending"으로 설정됩니다

## 다음 단계

인사이트 추출이 완료되면 `/review-insights` 명령으로 인사이트를 검토하고 블로그로 발전시킬 주제를 선정하세요.
