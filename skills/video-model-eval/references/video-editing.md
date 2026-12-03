# Video Editing · 원본 기반 편집과 타임라인 평가

“원본의 일부를 정확히 고칠 수 있는가?”는 원본과 출력의 같은 사건을 대조한다. “여러 소스로 쓸 만한 영상을 편집할 수 있는가?”는 소스 선택·컷·소리의 연결을 완성 타임라인에서 본다. 두 작업을 모두 요청하면 각각 판정한다.

## 실행과 관찰

1. 편집 지시를 한 문장으로 고정하고 원본 파일, 바꿀 대상·구간, 유지할 대상·구간, 허용할 변화, 필수 조건을 적는다. 원본이 없으면 입력 준비와 프롬프트까지 제공한다. 이미 출력만 있다면 보이는 결함만 기록하고 원본 보존은 미관찰로 둔다.
2. 동일 원본·참조·길이·후처리 조건을 맞춘다. 텍스트만 사용한 결과와 마스크·트래킹·타임라인 또는 외부 편집기를 사용한 결과는 입력과 개입 내역을 구분한다. 실제 플랫폼의 원본 영상 입력, 다중 소스, 오디오, 출력 길이 지원 여부를 확인한다. 미지원과 실행 오류는 별도 기록한다.
3. 원본과 출력 전체를 정상 속도로 먼저 본다. 같은 속도 편집은 동기 재생하고, 제거·가림은 가리기 직전/가리는 동안/다시 보인 직후를 대조한다. 리타이밍·재편집은 원본 시각과 출력 시각을 실제 사건으로 매핑한다. 음성은 직접 듣고 첫 음절·말끝·컷 경계에서 입과 소리를 대조한다.
4. 보고 형식은 **원본 파일·시간 → 출력 시간 / 요청한 변화 / 관찰한 결과 / 보존 상태 / 사용 가능한 구간 / 다음 재시험 하나**다. 필수 조건 중 하나라도 실패하면 그 시험은 실패다. 시각·청각 근거를 확보하지 못한 조건은 미관찰로 남긴다.
5. V2V 수치 평가를 요청하면 [기존 관찰 양식](../assets/v2v-review-template.json)의 편집 이행과 원본 보존을 각각 0–4로 기록한다. 타임라인은 컷 순서·동작 연결·발화 보존 등 사전 조건별 통과 여부로 보고한다. 여러 클립을 이어 붙이는 기능과 단일 클립 생성 성능을 독립적으로 해석한다.

## 목적별 첫 비교

기본 10초. 아래 원본 길이·비율·이벤트는 **준비 조건**이다. 기존 촬영본을 쓰면 실제 사건 시각을 먼저 기록한다. 프롬프트 EN/KR 중 하나를 선택해 모든 모델에 같은 언어로 넣는다.

## EDIT-01 · 손이 지나가는 찻잔의 스티커 제거

V2V / 진단 / 9:16 · 가림 중 국소 제거

**입력 준비** · 파란 스티커가 붙은 줄무늬 찻잔을 손이 들어 올리는 10초 원본. 엄지가 스티커를 한 번 가렸다 드러낸다.

**EN**

```text
Remove the blue sticker from the striped cup throughout this take. Continue the ceramic stripes through the exposed patch. As the thumb passes in front, keep its edge, shadow and motion intact. Keep the original framing and timing.
```

**KR**

```text
영상 전체에서 찻잔의 파란 스티커를 지우고 드러난 자리에 도자기의 줄무늬를 이어 주세요. 엄지가 앞을 지날 때 손가락 경계·그림자·움직임을 유지하세요. 구도와 타이밍은 원본을 따르세요.
```

**필수 통과 조건** · 가림 전후 스티커가 사라지고 줄무늬 방향이 이어짐 / 엄지 윤곽과 그림자가 원본 동작에 맞음

**실패 징후** · 엄지까지 지움 / 재등장 때 스티커가 한 프레임씩 튐

**진단** · 가림 없는 원본으로 한 번 비교한다. 관련 원형 EV2:V2V-05.

## EDIT-02 · 광고 영상 속 제품 교체

V2V + 제품 참조 / 제작 / 9:16 · 참조 제품과 접촉

**입력 준비** · 손이 병을 집어 거울 옆으로 옮기는 원본과, 높이·폭이 비슷한 ‘새벽’ 세럼병 정면·측면 사진. 반사 속 글자까지 보이는 해상도로 준비한다.

**EN**

```text
Replace the held bottle with the amber serum bottle in the reference. Keep its black ribbed cap and the printed word 새벽. The fingers stay in front of the bottle wherever they overlap. Carry the replacement into the mirror reflection at the same instant. Preserve the actor’s gesture, camera move and shot duration.
```

**KR**

```text
손에 든 병을 참조의 호박색 세럼병으로 교체하세요. 검은 골지 뚜껑과 ‘새벽’ 라벨을 유지하세요. 손가락이 겹치는 곳에서는 손가락이 병 앞에 보이고, 거울에도 동시에 같은 병이 비치게 하세요. 손짓·카메라 이동·길이는 원본을 유지하세요.
```

**필수 통과 조건** · 실물·거울 속 병의 뚜껑과 회전이 서로 대응 / 원본에서 읽히는 구간의 라벨과 손가락 가림이 유지됨

**실패 징후** · 거울에 옛 병이 남음 / 손가락이 라벨에 붙어 움직임

**진단** · 거울 밖 구간만 평가해 제품 추적과 반사 오류를 분리한다. EV2:V2V-07.

## EDIT-03 · 불이 켜지는 순간만 재조명

V2V / 제작 / 16:9 · 시간 구간 제어

**입력 준비** · 스탠드가 꺼진 방에서 배우가 스위치를 누르는 고정 숏. 누르기 전 얼굴·벽의 밝기를 확인할 수 있게 촬영한다.

**EN**

```text
Keep the opening exactly as filmed. When the actor presses the lamp switch, bring up warm light from the practical lamp on the near cheek and wall. Let the far side of the room remain dim. Keep the actor’s face, gaze, hand timing and the original camera exposure stable.
```

**KR**

```text
초반부는 촬영 원본을 유지하세요. 배우가 스위치를 누르는 순간 스탠드 쪽 볼과 벽에 따뜻한 빛이 들어오게 하세요. 먼 쪽 방은 어둡게 두고 배우의 얼굴·시선·손 타이밍과 카메라 노출을 유지하세요.
```

**필수 통과 조건** · 스위치 누르기 전 광색·밝기 보존 / 누른 뒤 가까운 면부터 빛이 닿고 먼 벽은 어둡게 유지

**실패 징후** · 사건 전에 색이 바뀜 / 화면 전체 노출이 함께 뜀

**진단** · 광원 변화의 시작 시점만 먼저 재시험한다. EV2:V2V-10.

## EDIT-04 · 2차 수정에서 승인된 편집 보존

반복 V2V / 스트레스 / 9:16 · 수정 누적

**입력 준비** · 같은 원본으로 1차에 재킷을 남색으로 바꿔 승인한 클립을 준비한다. 모델별 2차 편집 비교에는 동일한 승인본을 입력한다. 원촬영본도 보관한다.

**EN**

```text
Use the approved navy-jacket cut as the edit source. Change only the white zipper pull to brushed brass for the full shot. Keep the approved navy fabric, face, folds, background and cut timing intact.
```

**KR**

```text
승인된 남색 재킷 영상을 원본으로 사용하세요. 숏 전체에서 흰 지퍼 손잡이만 무광 황동으로 바꾸세요. 승인된 남색 천·얼굴·옷 주름·배경·컷 타이밍을 유지하세요.
```

**필수 통과 조건** · 손잡이만 황동색으로 움직임을 따라감 / 승인본의 재킷 색과 인물·배경 보존

**실패 징후** · 원촬영본의 재킷 색으로 회귀 / 지퍼 전체나 주변 천까지 금속화

**진단** · 2차 출력은 승인본과 비교한다. 두 단계를 모두 생성한 시험은 별도로 기록한다.

## EDIT-05 · 세 클립으로 10초 광고 조립

다중 소스 타임라인 / 제작 / 9:16 · 동작 매치 컷

**입력 준비** · A는 캔을 집어 탭에 손을 대는 와이드, B는 같은 탭을 여는 매크로, C는 따르는 뒤 라벨을 보여주는 팩숏. 같은 캔과 손, 연속된 동작으로 촬영한 소스 3개를 각각 입력한다.

**EN**

```text
Cut the three supplied clips into a ten-second vertical ad. Start on A as the hand reaches for the can. Cut to B on contact with the tab and show it opening once. Cut to C for the pour and hold its original label close-up for the final two seconds. Use straight cuts and the supplied footage and sound.
```

**KR**

```text
첨부한 세 클립으로 10초 세로 광고를 편집하세요. A에서 손이 캔으로 향하는 순간에 시작해 손이 탭에 닿을 때 B로 컷하고 탭이 한 번 열리는 모습을 보여주세요. C에서 따르는 동작으로 이어 마지막 2초는 원래 라벨 클로즈업을 유지하세요. 원본 영상·소리와 스트레이트 컷을 사용하세요.
```

**필수 통과 조건** · A→B→C 소스가 순서대로 쓰이고 개봉이 한 번만 보임 / 마지막 2초에 원본 라벨 숏 유지

**실패 징후** · 개봉 동작가 컷에서 되감김 / 제공하지 않은 팩숏을 새로 생성

**진단** · A→B 두 클립만으로 매치 컷을 재시험한다.

## EDIT-06 · 한국어 인터뷰의 J컷

다중 소스·오디오 타임라인 / 제작 / 16:9 · 소리 선행 편집

**입력 준비** · A는 질문이 끝나고 미소 짓는 진행자, B는 ‘엄마 운동화요.’라고 답하는 화자. A의 질문 뒤 무음 여유와 B의 실제 음성 트랙이 필요하다.

**EN**

```text
Keep the interviewer on screen after the question ends. Start the original answer 엄마 운동화요. over the interviewer’s listening face. Cut to the respondent during the answer, with their lips aligned to that same continuous recording. Keep the original voice and room tone through the picture cut.
```

**KR**

```text
질문이 끝난 뒤에도 듣고 있는 진행자 얼굴을 보여주세요. 그 화면 위에서 원음 ‘엄마 운동화요.’를 시작하세요. 답변 도중 화자 얼굴로 컷하고 같은 녹음과 입 모양을 맞추세요. 화면이 바뀔 때 목소리와 공간음이 이어지게 하세요.
```

**필수 통과 조건** · 질문 종료 뒤 첫 음절이 진행자 화면에서 시작 / 화자 화면으로 넘어간 뒤 말끝·입 모양이 이어짐

**실패 징후** · 화면과 소리가 동시에 전환 / 컷에서 음절이 중복되거나 잘림

**진단** · 오디오 파형과 재생음을 함께 확인한다. 음성 생성과 원음 편집은 별도 조건이다.
