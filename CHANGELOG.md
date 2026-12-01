# 변경 기록

## 2.2.1 — 2026-12-01

- 새로 생성하는 여성 인물의 얼굴은 점·미인점 없이 자연스러운 피부 결을 유지하도록 기본 지침과 크리에이터 02·04·10·14·19·22의 한·영 프롬프트를 수정했다.

## 2.2.0 — 2026-12-01

- 크리에이터 비교용 22개 장면과 영문·한글 프롬프트, 입력 준비, 통과 조건과 실패 징후를 추가했다. 19번은 24mm·85mm를 별도 조건으로 제공한다.
- 스킬 요청 분기와 검색 도구에 크리에이터 세트를 연결했다.

## 2.1.0 — 2026-11-28 (젠스파크 v2.0.0 제안 검증·통합)

### 추가
- 문서 5종: `discrimination-design.md`(차별력·파일럿 규칙), `director-pipeline.md`(키프레임→납품), `cost-yield.md`(실효 초당 비용·예산·중단 규칙), `localization-audio.md`(내용·화자·동기 3층), `commerce-brand.md`(라벨·고유색·권리 게이트). 젠스파크 초안을 검산하고 이 스킬의 도구·시험 ID에 맞춰 고쳐 썼다.
- 선택 채점 축 `text`·`sync`·`continuity`. 기존 10축 기록과 호환.
- 납품 게이트 `delivery_checks` D1~D7(점수 아님), 판정·후반 분 `review_minutes`·`fix_minutes` 집계.
- PRD-13~19: 팬 저더, 셔터감, 노출 펌핑, 의류 로고, 빠른 한국어 발화, 컷 간 의상, 크로스 포맷 크롭. PRD 전 항목에 `discriminator`.
- 팩 1.1.0: `cinema-delivery` 트랙 신설, 광고·서사·오디오 트랙 보강, D7 권리 게이트, 예산·파일럿 규칙.
- `find_tests.cjs --budget`: 파일럿 비용, 예비 15% 뒤 가용 예산, 최대 반복 수.

### 변경
- 원문 아카이브를 `skills/video-model-eval/references/archive/` → 저장소 루트 `archive-legacy/`로 이동(설치·검색 대상 아님).
- 카탈로그 테스트가 고정 숫자 대신 각 카탈로그의 자체 메타데이터와 비교.
- 능력 맵: TEXT→text, AUDIO→audio+sync, JOIN·CUT→continuity.

### 받아들이지 않음
- 젠스파크본의 `temporal`→`identity` 개명(기존 기록 호환 파괴), 메뉴 47종 일괄 편입(의미 중복 28종·입력 프롬프트 누락), `plan_eval.py`(목적 태그 불일치·길이 무시 비용). 근거는 `redundancy-audit.md` 7절.

## 2.0.0 — 2026-11-28 (1차 고도화)
- 전수 감사(`redundancy-audit.md`), PRD 12개, 현업 코어 팩 7트랙, `qc_video.py`, `blind_pack.py`, 집계기 채택률·실효 초당 비용·V2V 축·19개 오류 코드·한국어 리포트, 검색 도구 팩·프리셋·중복 점검.

## 1.1.0 — 2026-11-15
- MASTER 200·EV2 170 카탈로그, 적용 관찰 86레코드 통합. `find_tests.cjs`, `summarize_eval.py` 도입.

## 1.0.0
- 최초 공개. 10축 관찰, 5개 기본 세트, 0~4 채점, 기록 템플릿.
