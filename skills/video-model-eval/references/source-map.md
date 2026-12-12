# 출처 대조와 채택 범위

확인일: 2026-11-12. 이 스킬은 사용자 프로젝트의 Video Model Evaluation Prompt Generator v2를 바탕으로 새로 작성한 실무 절차다. 참고 스킬/논문의 코드나 프롬프트 세트를 재배포하지 않는다. 출처의 갱신 가능성을 고려해 공식 실행 전 다시 확인하라.

## 제공된 다섯 링크

| 자료 | 확인 경로 | 채택한 관점 / 제한 |
|---|---|---|
| [Skills Directory: vbench-eval-research-skills-pool](https://www.skillsdirectory.com/skills/qhjqhj00-vbench-eval-research-skills-pool) | 디렉터리 페이지 직접 접근 실패. [저자의 원본 vbench-eval](https://github.com/qhjqhj00/research-skills-pool/blob/master/skill-factory/output/vbench-eval/SKILL.md) 확인 | 실험 조건·반복·재현 기록. 해당 원본은 모바일 모델 논문(2507.13343)에 종속되어 있으므로 CFG/스텝/프레임 수를 공통 규칙으로 사용하지 않음. 실패한 페이지와 원본이 동일 내용이라고 단정하지 않음 |
| [Skills Directory: vbench-eval](https://www.skillsdirectory.com/skills/qhjqhj00-vbench-eval) | 페이지의 View source가 [vbench++-eval](https://github.com/qhjqhj00/research-skills-pool/blob/master/skill-factory/output/vbench%2B%2B-eval/SKILL.md)로 연결됨 | 자동 평가·사람 선호의 구분. 페이지의 간단한 평균/2초·8FPS 서술을 모든 모드의 표준으로 채택하지 않음 |
| [VBench 공식 저장소](https://github.com/Vchitect/VBench) | README·I2V README·공식 코드 | 차원별 분리·프롬프트/입력 통제·원본 점수 보존 |
| [VBench 2.0 프로젝트](https://vchitect.github.io/VBench-2.0-project/) | 프로젝트·[논문](https://arxiv.org/abs/2503.21755)·[구현](https://github.com/Vchitect/VBench/tree/master/VBench-2.0) | 인체·제어·창의성·물리·상식. 임의 영상 지원 범위는 구현 문서를 우선 |
| [PhyWorldBench](https://research.nvidia.com/labs/cosmos-lab/phyworldbench/) | 프로젝트·[공식 저장소](https://github.com/g-jing/phy-world-bench)·[논문](https://arxiv.org/abs/2507.13428) | 대상/사건 기본 조건과 물리 핵심 조건 분리, Anti-Physics, 상세도 변형 |

## 검토한 파일 스냅샷

아래 SHA는 파일 blob 식별자이며 저장소 commit SHA가 아니다. 실제 벤치마크 실행 시 별도로 checkout commit을 고정하라.

| 저장소 / 파일 | blob SHA |
|---|---|
| qhjqhj00/research-skills-pool / skill-factory/output/vbench-eval/SKILL.md | 5b6727d27ca7e587c08618001077256e4a8a465c |
| qhjqhj00/research-skills-pool / skill-factory/output/vbench++-eval/SKILL.md | 56616ea9b3cfc2a99c711134065559a63d8c16ae |
| Vchitect/VBench / README.md | 738f1ff9908b3351ba8aefd2edc3384929b0de8a |
| Vchitect/VBench / VBench-2.0/scripts/constant.py | ed922632d86c53f51ae7d1f0fb9a403d69c142e3 |
| g-jing/phy-world-bench / README.md | a8a160430f0d24831917e14fb3562733e053af40 |
| g-jing/phy-world-bench / prompts-with-standard-and-index.json | 03db6bea2bcb130ae3b4bc8adf5c591d46cbf238 |

## 원래 분류

VBench의 기본 16개 차원 식별자는 다음과 같다.

```text
subject_consistency, background_consistency, temporal_flickering,
motion_smoothness, dynamic_degree, aesthetic_quality, imaging_quality,
object_class, multiple_objects, human_action, color, spatial_relationship,
scene, temporal_style, appearance_style, overall_consistency
```

VBench++는 기본 16개만을 뜻하지 않는다. I2V·장기 영상·trustworthiness 확장을 포함한다. I2V의 정체성/배경 입력 충실도와 카메라 제어를 단순 프레임 일관성으로 대체하지 마라.

VBench 2.0의 18개는 다섯 집단으로 묶인다.

| 집단 | 차원 |
|---|---|
| Human Fidelity | Human Anatomy, Human Identity, Human Clothes |
| Controllability | Dynamic Spatial Relationship, Dynamic Attribute, Motion Order Understanding, Human Interaction, Complex Landscape, Complex Plot, Camera Motion |
| Creativity | Diversity, Composition |
| Physics | Mechanics, Thermotics, Material, Multi-View Consistency |
| Commonsense | Motion Rationality, Instance Preservation |

## 자체 확장임을 표시하라

미세 표정·연기 동기, 제품/문자 보존, 참조의 선택적 결합, 한국어 대사/립싱크, 편집의 비대상 영역 보존, 제작 적합성, 공유 매력, 0~4 수동 척도, A/B/C 구성, 집계기의 분모·상태 규칙은 사용자 목적에 맞춘 확장이다. 연구에서 검증된 공식 평가기라고 주장하지 마라.

공식 점수의 가중치·정규화는 버전별 코드에서 읽어라. 차원 단순 평균이나 차트 표시용 min-max 값을 공식 종합 점수로 대체하지 마라. 오래된 논문의 모델 순위를 현재 성능 순위로 인용하지 마라.

## 사용자 자료 통합 · 2026-11-15

최근 GitHub 스킬 본문·도구를 유지하고, 200개 설계 카탈로그·v2 본문 170개·기존 비교 적용 기록을 통합했다. [라이브러리](library-guide.md), [출처 해시](integration-sources.json), [규칙 조정](integrated-protocol.md)을 참조한다. v2가 열거한 Physics-IQ·V2V-Bench·IVEBench 등의 주장은 이번에 원문 재검증하지 않았으므로 공식 구현 지침으로 승격하지 않았다.

## 현업 보완 · 2026-11-28

전수 감사 결과([중복·공백 감사](redundancy-audit.md))에 따라 PRD 12개 신규 설계, 용도별 [현업 코어 팩](production-pack.md), 기술 QC 도구(`qc_video.py`), 블라인드 묶음 도구(`blind_pack.py`), 집계기의 채택·비용·V2V 축·한국어 리포트를 추가했다. 외부 연구 출처는 새로 추가하지 않았다. 신규 시험은 현업 제작 요구(편집 커버리지, 숏폼 UI, 네이티브 오디오, 합성 파이프라인)를 근거로 한 자체 확장이며 공식 벤치마크 차원이 아니다.

2.1.0(같은 날): 젠스파크 v2.0.0 분석본을 검증해 차별력 설계·감독 파이프라인·비용 수율·오디오 3층 판정·커머스 권리 게이트·선택 축 3개·판별 포인트를 들였다. 이 제안들도 현업 관행에 근거한 자체 확장이며, 프레임 오프셋·라벨 크기·예산 비율 같은 수치는 시험 계약에서 확정할 제안값이다.

## 제작 장면 설계에 참고한 연구 · 2026-12-12

아래 arXiv 논문의 초록에서 과제 구분을 확인했다. [장면 검토 절차](visual-review.md)와 [현장 시험](field-probes.json)의 장면·대사·대조 조건은 자체 설계다. 연구용 데이터셋·자동 평가기·순위를 이식하지 않았다.

- [FilmBench](https://arxiv.org/abs/2607.24241)의 영화 연출 관점을 참고했다. FP-01은 초점의 이동이 관객에게 정보를 전달하는지 살핀다.
- [SemCam](https://arxiv.org/abs/2610.05141)은 움직이는 피사체를 기준으로 카메라를 제어하는 과제를 다룬다. 피사체와 배경 기준의 운동을 따로 기록한다. FP-02는 정지한 자전거를 이용한 기초 대조다.
- [MSBench](https://arxiv.org/abs/2611.29417)를 참고해 FP-04에서 숏별 내용·전환 시각과 방식·컷 간 연속성을 구분한다.
- [PRISM-Bench](https://arxiv.org/abs/2609.04867)를 참고해 대사·음악·효과음과 음원의 화면 안팎을 구분한다. FP-05는 보이지 않는 질문자와 보이는 답변자를 이용한다.
- [MSESpace](https://arxiv.org/abs/2612.10998)를 참고해 FP-06에서 떨어져 등장하는 대상에 대한 수정, 비대상 보존과 주요 사건의 시점 유지를 따로 본다.
