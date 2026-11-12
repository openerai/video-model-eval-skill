# 공식 평가 도구 연결

이 파일은 실행 경로 안내다. 이 스킬은 VBench/PhyWorldBench를 번들하거나 자동 설치하지 않으며, 아래 도구를 실제 실행했다고 주장하지 마라. 모델 가중치·GPU·패키지·원본 프롬프트·파일 명명 규칙을 먼저 확인하라. 실행 요청과 허가된 자원 범위가 있을 때만 다운로드/평가하라.

## 실행 전에 고정할 것

- 저장소 URL·commit SHA, 설치 버전·환경, 평가 가중치 파일 및 해시.
- 공식 프로토콜/사용자 영상/부분 차원, 원본 프롬프트·입력 suite 버전.
- 생성 설정·횟수·시드·자동 보강·원본 영상 해시.
- 각 차원의 샘플링·전처리, 평가자/모델 버전, 명령·실행 로그·원본 JSON.
- 네트워크/메모리/비용/실패를 확인하라. 키는 환경/보안 설정으로 관리하고 코드·기록·저장소에 넣지 마라.

## VBench 기본 평가

[공식 README](https://github.com/Vchitect/VBench#usage)를 기준으로 현재 버전의 지원 목록을 재확인하라. 확인 시점의 custom_input 지원은 다음 7개다: subject_consistency, background_consistency, motion_smoothness, dynamic_degree, aesthetic_quality, imaging_quality, temporal_flickering.

설치된 공식 저장소 루트에서 임의 영상의 한 차원을 평가하는 예:

```bash
python evaluate.py --dimension subject_consistency --videos_path /absolute/path/videos --mode=custom_input
```

결과는 `VBench custom_input / subject_consistency`로 보고하라. 공식 suite 전체 성능이라고 쓰지 마라. 기본 공식 집계는 차원별 정규화 후 품질/의미 가중치를 적용하므로 임의 평균으로 대체하지 마라. temporal_flickering에서 공식 정적 영상 필터링과 제외 대상을 보존하라. 매끄러움·일관성이 높아도 동작 생략이 없는지 별도 관찰하라.

## VBench-I2V / VBench-Long / Trustworthiness

[I2V 문서](https://github.com/Vchitect/VBench/tree/master/vbench2_beta_i2v)의 실제 입력 suite와 평가별 데이터를 따르라. 사용자 공통 조건의 동일 파일 원칙과 공식 I2V의 해상도/크롭 suite 선택은 서로 다른 프로토콜이므로 혼합하지 마라. 장기/신뢰성은 저장소의 해당 하위 문서를 확인해 별도 실행하라. 평가하지 않은 트랙을 완료로 표시하지 마라.

## VBench 2.0

[구현 문서](https://github.com/Vchitect/VBench/tree/master/VBench-2.0) 확인 시 임의 영상 지원은 **Human_Anatomy, Human_Identity, Human_Clothes, Diversity, Multi-View_Consistency**다. 일반 영상에 나머지 13개가 모두 지원된다고 가정하지 마라. 다른 차원은 공식 suite/메타데이터 요구 또는 현재 구현의 추가 지원을 확인하라.

공식 저장소의 `VBench-2.0` 디렉터리에서:

```bash
python evaluate.py --dimension Human_Anatomy --videos_path /absolute/path/videos --output_path evaluation_results/Human_Anatomy --mode=custom_input
```

Diversity는 확인 시점에 프롬프트당 **최소 20개 영상**, `prompt-index.mp4`(0~19)를 요구한다. 일반 비교의 3회 반복을 여기에 대신 쓰지 마라. Diversity/Multi-View_Consistency의 폴더 분리 요구를 확인하라. 이 다섯 차원만 실행했으면 전체 18개/공식 Total Score를 만들지 마라.

## PhyWorldBench

[공식 저장소](https://github.com/g-jing/phy-world-bench)의 원본 prompt/standard JSON, 프레임 샘플링, 평가 코드, 분석 코드를 맞춰라. 표준 suite는 350개 시나리오에 세 가지 프롬프트 변형을 갖는 1,050개 프롬프트다. Event/Physics-Enhanced/Detailed Narrative는 난도 층과 다르다.

원본 도구는 프레임 추출→MLLM 판정→기본/핵심 조건 분석 경로를 제공한다. 실제 사용 전 API 구성·샘플 수·judge 프롬프트·컨텍스트 문구를 확인하라. 계정 인증값을 원본의 예시처럼 소스에 직접 쓰지 마라.

대상/사건 조건, 물리 핵심 조건, 두 조건을 모두 만족하는 비율을 별도로 보고하라. 샘플 프레임 판정에는 순간적인 접촉/관통을 놓치는 한계가 있으므로 원본 재생과 충돌하면 둘 다 보존하라. 원본 suite가 아닌 새 제작 장면은 `PhyWorldBench-inspired manual protocol`로 표시하라.

## 보고 규칙

공식 도구 원본 score·range·정규화·유효 표본·누락을 보존하라. 공식 전처리를 바꿨다면 변경 조건으로 보고하라. 실행하지 못했으면 `미실행`, 설치/파싱 실패면 `기술 실패`다. 관찰 기반 추정치를 빈 공식 점수에 채우지 마라.
