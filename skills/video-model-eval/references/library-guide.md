# 통합 라이브러리 사용

카탈로그 전체를 매번 컨텍스트에 넣지 않는다. 용도 팩·입력 모드·핵심 능력·ID로 필요한 항목만 읽는다. 모든 카탈로그 항목은 미실행 설계이며 실제 결과는 별도다.

| 자료 | 용도 |
|---|---|
| [크리에이터 비교 22선](Creator-Video-Tests-22-EN-KR.md) | SNS 제작 장면, 영문·한글 실행 블록, 입력 준비와 관찰 기준. CREATOR:01–22 |
| [Video Editing 평가](video-editing.md) | EDIT-01~06 원본 편집·승인본 수정·광고 조립·J컷, EN/KR 실행 블록 |
| [현업 코어 팩](production-pack.md) · [JSON](production-pack.json) | 용도별 고정 선택 7트랙, 공통 납품 검사 D1~D6, 도입 판정 양식, 중복 묶음·저가치·모순 목록 |
| [MASTER 200](catalog-master-200.json) | 역할별 참조 18개, 평가 조건·실패 징후·영문 프롬프트·입력 준비·A/B 설계, 프리셋 3종 |
| [EV2 170](catalog-v2-170.json) | 물리·퍼포먼스·광학·장르·문자·V2V 편집의 T1~T4 원문 |
| [PRD 19](catalog-production-gap.json) | 위 두 세트에 없던 현업 영역(수정 노트, 체이닝, 숏-리버스숏, 핸들, 타이밍, 피부톤, 세이프 존, 한·영 프롬프트, 현장음, UGC, 크로마키, 브랜드 컬러, 팬 저더, 셔터감, 노출 펌핑, 의류 로고, 빠른 발화, 컷 간 의상, 크로스 포맷 크롭). 모든 항목에 차별 포인트(discriminator) |
| [차별력 설계](discrimination-design.md) · [감독 파이프라인](director-pipeline.md) · [비용과 수율](cost-yield.md) · [대사·립싱크](localization-audio.md) · [커머스·브랜드](commerce-brand.md) | 테스트 거르기, 단계별 판정·납품, 예산·중단 규칙, 오디오 3층 판정, 라벨·권리 게이트 |
| [실제 적용 기록](applied-observations.json) | 과거 15개 항목, 86개 active 레코드와 HTML에 연결된 85편의 기존 관찰 |
| [적용 사례 읽기](applied-lessons.md) | 카메라/물리/참조/멀티컷/대사 실패를 재시험으로 바꾸는 방법 |
| [중복·공백 감사](redundancy-audit.md) | 어떤 항목이 겹치고, 무엇이 빠졌고, 무엇이 모순인지와 근거 |
| [통합 실행 규약](integrated-protocol.md) | 범위·척도·채택률·V2V·원문 규칙 충돌 해결 |

MASTER의 source.original_file 경로는 원래 프로젝트의 출처 포인터다. 해당 원문 파일이 이 패키지에 포함되었다는 뜻은 아니다. 원문 미확보를 새 텍스트로 복원하지 않는다. EV2는 source_body에 입력 설명·측정·통과/실패를 그대로 보존한다. 가독성용 prompt_en만 보고 입력/판정 조건을 누락하지 않는다. 원문 두 종은 저장소 루트의 `archive-legacy/`로 옮겼다. 설치·검색 대상이 아닌 보존본이며 실행할 때 읽지 않는다(EV2 원문은 `source_body`와 100% 중복).

## 검색 도구

Node.js가 필요하다. 출력은 원본 레코드이며 생성 명령이 아니다.

```text
node scripts/find_tests.cjs --source creator --compact --limit 22
node scripts/find_tests.cjs --source creator --id CREATOR:15
node scripts/find_tests.cjs --list-packs
node scripts/find_tests.cjs --pack ad-product --compact
node scripts/find_tests.cjs --pack narrative --estimate --repeats 3 --models 2 --price-per-second 0.12 --budget 300
node scripts/find_tests.cjs --list-presets
node scripts/find_tests.cjs --preset "첫 비교 12개" --compact
node scripts/find_tests.cjs --source all --axis acting --mode I2V --compact
node scripts/find_tests.cjs --source master --mode I2V --query 시차 --limit 3
node scripts/find_tests.cjs --source v2 --mode V2V --query 보존 --limit 5
node scripts/find_tests.cjs --source applied --id K5-03 --limit 6
node scripts/find_tests.cjs --check-ids MASTER:V-T049,MASTER:V-T020,EV2:T2V-06
```

- `--source`는 master·v2·prd·applied·all(applied 제외 세 카탈로그). ID는 `MASTER:V-T001`처럼 접두어를 붙이면 모호하지 않다.
- `--axis`는 MASTER 태그(ACT·ID 등)와 집계 축 이름(acting·temporal 등)을 모두 받는다. EV2 원문에는 축 필드가 없어 제외된다.
- 적용 기록의 `mode`가 비어 있는 54건은 입력 키(start_image→I2V, reference_images→R2V, 그 외 T2V)로 `mode_inferred`를 붙여 검색한다. 원본 값은 바꾸지 않았다.
- `--estimate`의 EV2 항목 길이는 원문에 없어 10초로 가정하고 목록으로 표시한다.
- `--check-ids`는 직접 고른 세트의 중복 묶음 충돌, 저가치 항목, 원문 모순, 없는 ID를 알려 준다.

의미 중복 판정과 프로토콜 선택은 평가자가 한다. 가져온 기존 관찰은 확인용 사례이며 현재 모델 순위·최신 사양·재현 보장이 아니다.
