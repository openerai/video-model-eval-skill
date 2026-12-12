# 통합 라이브러리 사용

카탈로그 전체를 매번 컨텍스트에 넣지 않는다. 용도 팩·입력 모드·핵심 능력·ID로 필요한 항목만 읽는다. 모든 카탈로그 항목은 미실행 설계이며 실제 결과는 별도다.

| 자료 | 용도 |
|---|---|
| [크리에이터 비교 22선](Creator-Video-Tests-22-EN-KR.md) | SNS 제작 장면, 영문·한글 실행 블록, 입력 준비와 관찰 기준. CREATOR:01–22 |
| [Video Editing 평가](video-editing.md) | EDIT-01~06 원본 편집·승인본 수정·광고 조립·J컷, EN/KR 실행 블록 |
| [모델별 선택](model-selection.md) · [기능 필터](pack-filter.md) | 모델별 지원 경로, 비교할 수 있는 공통 조건, 기능에 맞춘 부분집합 |
| [현장 시험 6개](field-probes.json) · [시각 검토](visual-review.md) | 동적 구도·시차·참조 결합·컷·대사·편집을 판별하는 FIELD:FP-01~06 |
| [현업 코어 팩](production-pack.md) · [JSON](production-pack.json) | 용도별 고정 선택 8트랙, 공통 납품 검사 D1~D7, 도입 판정 양식, 중복 묶음·저가치·모순 목록 |
| [MASTER 200](catalog-master-200.json) | 역할별 참조 18개, 평가 조건·실패 징후·영문 프롬프트·입력 준비·A/B 설계, 프리셋 3종 |
| [EV2 170](catalog-v2-170.json) | 물리·퍼포먼스·광학·장르·문자·V2V 편집의 T1~T4 원문 |
| [PRD 19](catalog-production-gap.json) | 위 두 세트에 없던 현업 영역(수정 노트, 체이닝, 숏-리버스숏, 핸들, 타이밍, 피부톤, 세이프 존, 한·영 프롬프트, 현장음, UGC, 크로마키, 브랜드 컬러, 팬 저더, 셔터감, 노출 펌핑, 의류 로고, 빠른 발화, 컷 간 의상, 크로스 포맷 크롭). 모든 항목에 차별 포인트(discriminator) |
| [차별력 설계](discrimination-design.md) · [감독 파이프라인](director-pipeline.md) · [비용과 수율](cost-yield.md) · [대사·립싱크](localization-audio.md) · [커머스·브랜드](commerce-brand.md) | 테스트 거르기, 단계별 판정·납품, 예산·중단 규칙, 오디오 3층 판정, 라벨·권리 게이트 |
| [실제 적용 기록](applied-observations.json) | 과거 15개 항목, 실행 기록 86건, 영상 85편의 카드별 관찰 255건 |
| [적용 사례 읽기](applied-lessons.md) | 카메라/물리/참조/멀티컷/대사 실패를 재시험으로 바꾸는 방법 |
| [중복·공백 감사](redundancy-audit.md) | 어떤 항목이 겹치고, 무엇이 빠졌고, 무엇이 모순인지와 근거 |
| [통합 실행 규약](integrated-protocol.md) | 범위·척도·채택률·V2V·원문 규칙 충돌 해결 |

MASTER의 `source.original_file`은 원래 프로젝트의 출처 경로다. 원문이 없으면 미확보로 남긴다. EV2는 `prompt_en`과 함께 `source_body`의 입력 설명·측정·통과 및 실패 조건을 읽는다. 원문 두 종은 저장소 루트의 `archive-legacy/`에 보관한다.

## 검색 도구

Node.js가 필요하다. 출력은 원본 레코드이며 생성 명령이 아니다.

```text
node scripts/find_tests.cjs --source creator --compact --limit 22
node scripts/find_tests.cjs --source creator --id CREATOR:15
node scripts/find_tests.cjs --source field --compact
node scripts/find_tests.cjs --list-packs
node scripts/find_tests.cjs --pack ad-product --compact
node scripts/find_tests.cjs --pack smoke --capabilities t2v,i2v --compact --estimate
node scripts/find_tests.cjs --pack narrative --estimate --repeats 3 --models 2 --price-per-second 0.12 --budget 300
node scripts/find_tests.cjs --list-presets
node scripts/find_tests.cjs --preset "첫 비교 12개" --compact
node scripts/find_tests.cjs --source all --axis acting --mode I2V --compact
node scripts/find_tests.cjs --source master --mode I2V --query 시차 --limit 3
node scripts/find_tests.cjs --source v2 --mode V2V --query 보존 --limit 5
node scripts/find_tests.cjs --source applied --id K5-03 --limit 6
node scripts/find_tests.cjs --check-ids MASTER:V-T049,MASTER:V-T020,EV2:T2V-06
```

- `--source all`은 master·v2·prd·creator·field 다섯 자료를 검색한다. 과거 실행은 `--source applied`로 구분한다. ID는 `MASTER:V-T001`처럼 접두어를 붙이면 모호하지 않다.
- `--axis`는 MASTER 태그(ACT·ID 등)와 집계 축 이름(acting·temporal 등)을 모두 받는다. EV2 원문에는 축 필드가 없어 제외된다.
- 과거 실행은 원본 기록과 비교 카드에서 확인한 `historical_mode`를 우선한다. 검색용 `mode_inferred`는 T2V 42건, I2V 32건, R2V 12건으로 분류한다.
- `--estimate`는 고정 팩에서 EV2를 10초로 추정한다. `--capabilities`로 고른 부분집합에서는 원문 길이를 우선하고 10초 가정이 남은 항목을 따로 표시한다.
- `--check-ids`는 직접 고른 세트의 중복 묶음 충돌, 저가치 항목, 원문 모순, 없는 ID를 알려 준다.

의미 중복 판정과 프로토콜 선택은 평가자가 한다. 가져온 기존 관찰은 확인용 사례이며 현재 모델 순위·최신 사양·재현 보장이 아니다.
