# 현업 코어 팩과 도입 판정 · 팩 v1.1.0

"이 모델 우리 작업에 써도 되나?"에 답하는 절차다. 카탈로그에서 매번 다른 항목을 고르면 분기 재측정이나 신모델 비교가 같은 시험이 아니게 된다. 그래서 용도별 선택 목록을 [production-pack.json](production-pack.json)에 고정했다. 프롬프트 원문은 각 카탈로그(MASTER·EV2·PRD)에 있고, 팩은 ID만 참조한다.

## 트랙 고르기

| 트랙 | 항목 수 | 언제 |
|---|---|---|
| `smoke` 도입 스모크 | 8 | 새 모델·버전이 나왔을 때 첫 관문. 모드별 기본기 |
| `ad-product` 광고·제품 파이널 | 14 | 제품 형태·라벨·고유색, 의류 로고, 세로·크로스 포맷, UGC |
| `narrative` 드라마·영화 서사 | 13 | 커버리지·컷 간 의상 연속성·연기·롱테이크 드리프트 |
| `cinema-delivery` 시네마·납품 규격 | 8 | 24fps 팬 저더, 셔터감, 노출 펌핑, 핸들, 체이닝 |
| `shortform` SNS·숏폼 | 8 | 세이프 존, 루프, 한국어 프롬프트, 공유 매력 |
| `music-performance` 뮤직비디오·퍼포먼스 | 9 | 비트 타이밍, 안무, 악기, 립싱크 |
| `post-v2v` 후반·V2V | 11 | 편집 이행과 비대상 보존, 연장, 합성 소스 |
| `audio` 네이티브 오디오 | 7 | 음성·효과음 생성, 화면 안팎의 음원, 동작과 소리의 관계 |

목록과 예상 비용은 검색 도구로 바로 뽑는다.

```text
node scripts/find_tests.cjs --list-packs
node scripts/find_tests.cjs --pack narrative --compact
node scripts/find_tests.cjs --pack narrative --capabilities t2v,i2v,r2v,multishot --max-refs 2 --compact --estimate
node scripts/find_tests.cjs --pack ad-product --estimate --repeats 3 --models 2 --price-per-second 0.12 --budget 300
```

[모델과 경로](model-selection.md)에 맞춰 8개 트랙 중 하나를 고른다. 고정 팩의 원래 ID와 순서는 유지한다. `--capabilities`를 쓰면 확인한 기능에 맞는 [부분집합](pack-filter.md)을 고른다. 보고서에는 `capability_subset`과 선택·제외 ID를 남긴다. 기능 누락은 미확인으로 두고 미지원이 확인된 때만 `unsupported`로 기록한다.

`--estimate`는 길이×클립 수×반복×모델 수를 계산하고 첫 회 비용을 따로 표시한다. 고정 팩은 기존 EV2 10초 가정을 유지한다. 부분집합은 원문의 명시된 길이를 반영하며 `--budget`과 단가를 주면 예비비 15%를 남기고 가능한 전체 반복 횟수로 제한한다. 생성은 사용자가 요청한 범위에서만 진행한다.

광고 팩의 MASTER:V-R030은 무릎부터 어깨까지 잡으면서 신발을 모두 보이도록 요구한다. 과거 원문은 보존하고 실무용으로는 [구도 정정](redundancy-audit.md)을 적용한 V-R030@1.1로 따로 기록한다. 팩 출력의 `redundancy_check.conflicts`에 수정 제안이 나온다.

## 한 번의 도입 심사 흐름

1. **계약**: `decision_template.questions`에 답해 납품물·수정 허용·초당 비용 상한·납기·게이트를 적는다. `suggested_initial_gates`와 `budget_rules`는 제안일 뿐이므로 합의한 값만 기록한다.
2. **조건 잠금**: 모델·정확한 버전·경로(공식 API·중계 서비스)·확인일을 기록한다. 같은 모델이라도 경로마다 기본값이 다르다.
3. **스모크**에서는 모드별 기본 동작과 입력 문제를 확인한다. 첫 실패가 입력 결함인지, 지원 조건 차이인지, 관찰된 품질 문제인지 구분하고 납품 필수 항목은 유지한다.
4. **용도 트랙**의 기본 반복은 3회다. 같은 시드 반복은 재현성을 점검한다. 변동성은 서로 다른 시드 또는 독립 무작위 실행으로 살핀다.
5. **공통 납품 검사**는 `delivery_checks` D1~D7에 pass/fail/not_checked로 남긴다. `scripts/qc_video.py`의 이상 신호를 원본에서 확인한다. D4는 [프로젝트의 음향 허용치](localization-audio.md)를 적용하고 D7은 [권리와 상업 이용](commerce-brand.md)을 따로 확인한다.
6. **관찰과 판정**은 [시각 검토](visual-review.md)를 따른다. 핵심 조건은 pass/fail/not_observed로 표시한다. 채택 결정과 사용 구간, 검토·후반 시간을 함께 기록하고 자료가 부족하면 결정은 비워 둔다.
7. **집계**: `summarize_eval.py`가 핵심 통과율과 별도로 채택률, 채택 초, 실효 초당 비용, 채택 초당 판정·후반 분, 납품 게이트 실패 수, 생성 시간 p50/p90을 낸다. `--format md`로 한국어 표를 만든다.
8. **판정 문장**: 트랙별로 "바로 사용 / 짧은 구간 활용 / 보정 전제 / 보류" 중 하나와 근거 테스트 ID, 게이트 결과, 미평가 범위를 쓴다. 모델 전체 순위 한 줄로 줄이지 않는다.

## 채택 결정 기준

| decision | 뜻 | 채택률에 |
|---|---|---|
| keep | 손대지 않고 쓴다(`usable_ranges_s`에 전체 사용 구간 기록) | 포함 |
| trim | 일부 구간만 잘라 쓴다(`usable_ranges_s` 필수) | 포함 |
| fix | 리터치·합성·보정 후 쓸 수 있다 | 별도 집계 |
| reject | 재생성이 필요하다 | 제외 |

핵심 통과와 채택은 다르다. 시험 조건은 실패했지만 다른 용도로 쓸 수 있는 클립은 `kept_despite_core_fail`로, 납품 게이트를 통과하지 못했는데 채택한 클립은 `kept_despite_delivery_fail`로 따로 드러난다. fix와 reject의 경계는 [감독 파이프라인](director-pipeline.md)의 "재생성과 후반 중 무엇이 싼가"를 따른다.

## 팩 관리

- 팩 항목을 바꾸면 `version`을 올리고 이전 판 결과와 같은 표에 섞지 않는다(1.0.0 → 1.1.0에서 시네마·납품 트랙 신설, ad-product·narrative·audio에 항목 추가).
- 같은 중복 묶음(`redundancy_clusters`)에서 두 개 이상 고르지 않는다. 직접 고른 세트는 `--check-ids`로 충돌을 확인한다.
- 반복해서 모두 통과하거나 실패한 항목은 [차별력 설계](discrimination-design.md)를 따라 별도 변형을 검토한다. 납품 필수 조건은 모델 간 결과가 같아도 남긴다.
- `low_value` 항목은 목적이 분명할 때만 넣고, `conflicts` 항목은 수정본을 새 버전 ID로 만들어 쓴다. 근거는 [중복·공백 감사](redundancy-audit.md)에 있다.
