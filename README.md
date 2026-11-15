# 비디오 모델 종합 평가 · video-model-eval

T2V·I2V·R2V·V2V의 테스트 설계부터 원본 영상 관찰, 오류 진단, 반복 비교, 제작 활용 판단까지 연결하는 한국어 스킬입니다. 새로운 모델 성능 측정이나 영상 생성은 수행하지 않으며, 통합 라이브러리에 과거 관찰 사례를 별도 보존합니다.

[스킬 본문](skills/video-model-eval/SKILL.md) · [출처와 대조 기록](skills/video-model-eval/references/source-map.md) · [테스트 예제 8종](skills/video-model-eval/references/test-recipes.md)

## 활용 범위

| 작업 | 포함 내용 |
|---|---|
| 테스트 설계 | 핵심 능력 1개·보조 최대 2개, 진단/제작/스트레스, 통과 조건과 실패 징후 |
| 입력 준비 | 첫 프레임 이미지 프롬프트, 참조 역할/슬롯/우선순위, 동일 파일 비교 |
| 실제 영상 평가 | 정상 속도 전체 재생, 오류 타임코드, 10개 실무 축의 0~4점·N/A |
| 물리·판타지 | 대상/사건 기본 조건과 핵심 물리 조건, 허용한 판타지 규칙 분리 |
| 반복 비교 | 모든 시도 기록, 성공 횟수·중앙값·범위·분모, 조건 차이 분리 |
| 공식 벤치마크 | VBench·VBench++·VBench 2.0·PhyWorldBench의 실행 경로와 범위/해석 주의점 |
| 도구 | JSON 기록 검증·수동 점수 집계, 영상 메타데이터·선택 시점 프레임 추출 |

실무 축은 지시 이행, 시간 일관성, 움직임, 접촉, 물리, 연기, 카메라/공간, 시각 품질, 참조 충실도, 오디오입니다. 미지원·미확인·입력 결함·실행 오류·미실행·미관찰을 0점으로 바꾸지 않습니다. 핵심 조건 실패는 높은 미학 점수로 상쇄하지 않습니다.

## 사용 예시

스킬 폴더 전체를 지원하는 에이전트의 스킬 디렉터리에 설치하거나, 아래 본문과 연결 자료를 함께 참조하세요. references·assets·scripts가 서로 상대 경로로 연결되어 있으므로 SKILL.md만 복사하지 마세요.

```text
$video-model-eval로 새 모델의 I2V 테스트 5개를 설계해줘.
10초, 9:16. 첫 프레임 이미지 프롬프트도 각각 제공해줘.
진단 2개, 제작 2개, 스트레스 1개로 하고 아직 생성은 하지 마.
```

```text
$video-model-eval로 첨부한 원본 영상들을 비교해줘.
같은 입력·프롬프트로 모델별 3회씩 생성했어.
핵심 통과 횟수, 축별 점수, 오류 타임코드와 제작 활용도를 정리해줘.
```

기본 설계값은 10초·9:16·5개입니다. 실제 모델/플랫폼의 지원 여부를 공식 문서에서 확인한 뒤 조건을 확정합니다. 설명은 한국어, 생성 프롬프트는 영어입니다. 프롬프트 요청만으로 유료 생성이나 외부 업로드를 시작하지 않습니다.

## 기록과 도구

[기록 규약](skills/video-model-eval/references/comparison-records.md)을 읽고 [평가 템플릿](skills/video-model-eval/assets/evaluation-template.json)에 실제 실행만 추가하세요. [단일 실행 행 템플릿](skills/video-model-eval/assets/run-record-template.json)은 아직 실행되지 않은 상태로 제공됩니다.

```bash
python skills/video-model-eval/scripts/summarize_eval.py evaluation.json --validate-only
python skills/video-model-eval/scripts/summarize_eval.py evaluation.json --output summary.json
python skills/video-model-eval/scripts/inspect_video.py video.mp4 --output metadata.json
python skills/video-model-eval/scripts/inspect_video.py video.mp4 --frames-dir frames --times 0 2.5 5
```

집계기는 Python 표준 라이브러리만 사용합니다. 영상 확인 도구는 별도 설치된 ffprobe, 프레임 추출 시 ffmpeg를 사용합니다. 프레임 추출은 정상 속도 전체 재생을 대신하지 않습니다. **동영상 자동 채점과 공식 벤치마크 실행은 이 두 스크립트의 기능이 아닙니다.**

## 연구 자료와의 관계

VBench의 차원 분리, VBench++의 입력/확장 트랙, VBench 2.0의 인체·제어·창의성·물리·상식, PhyWorldBench의 물리 조건 판정을 참고했습니다. 사용자가 제공한 프로젝트 지침에 맞춰 새로 작성한 실무 스킬이며 연구 코드·데이터셋·가중치를 재배포하지 않습니다.

- [VBench](https://github.com/Vchitect/VBench)
- [VBench 2.0](https://vchitect.github.io/VBench-2.0-project/)
- [PhyWorldBench](https://research.nvidia.com/labs/cosmos-lab/phyworldbench/)
- Skills Directory 두 항목과 저자 원본의 정확한 대응, 특정 논문에 종속된 조건의 제외 사유는 [출처 대조](skills/video-model-eval/references/source-map.md)에 기록했습니다. 첫 번째 디렉터리 URL은 접근되지 않아 저자의 관련 GitHub 원문을 확인했으며 동일 페이지 내용이라고 단정하지 않았습니다.

수동 0~4점은 공식 VBench 점수가 아닙니다. 공식 평가기 결과는 버전·프로토콜·원본 JSON을 별도로 보존합니다. 임의 영상 일부 차원 평가를 전체 공식 점수로 보고하지 않습니다.

## 검증

```bash
python skills/video-model-eval/scripts/test_summarize_eval.py
```

합성 기록으로 14개 회귀 검증을 수행했습니다: 가중치·N/A 분모·핵심 게이트·미관찰·프레임 한계·부분 관찰·조건 변경·수치 범위·중복 ID·전체 관찰 범위·타임코드·빈 결과·미확인 설정·미실행 시도 수. 합성 테스트 패턴 영상으로 메타데이터/프레임 추출과 잘못된 시점 거절도 확인했습니다. 이 검증은 스킬과 도구의 동작 검증이며 특정 비디오 모델의 성능 검증이 아닙니다.

## 통합 라이브러리 · 2026-11-15

[사용 안내](skills/video-model-eval/references/library-guide.md) · [통합 실행 규약](skills/video-model-eval/references/integrated-protocol.md) · [적용 사례](skills/video-model-eval/references/applied-lessons.md)

MASTER 200개와 EV2 본문 170개를 원문 ID별로 검색할 수 있습니다. 두 세트의 의미 중복은 아직 합치지 않았으며 370개 고유 테스트라고 주장하지 않습니다. 실제 비교 보고서의 86개 active 레코드와 연결 영상 85편의 과거 관찰을 별도로 포함했습니다. 영상 파일 자체는 포함하지 않습니다.

일반 비교는 관찰 중심, 명시적 벤치마크는 0~4 수치 기록입니다. v2의 1~5 척도·자동 탈락 규칙과 혼합하지 않습니다. 위 기존 도구 검증 기록은 이전 버전 기록이며 이번 검증 결과는 Git 커밋에서 확인합니다.

통합 검색 검증: `node skills/video-model-eval/scripts/test_find_tests.cjs`. 카탈로그 수·고유 ID·입력 모드·프롬프트 추출·85편의 로컬 연결 포인터·검색 필터·잘못된 옵션 처리를 검증합니다.
