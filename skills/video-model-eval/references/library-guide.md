# 통합 라이브러리 사용

카탈로그 전체를 매번 컨텍스트에 넣지 않는다. 입력 모드·핵심 능력·ID로 필요한 항목만 읽는다. 모든 신규 카탈로그 항목은 미실행 설계이며 실제 결과는 별도다.

| 자료 | 용도 |
|---|---|
| [MASTER 200](catalog-master-200.json) | 역할별 참조 18개, 평가 조건·실패 징후·영문 프롬프트·입력 준비·A/B 설계 |
| [EV2 170](catalog-v2-170.json) | 물리·퍼포먼스·광학·장르·문자·V2V 편집의 T1~T4 원문 검색 |
| [실제 적용 기록](applied-observations.json) | 과거 15개 항목, 86개 active 레코드와 HTML에 연결된 85편의 기존 관찰 |
| [적용 사례 읽기](applied-lessons.md) | 카메라/물리/참조/멀티컷/대사 실패를 재시험으로 바꾸는 방법 |
| [통합 실행 규약](integrated-protocol.md) | 범위·척도·채택률·V2V·원문 규칙 충돌 해결 |

MASTER의 source.original_file 경로는 원래 프로젝트의 출처 포인터다. 해당 원문 파일이 이 패키지에 포함되었다는 뜻은 아니다. 원문 미확보를 새 텍스트로 복원하지 않는다. EV2는 source_body에 입력 설명·측정·통과/실패를 그대로 보존한다. 가독성용 prompt_en만 보고 입력/판정 조건을 누락하지 않는다.

검색 예시(Node.js 설치 환경):

```text
node scripts/find_tests.cjs --source master --mode I2V --query 시차 --limit 3
node scripts/find_tests.cjs --source v2 --mode V2V --query 보존 --limit 5
node scripts/find_tests.cjs --source applied --id K5-03 --limit 6
```

검색 결과는 원본 레코드이며 생성 명령이 아니다. 의미 중복 판정과 프로토콜 선택은 평가자가 한다. 가져온 기존 관찰은 확인용 사례이며 현재 모델 순위·최신 사양·재현 보장이 아니다.
