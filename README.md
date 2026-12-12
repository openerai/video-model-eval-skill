# 비디오 모델 종합 평가 · video-model-eval v2.4.0

T2V·I2V·R2V·V2V의 테스트 설계부터 원본 영상 관찰, 오류 진단, 반복 비교, 채택률·실질 비용 기반 도입 판정까지 연결하는 한국어 스킬입니다. 스킬 자체가 영상을 생성하거나 자동 채점하지는 않습니다. 통합 라이브러리에 과거 관찰 사례를 별도로 보존합니다.

[스킬 본문](skills/video-model-eval/SKILL.md) · [현업 코어 팩](skills/video-model-eval/references/production-pack.md) · [중복·공백 감사](skills/video-model-eval/references/redundancy-audit.md) · [변경 기록](CHANGELOG.md) · [출처와 대조 기록](skills/video-model-eval/references/source-map.md)

## 어떤 장면을 맡기고 어느 구간을 쓸까

- **신모델 검증**은 [제작 목적에 맞는 시험](skills/video-model-eval/references/model-selection.md)을 고르는 데서 시작합니다. [기능 필터](skills/video-model-eval/references/pack-filter.md)로 공통 시험과 모델별 특화 시험을 나눌 수 있습니다.
- **영상이 있다면** [장면 검토](skills/video-model-eval/references/visual-review.md)로 의도가 읽히는 순간과 편집에서 잃는 정보를 확인합니다. [실제 사례](skills/video-model-eval/references/applied-lessons.md)에는 시작과 끝만 보면 놓치는 카메라 방향 전환, 겹친 블록, 코트의 매듭과 잘린 발, 클로즈업 밖의 신발을 담았습니다.
- **새 현장 시험** [FP-01~06](skills/video-model-eval/references/field-probes.json)에는 초점 연출, 직선 이동, 두 제품 구분, 멀티숏, 화면 밖 한국어 대사, 컷을 건너뛴 소품 수정이 있습니다. 모두 실행 전 설계입니다.

```text
$video-model-eval로 두 모델의 가방 광고 테스트를 골라줘.
둘 다 시작 이미지를 받고 B만 참조 두 장을 받아. 공통 시험과 B 전용 시험을 나눠줘.
이미 올린 영상은 잠금쇠와 손잡이가 가림 뒤에 유지되는지, 어느 구간을 쓸 수 있는지 봐줘.
```

## Video Editing 평가

[영상 편집 실전 과제와 한·영 프롬프트](skills/video-model-eval/references/video-editing.md) · 단일 원본 수정 4종과 다중 소스 타임라인 편집 2종. 원본과 출력의 대응 시각, 변경 대상, 보존 결과, 사용 가능한 구간을 기록합니다.

## 크리에이터 비교 테스트 22선

[영문·한글 프롬프트와 판정 기준](skills/video-model-eval/references/Creator-Video-Tests-22-EN-KR.md)

| 선택 | 항목 |
|---|---|
| 기본 01–08 | 애니 액션, 한국어 인터뷰, 세럼 광고, 클로즈업 연기, 재킷 변신, FPV 추격, 유리 딸기 ASMR, 캐릭터 재연출 |
| 확장 09–14 | 안무 전이, 3컷 대화, 웹툰 변환, 첫·끝 프레임, 영상 연장, 소녀와 백호 |
| 심화 15–22 | 포털 반사광, 석상 파괴, 순차 지시 이행, 복합 카메라, 렌즈 A/B, 열두 피규어, 인물·공간 동시 보존, 돌리 줌 |

첫 공개 비교에는 01–05, 고급 제작 비교에는 15·17·18·20·21을 추천합니다. 각 테스트에서 지원하는 입력 방식을 확인하고, 같은 파일과 같은 언어로 비교합니다.

## 활용 범위

| 작업 | 포함 내용 |
|---|---|
| 도입 판정 | 용도별 고정 팩 8트랙(스모크·광고·서사·시네마 납품·숏폼·뮤직비디오·V2V·오디오), 시험 계약 양식, 생성 초·파일럿·예산 사전 추정, 차별력 설계(파일럿→승격→확인) |
| 현업 기준 | 감독 파이프라인(키프레임→납품), 대사 3층 판정과 프레임 오프셋, 라벨·고유색·권리 게이트, 예산 배분·중단 규칙 |
| 테스트 설계 | 핵심 능력 1개·보조 최대 2개, 진단/제작/스트레스, 통과 조건과 실패 징후 |
| 입력 준비 | 첫 프레임 이미지 프롬프트, 참조 역할/슬롯/우선순위, 동일 파일 비교 |
| 기술 QC | 실제 길이·해상도·FPS, 검은 화면·프레임 고착·장면 전환 후보, 중복 프레임, 라우드니스, I2V 0프레임 정합, 콘택트 시트·세이프 존 |
| 실제 영상 평가 | 정상 속도 전체 재생, 오류 타임코드(19개 코드), 실무 축 0~4점·N/A |
| 물리·판타지 | 대상/사건 기본 조건과 핵심 물리 조건, 허용한 판타지 규칙 분리 |
| 반복 비교 | 모든 시도 기록, 성공 횟수·중앙값·범위·분모, 채택률·채택 초·실효 초당 비용·판정·후반 분·납품 게이트·p50/p90, 블라인드 리뷰 묶음 |
| 공식 벤치마크 | VBench·VBench++·VBench 2.0·PhyWorldBench의 실행 경로와 범위/해석 주의점 |

실무 축은 지시 이행, 시간 일관성, 움직임, 접촉, 물리, 연기, 카메라/공간, 시각 품질, 참조 충실도, 오디오의 기본 10축과 화면 문자·립싱크 동기·컷 간 연속성의 선택 3축이고, V2V 계열에는 편집 이행·원본 보존 두 축을 따로 씁니다. 납품 적합성(fps·중복 프레임·무요청 문자·권리 등 D1~D7)은 점수가 아니라 게이트로 따로 기록합니다. 미지원·미확인·입력 결함·실행 오류·미실행·미관찰을 0점으로 바꾸지 않습니다. 핵심 조건 실패는 높은 미학 점수로 상쇄하지 않고, 핵심 통과와 제작 채택을 구분합니다.

## 사용 예시

스킬 폴더 전체를 지원하는 에이전트의 스킬 디렉터리에 설치하세요. references·assets·scripts가 서로 상대 경로로 연결되어 있으므로 SKILL.md만 복사하지 마세요.

```text
$video-model-eval로 새로 나온 모델을 우리 광고 작업에 써도 되는지 판단하고 싶어.
스모크와 광고 트랙으로 3회씩, 두 모델 비교 기준 예상 비용부터 알려줘. 아직 생성은 하지 마.
```

```text
$video-model-eval로 새 모델의 I2V 테스트 5개를 설계해줘.
10초, 9:16. 첫 프레임 이미지 프롬프트도 각각 제공해줘.
진단 2개, 제작 2개, 스트레스 1개로 하고 아직 생성은 하지 마.
```

```text
$video-model-eval로 첨부한 원본 영상들을 비교해줘.
같은 입력·프롬프트로 모델별 3회씩 생성했어.
기술 QC, 핵심 통과 횟수, 오류 타임코드, 채택률과 초당 비용을 정리해줘.
```

목적이 정해지지 않은 새 프롬프트 세트의 기본 설계값은 10초·9:16·5개입니다. 실제 모델/플랫폼의 지원 여부를 공식 문서에서 확인한 뒤 조건을 확정합니다. 설명은 한국어, 생성 프롬프트는 영어입니다(크리에이터·한영 요청과 한영 비교 시험은 두 언어 제공). 프롬프트 요청만으로 유료 생성이나 외부 업로드를 시작하지 않습니다.

## 도구

```bash
# 팩·검색·비용 추정·중복 점검 (Node.js)
node skills/video-model-eval/scripts/find_tests.cjs --list-packs
node skills/video-model-eval/scripts/find_tests.cjs --source field --compact
node skills/video-model-eval/scripts/find_tests.cjs --pack ad-product --capabilities t2v,i2v,r2v --max-refs 2 --compact --estimate
node skills/video-model-eval/scripts/find_tests.cjs --pack narrative --compact --estimate --repeats 3 --models 2 --price-per-second 0.12 --budget 300
node skills/video-model-eval/scripts/find_tests.cjs --check-ids MASTER:V-T049,MASTER:V-T020

# 기술 QC (ffmpeg·ffprobe)
python skills/video-model-eval/scripts/qc_video.py clip.mp4 --expect-duration 10 --expect-size 1080x1920 --contact-sheet sheet.jpg --safe-zone
python skills/video-model-eval/scripts/qc_video.py hop1.mp4 --compare-first-frame start.png --last-frame hop2-start.png

# 블라인드 리뷰 묶음
python skills/video-model-eval/scripts/blind_pack.py videos/*.mp4 --out review --key private/key.json --strip-metadata

# 수동 판정 검증·집계 (Python 표준 라이브러리)
python skills/video-model-eval/scripts/summarize_eval.py evaluation.json --validate-only
python skills/video-model-eval/scripts/summarize_eval.py evaluation.json --format md --output summary.md

# 메타데이터·지정 시점 프레임
python skills/video-model-eval/scripts/inspect_video.py video.mp4 --frames-dir frames --times 2.95 6 --neighbors 2 --output evidence.json
```

[기록 규약](skills/video-model-eval/references/comparison-records.md)을 읽고 [평가 템플릿](skills/video-model-eval/assets/evaluation-template.json)에 실제 실행만 추가하세요. [단일 실행 행 템플릿](skills/video-model-eval/assets/run-record-template.json)은 미실행 상태로 제공됩니다. QC 값은 기술 사실이며 품질 점수가 아닙니다. 프레임 추출과 콘택트 시트는 정상 속도 전체 재생을 대신하지 않습니다. **동영상 자동 채점과 공식 벤치마크 실행은 이 도구들의 기능이 아닙니다.**

## 통합 라이브러리

[사용 안내](skills/video-model-eval/references/library-guide.md) · [통합 실행 규약](skills/video-model-eval/references/integrated-protocol.md) · [적용 사례](skills/video-model-eval/references/applied-lessons.md)

| 카탈로그 | 수 | 내용 |
|---|---|---|
| MASTER | 200 | T2V80/I2V60/R2V40/EXT20, 참조 18개, 프리셋 3종 |
| EV2 | 170 | T2V70/I2V34/R2V30/V2V36, T1~T4 원문 |
| PRD | 19 | 두 세트에 없던 현업 영역: 수정 노트, 프레임 체이닝, 숏-리버스숏, 편집점 핸들, 타이밍, 피부톤, 세이프 존, 한·영 프롬프트, 현장음, UGC, 크로마키, 브랜드 컬러, 팬 저더, 셔터감, 노출 펌핑, 의류 로고, 빠른 발화, 컷 간 의상, 크로스 포맷 크롭. 모든 항목에 차별 포인트 |
| FIELD | 6 | 새로 설계한 연출·보존·제어 시험과 한 가지 변수만 바꾸는 대조 조건 |
| 적용 기록 | 86 | 연결 영상 85편의 과거 판정 255건과 거절 1건. 미지원 4칸은 별도 기록. 영상 파일 미포함 |

MASTER·EV2·PRD의 389개 레코드와 FIELD 6개에는 목적이 겹치는 사례가 있습니다. 원문 아카이브 두 종은 설치 대상이 아닌 `archive-legacy/`에 보존합니다. 대신 [감사](skills/video-model-eval/references/redundancy-audit.md)에서 중복 묶음 11개·저가치 항목 11개·원문 모순 4건과 광고 구도 정정 1건을 표시했고, 검색 도구가 직접 고른 세트의 충돌을 알려 줍니다. 일반 비교는 관찰 중심, 명시적 벤치마크는 0~4 수치 기록입니다. EV2의 1~5 척도·자동 탈락 규칙과 혼합하지 않습니다.

## 연구 자료와의 관계

VBench의 차원 분리, VBench++의 입력/확장 트랙, VBench 2.0의 인체·제어·창의성·물리·상식, PhyWorldBench의 물리 조건 판정을 참고했습니다. 사용자가 제공한 프로젝트 지침에 맞춰 새로 작성한 실무 스킬이며 연구 코드·데이터셋·가중치를 재배포하지 않습니다. PRD 시험과 채택·비용 집계는 현업 요구에 맞춘 자체 확장입니다.

- [VBench](https://github.com/Vchitect/VBench)
- [VBench 2.0](https://vchitect.github.io/VBench-2.0-project/)
- [PhyWorldBench](https://research.nvidia.com/labs/cosmos-lab/phyworldbench/)
- Skills Directory 두 항목과 저자 원본의 대응, 특정 논문에 종속된 조건의 제외 사유는 [출처 대조](skills/video-model-eval/references/source-map.md)에 기록했습니다.

수동 0~4점은 공식 VBench 점수가 아닙니다. 공식 평가기 결과는 버전·프로토콜·원본 JSON을 별도로 보존합니다. 임의 영상 일부 차원 평가를 전체 공식 점수로 보고하지 않습니다.

## 검증

```bash
python skills/video-model-eval/scripts/test_summarize_eval.py   # 집계기 34개
python skills/video-model-eval/scripts/test_inspect_video.py    # 표시 시각·가변 FPS 등 4개
python skills/video-model-eval/scripts/test_media_tools.py      # QC·블라인드 6개 (ffmpeg 없으면 건너뜀)
node skills/video-model-eval/scripts/test_find_tests.cjs        # 카탈로그·팩 무결성과 검색
```

집계기 테스트는 합성 기록으로 가중치·N/A 분모·핵심 게이트·미관찰·프레임 한계·부분 관찰·조건 변경·수치 범위·중복 ID·관찰 범위·타임코드·빈 결과·미확인 설정·미실행 시도 수, 그리고 채택률·채택 초 병합·비용 단위 혼합·채택 0초·핵심 실패 채택·잘못된 결정·V2V 축 제한·확장 오류 코드·템플릿 결합·모델 나란히 보기·한국어 표를 확인합니다. 미디어 테스트는 ffmpeg로 만든 합성 클립에서 길이·검은 화면·고착·장면 전환·중복 프레임·무음·0프레임 SSIM·덮어쓰기 거절·원본 대응·블라인드 코드와 메타데이터 제거를 확인합니다. 카탈로그 테스트는 PRD 필수 필드·프롬프트 해시·참조 ID, 팩의 모든 ID 실재·트랙 내 중복 묶음 금지·추정 계산을 확인합니다. 이 검증은 스킬과 도구의 동작 검증이며 특정 비디오 모델의 성능 검증이 아닙니다.

## 젠스파크 v2.0.0 제안과의 관계

2.1.0은 젠스파크가 만든 v2.0.0 분석본을 파일 단위로 검증해 장점(차별력 설계·감독 파이프라인·비용 수율·오디오 3층·커머스 권리 게이트·text/sync/continuity 축·판별 포인트·아카이브 격리)을 반영한 판입니다. 젠스파크본의 변경 기록 중 실제 파일에 없는 항목, 집계기와 맞지 않는 축 체계, 입력 프롬프트가 빠진 메뉴, 의미 중복 항목은 들이지 않았습니다. 근거는 [감사 7절](skills/video-model-eval/references/redundancy-audit.md)에 있습니다.
