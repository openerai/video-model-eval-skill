# 확인한 기능으로 시험 팩 좁히기

모델과 플랫폼의 정확한 조합에서 확인한 기능만 쉼표로 나열한다. 여러 모델의 공통 시험에는 기능의 교집합과 가장 작은 참조 상한을 쓴다. 모델별 특화 시험은 모델마다 따로 계산한다.

```text
node scripts/find_tests.cjs --pack smoke --capabilities t2v,i2v --compact --estimate
node scripts/find_tests.cjs --pack narrative --capabilities t2v,i2v,r2v,multishot --max-refs 2 --compact
node scripts/find_tests.cjs --pack audio --capabilities t2v,sfx --compact --estimate
node scripts/find_tests.cjs --pack post-v2v --capabilities edit,extend --compact --estimate --repeats 3 --models 2 --price-per-second 0.12 --budget 50
```

첫 예시는 스모크 8개 중 텍스트 5개와 시작 이미지 2개를 고른다. 세 번째 예시는 종 세 번과 발소리·문소리 시험만 남긴다. 대사와 효과음이 모두 필요한 등대 장면은 제외된다.

## 결과 해석

- `--capabilities`를 생략하면 버전이 고정된 팩과 기존 산식을 사용한다. 옵션을 지정하면 `selection=capability_subset`으로 표시한다. 팩 버전과 원래 수(`original_count`), 선택 수(`count`), 선택한 ID, 기능 목록, 제외 이유를 함께 남긴다. 일부를 실행한 결과는 고정 팩 완주 결과와 구분한다.
- `requirements`에서 각 시험의 필수 기능과 참조 이미지 수를 확인한다. `excluded`의 `missing`은 확인 목록에서 빠진 기능이고 `required_image_refs`는 입력 상한을 넘는 항목에 필요한 장수다. **미확인은 미지원이나 품질 실패를 뜻하지 않는다.** 새 항목의 요건이 불분명할 때도 보류한다.
- `--max-refs`는 한 번의 요청에 동시 입력 가능한 **외형·공간 참조 이미지** 수다. 시작 프레임, 원본 영상, 모션 영상은 따로 센다. `r2v`만 입력하면 1장까지, `--max-refs 0`은 0장으로 계획한다. 상한만으로 참조 기능을 활성화하지 않는다.
- 검색·프리셋·직접 선택에는 이 필터를 쓰지 않는다. 더 넓은 사례는 `--source all`, 새 현장 시험은 `--source field`로 찾는다. 실제 과거 기록은 `--source applied`로 따로 검색한다.

## 기능 키

| 입력 키 | 카탈로그에서 쓰는 같은 뜻의 키 | 확인 범위 |
|---|---|---|
| `t2v` · `i2v` · `r2v` | `text_to_video` · `image_as_first_frame` · `reference_images` | 텍스트 생성 · 첫 프레임 지정 · 외형 참조 |
| `edit` · `extend` · `first_last` | `video_editing` · `video_extension` · `first_and_last_frame` | 원본 편집 · 연장 · 양 끝 이미지 지정 |
| `motion_ref` · `camera_ref` | `motion_reference` · `camera_reference` | 동작 또는 카메라 경로를 영상에서 이전 |
| `multishot` | `native_multishot` | 한 요청에 여러 숏 생성 |
| `speech` · `sfx` · `music` | `native_speech_audio` · `native_action_audio` · `native_music_audio` | 대사 · 동작음 · 음악을 영상과 함께 생성 |
| `dubbing` · `lip_sync` · `outpaint` | 입력 키와 동일 | 번역 더빙 · 입 모양 수정 · 프레임 외부 확장 |
| `region` · `reshoot` | `target_region_binding` · `camera_reshoot` | 편집 영역 지정 · 시점 변경 |

## 해석이 필요한 항목

MASTER와 PRD의 필수 기능을 바탕으로 실제 프롬프트와 판정 조건을 함께 확인했다. EV2는 팩에 들어 있는 ID별로 판단했다. 일부 키는 현재 팩에 대응하는 항목이 없다.

- PRD-02는 첫 프레임을 이어 쓰는 세 번의 I2V다. PRD-03은 참조 3장으로 두 클립을 따로 만든다. PRD-18은 T2V와 네이티브 멀티숏이 함께 필요하다. V-X017은 참조 2장과 네이티브 멀티숏을 요구한다.
- PRD-16은 의상 참조 1장이다. EV2 R2V-08은 사람 1장과 제품 3장이다. R2V-29는 모션 영상만 쓰고 V-X015는 모션 영상과 외형 이미지가 모두 필요하다.
- PRD-05의 박수음은 선택 사항이다. EV2 T2V-23과 V-I050은 눈에 보이는 반응만 검사할 수 있다. 오디오 팩의 I2V-06은 발화까지 들을 수 있는 조건을 고른다. V-X003은 대사 뒤 종소리까지 필수다. EV2 T2V-24는 건반과 음의 대응까지 보려 음악을 포함하고, T2V-57은 암시된 비트만 요구하므로 소리 없이 시각적 리듬만 볼 수 있다. 들을 수 없는 동기는 미관찰로 둔다.
- EV2 V2V-16은 편집·더빙·립싱크, V2V-20은 편집·립싱크, V2V-24는 편집·프레임 외부 확장이 필요하다. V2V-26은 4초 연장이다. V-X002는 V-T008 원본을 먼저 확보해야 한다.

## 비용과 한계

`--estimate`는 선택된 클립의 길이와 개수, 반복 수, 모델 수로 계산한다. 부분집합에서는 EV2에 명시된 숏 길이와 연장분을 반영한다. 동작 이전과 길이를 유지하는 편집은 원본 영상 길이를 쓴다. 근거가 부족해 10초로 둔 항목은 `duration_assumed_10s`에서 확인한다. 고정 팩의 기존 EV2 일괄 10초 추정과 차이가 날 수 있다.

`--budget`과 `--price-per-second`를 함께 주면 기존 예비비 15%를 남긴다. 부분집합에서는 요청한 `requested_repeats` 범위에서 모든 모델과 시험을 같은 횟수로 돌릴 수 있는 `repeats`만 계산한다. 예산이 한 회분에도 못 미치거나 선택 항목이 없으면 `stop_reason`과 함께 파일럿 및 본 시험을 0회로 표시한다. 파일럿은 첫 회의 별도 표시다.

실제 입력 확보, 기능의 동시 사용 가능 여부, 지원 언어·길이·비율·해상도, 최소 청구 단위와 입력 과금은 실행 전에 따로 확인한다. 단가가 다르면 경로별로 계산한다. 이 도구는 모델을 호출하거나 실행 권한을 부여하지 않는다.
