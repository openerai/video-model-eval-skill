# 비교·실행 기록과 집계 규약

## 기록의 단위

동일 모델 버전·플랫폼·입력 역할·프롬프트·길이·화면비·해상도·FPS·오디오·보강·후처리 조건에서 반복하라. 수정 프롬프트와 입력 보정은 새 condition_id/test_id로 기록하라. 시드는 모델 사이 동일 난수 조건을 보장하지 않는다.

모든 시도를 남겨라. 실패한 작업을 삭제하고 재시도를 첫 시도로 기록하지 마라. 최고 결과 외에 중앙값·범위·성공 횟수를 함께 제시하라. 소수 반복은 탐색적 근거다.

| 기록 | 내용 |
|---|---|
| 테스트 | ID·버전·condition_id·핵심/보조 능력·진단/제작/스트레스 |
| 사전 계약 | 기본 조건·핵심 2~4개·실패 징후·가중치·반복 예산 |
| 실행 | 모델 정확한 버전·플랫폼·날짜·시도 ID·작업 ID·원본 prompt |
| 입력 | 실제 파일/슬롯/역할·SHA-256·보정/크롭·입력 순서 |
| 설정 | 길이·비율·해상도·FPS·오디오·시드·자동 보강·모델별 추가값 |
| 자원 | 시간·비용·단위·크레딧·확인 근거(모르면 null) |
| 상태 | 생성/미지원/미확인/입력 결함/오류/거절/타임아웃/미실행 |
| 결과 | 원본 파일·해시·후처리 내역·재시도 연결 |
| 관찰 | 평가자·도구·전체/부분/프레임·관찰 범위·한계·축 점수 |

## JSON 형식

`assets/evaluation-template.json`을 복사해 tests를 채우고 runs에 실제 기록만 추가하라. `assets/run-record-template.json`은 미실행 단일 행의 형식이다. 예시/합성 테스트는 실제 성능 데이터와 분리하라.

루트는 schema_version=1, protocol_id, tests[], runs[]다.

test에는 다음이 필요하다:

- test_id(고유), version, condition_id, layer(diagnostic/production/stress).
- primary_axis와 weights(핵심 포함 1~3축, 양의 가중치), planned_repeats.
- `required_conditions`에 2~4개의 고유 조건 ID와 설명을 넣는다. `objects`와 `event`는 기본 판정 전용이므로 조건 ID로 재사용하지 않는다.
- condition: 아래 11개 필드가 정확히 필요하다.

| condition 필드 | 값 |
|---|---|
| input_mode | T2V/I2V/R2V/FLF2V/extend/V2V/motion_transfer/multishot/audio |
| track | common/optimized/extension |
| duration_s | 양수 |
| aspect_ratio | 예: 9:16 |
| resolution | 예: 1080x1920, 미확인은 null |
| fps | 양수 또는 미확인 null |
| audio | true/false/미확인 null |
| auto_enhance | off/on/forced/unknown |
| postprocess | 원본은 none, 그 외 구체적으로 기록 |
| prompt_en | 실제 전달한 영문 프롬프트 |
| inputs | file·role·slot·sha256 목록. T2V는 []. I2V·R2V·FLF2V·V2V·extend·motion_transfer에는 입력 기록이 필요하다. FLF2V의 시작·끝 파일은 두 슬롯에 따로 적는다. 루프는 같은 파일을 두 슬롯에 쓸 수 있다. V2V 원본의 역할은 source_video다. |

run에는 run_id(고유), test_id, model(버전 포함), platform, date, status가 필요하다. 그 외 시드·모델별 generation_settings·시간·비용·로그·입출력 해시·공식 문서 URL을 추가 보존하라. **공식 점수는 이 파일의 axes에 넣지 말고 별도 원본 파일로 링크하라.**

생성된 run에는 video, actual_condition(실제 사용한 전체 조건), review_status, observation이 필요하다. 미실행/실행 오류의 actual_condition은 실제 확인했을 때만 적고 아니면 null로 하라.

- review_status: reviewed/not_observed.
- `observation`에 method(full_video/partial_video/frames/none), evaluator, ranges_s([[시작초,종료초],…]), limitations를 기록한다. 재생한 구간은 길이가 양수여야 한다. full_video는 실제 영상 전체를 덮어야 한다. frames에는 실제 확인한 표본 시점을 `[[1.2,1.2],[4.8,4.8]]`처럼 적고, 요청 시각만 알면 그 한계를 밝힌다.
- `observation.audio_reviewed`는 소리를 직접 들은 경우에만 true로 둔다. 음성 트랙 존재 여부는 청취 기록과 별개다. 듣지 못한 음성·동기는 `audio`와 `sync`의 score를 null, na_reason을 not_observed로 둔다. 관련 필수 조건에도 not_observed를 남긴다. 단, 대사가 필수인데 원본에 음성 트랙 자체가 없다고 확인했다면 해당 조건은 fail이다. 이때 들리지 않은 대사의 발음이나 동기에 점수를 매기지 않는다. 청취를 false로 표시하면서 점수를 준 기록은 검증에서 거부한다. 청취 여부 필드가 없는 기존 기록은 원본을 보존하고 음성·동기 점수를 통계에서 제외한다.
- reviewed라면 checks에 objects·event와 모든 required_conditions의 ID를 넣고 각각 pass/fail/not_observed로 판정하라.
- axes에는 모든 사전 축을 넣어라. 수치면 score(정수0~4)·evidence, N/A면 score=null·na_reason(unsupported/unverified/not_observed/not_run/input_invalid)를 기록하라.
- errors[]는 start_s·end_s·code·observation과 선택적 hypothesis를 기록하라. 시간을 확인할 수 없으면 두 시점을 null로 두고 timecode_note에 이유를 적어라.
- not_observed 및 비생성 상태에는 수치/통과 판정을 넣지 마라. frames 관찰에는 visual 외의 수치 점수를 넣지 마라. 부분 관찰의 점수는 관찰 범위에서만 해석하라.
- 오류 코드는 ID·BIND·MOTION·CONTACT·PHYS·SPACE·CAMERA·ORDER·REF·AUDIO와 MORPH·TEXT·CROWD·EDIT·JOIN·CUT·TIMING·ART·NEG다. 정의는 [관찰과 채점](observation-scoring.md)에 있다.
- weights에는 기본 10축과 선택 축 `text`·`sync`·`continuity`를 쓸 수 있다(정의는 [능력 맵](capability-map.md)). V2V·extend·motion_transfer 조건에서는 `edit_fidelity`(편집 이행)와 `source_preservation`(비대상 보존)도 쓸 수 있다. 두 편집 축은 서로 상쇄하지 않으며 다른 모드에서는 거부된다. `delivery`는 축이 아니므로 weights에 넣으면 거부된다.

### 채택·비용·시간(선택)

| 필드 | 값 |
|---|---|
| production.decision | keep / trim / fix / reject / null. 전체를 재생하고 검토한 시도에서만 확정한다. 부분 관찰 중 발견한 결함은 checks와 errors에 남긴다. |
| production.usable_ranges_s | 쓸 수 있는 구간 [[시작초,종료초],…]. 영상 길이 안의 양수 구간만 허용한다. keep·trim은 필수, reject·미결정은 빈 목록이다. |
| production.review_minutes / fix_minutes | 판정에 든 분, 보정·후반에 든(또는 예상) 분. 음수 불가, 모르면 null |
| delivery_checks | {"D1": "pass"·"fail"·"not_checked", … "D7"}. 생성된 시도에만. 미학 점수와 섞지 않는 납품 게이트 |
| cost | {"value": 숫자 또는 null, "unit": "USD"·"credits" 등}. 값이 있으면 단위 필수 |
| generation_seconds / queue_seconds | 생성·대기 시간(초) 또는 null |

비용은 실제 청구된 값만 적는다. 추정 단가는 넣지 않는다. 실행 오류·거절도 과금되었다면 그 시도에 비용을 적는다.

## 집계 동작

```bash
python scripts/summarize_eval.py evaluation.json --validate-only
python scripts/summarize_eval.py evaluation.json --output summary.json
```

표준 Python만 사용한다. 테스트·상태·범위·점수·증거·필수 판정·중복 ID·해시 형식을 검증한다. 원본 기록을 수정하지 않는다. 영상은 읽거나 자동 채점하지 않는다. 정규화는 `100×Σ(w×s)/(4×Σw)`이며 수치가 있는 축만 적용한다.

집단은 test_id·model·platform과 실제 조건의 SHA-256으로 나뉜다. 해시에 `actual_condition`, `generation_settings`의 최상위 seed 외 설정, 원문과 다른 `auto_enhance_actual_prompt`가 반영된다. 보강문과 추가 설정이 없으면 기존 해시를 유지한다. 시드만 다른 반복은 한 집단으로 묶인다. 결정성과 임의 시드 변동성을 별도로 비교할 때는 실험별 test_id를 분리한다. 생성 방식과 무관한 작업 ID·비용·시간은 generation_settings 밖에 적는다. 실패한 제출도 확인한 설정은 보존한다. 설정을 모르는 실패가 따로 묶였으면 전체 비용·채택률을 보고할 때 그 시도를 빠뜨리지 않는다.

총점은 적용 축 조합별로 따로 집계하며, 적용 축이 다른 총점끼리 평균내지 않는다. 축별 n·중앙값·최솟값·최댓값, 생성 수·운영 상태별 수, 핵심 pass/fail/미관찰 수를 출력한다. **핵심 성공률 분모는 pass+fail**이다. 미관찰은 숨기지 않고 별도로 표시한다. 핵심 조건 하나라도 fail이면 핵심 실패이며 수치 총점과 독립적이다.

전체 재생을 확인한 시도만 축별 통계와 총점에 넣는다. 부분 재생과 표본 프레임 점수는 `runs[].limited_scores`에 남기며 통계에서 빠진 사유를 `na_reasons`로 집계한다. 핵심 축을 관찰하지 못한 경우 보조 축 점수는 유지하되 핵심 통과와 총점을 보류한다. 부분 관찰에서도 직접 확인한 필수 조건 위반은 실패로 센다. 수치 평가용 집계기이므로 숫자 없이 관찰만 요청된 경우에는 서술형 결과를 사용한다.

각 집단의 `production`에는 납품 게이트(`delivery`: 확인한 시도 수, 실패한 시도 수, 항목별 실패 수, 게이트 실패인데 채택한 수)와 판정·후반 분(`labor_minutes`: 기록한 시도 수, 합계, 채택 초당 분)도 들어간다. 제출 시도 수(generated+오류+타임아웃+거절), 결정별 수, 채택률=(keep+trim)/제출 시도, 채택 초(겹친 구간은 합쳐 계산), fix 수, 핵심 실패인데 채택한 수, 총비용·단위, 실질 초당 비용=총비용/채택 초, 생성 시간 n·p50·p90(최근접 순위)이 들어간다. 생성 영상 중 결정이 하나라도 비어 있으면 채택률과 초당 비용은 null이다. 비용 기록이 빠졌거나 단위가 섞이면 합산하지 않고 이유를 `cost_note`에 남긴다. 채택 초가 0이면 비용 0이 아니라 null(`no_usable_seconds`)이다.

납품 기록이 전부 not_checked인 시도는 `delivery.checked_runs`에서 제외한다. 확인한 항목이 하나라도 있으면 분모에 포함하므로 D1~D7 전부가 검증되었는지는 항목별 원기록으로 확인한다.

같은 테스트·같은 실제 조건을 여러 모델이 공유하면 `comparisons`에 이름순으로 나란히 놓는다. 순위가 아니며 생성 수가 다르면 `equal_generated_counts=false`로 표시된다. `--format md`는 같은 내용을 한국어 표로 쓴다.

```bash
python scripts/summarize_eval.py evaluation.json --format md --output summary.md
```

해상도/FPS/오디오/보강 또는 입력 해시 미확인이 있으면 엄밀한 비교가 성립하지 않는다는 경고를 낸다. 검증기는 문서의 실제 지원 여부, 관찰 진실성, 역할 의미, 이미지의 동일성을 대신 확인하지 않는다. 출력 JSON에는 순위나 모델 종합 우승을 만들지 않는다.

동일 조건 비교를 작성하려면 모델 간 condition_sha256와 적용 축/가중치, 실제 반복 수가 같은지 확인하라. 모델별 파라미터가 달랐으면 generation_settings와 함께 그 차이를 공개하라. 미지원 비율과 미평가 범위는 별도 표로 보여라.
