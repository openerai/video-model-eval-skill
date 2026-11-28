# 테스트 레시피

예시는 실제 생성/채점 결과가 아니다. 플랫폼 지원을 확인해 조건을 잠근 뒤 사용하라. 필요한 항목만 골라 사용자 입력에 맞게 바꾸라. 기본 10초·9:16은 설계값이다.

이 8개는 작성법을 보여 주는 예시이며 카탈로그 항목과 겹친다. 같은 세트에 대응 항목과 함께 넣지 마라: D01≈MASTER V-I009·V-T021(컵 집기), D02≈억누른 감정 묶음(V-T003 등), P01≈바람에 날리는 천 묶음, P02≈orbit·시차 묶음(V-T024)·향수병 묶음, R02≈가림 뒤 재등장 묶음(V-R024), A01≈한국어 한 줄 대사(V-X020). 실측 비교에는 [현업 코어 팩](production-pack.md)의 고정 ID를 우선한다.

## D01 / 컵을 옮겨 놓기

T2V / A 진단 / 10초 / 9:16. 핵심 contact, 보조 instruction. 한국 성인 여성이 손잡이 컵을 집어 옆에 놓는다. 입력 파일 없음.

```text
An adult Korean woman in an ivory knit sweater sits at a wooden table. One blue ceramic mug with a handle stands within easy reach. She reaches with her right hand, closes her fingers around the handle, lifts the mug, moves it about twenty centimeters to her right, sets it on the table, then releases the handle and withdraws her hand. The mug remains supported by the table after release. Locked medium shot including her hand, the entire mug and its resting places. Soft window light, realistic skin texture. One continuous take; keep the contact and release visible.
```

통과: 손잡이 잡은 뒤 컵 동반 이동 / 테이블 닿은 뒤 손 분리 / 컵이 새 위치에 남음.
실패: 손 관통·비접촉 이동 / 놓은 컵이 손 따라 떠오름 / 중간 이동 생략.
변형: A 기본 그대로, B 이동 거리만 40cm. 다른 요소 유지.

## D02 / 뜻밖의 좋은 소식

T2V / A 진단 / 10초 / 9:16. 핵심 acting, 보조 temporal. 무대 밖 소식을 듣고 긴장이 풀리는 작은 표정 변화다.

```text
An adult Korean woman with short black hair waits beside a quiet backstage curtain, initially tense with her lips gently pressed together. She listens to a person just off camera on her left, pauses to process the news, then releases a small breath as her shoulders lower and a restrained, relieved smile develops. Keep the same off-camera eyeline throughout the reaction. Static close-up, soft practical lighting, visible pores and natural eye moisture. Preserve her facial structure and hair. No dialogue, no cuts.
```

통과: 시선 대상 유지 / 듣기→처리→안도 순서 / 얼굴과 헤어 유지.
실패: 처음부터 큰 웃음 / 표정 없이 얼굴만 변형 / 시선이 무관한 방향으로 반복 이동.
변형: 스트레스 대신 먼저 외부 자극만 같은 방향의 박수 소리로 변경할 수 있다. 오디오 추가는 별도 조건으로 기록.

## P01 / 첫 걸음과 스카프

I2V / B 제작 / 10초 / 9:16. 핵심 motion, 보조 temporal·visual. 새 시작 이미지를 준비하되 사용자 이미지가 있으면 실제 자세부터 분석하라.

첫 프레임 이미지:

```text
Full-body photograph of Seoha, an adult Korean woman in her late twenties, standing still on a level rain-darkened plaza. Cobalt wool coat, ivory scarf, black ankle boots, shoulder-length dark hair, realistic body proportions and natural skin texture. Both boots fully visible and planted on the pavement, arms relaxed, space ahead for three steps. Eye-level three-quarter view, soft overcast light, vertical 9:16. One person, one coherent scene.
```

영상:

```text
She shifts her weight before taking three unhurried steps forward, then settles to a stop with both feet planted. A light breeze briefly lifts the loose end of her scarf, which falls back against her coat. The boots make continuous, visible contact with the wet pavement during each supporting phase. Static full-body camera. Preserve her face, coat, scarf, body proportions, plaza structure and overcast illumination from the starting image. One continuous take.
```

통과: 준비 체중 이동→세 걸음→정지 / 지지 발 접지 / 인물·의상 보존.
실패: 발 미끄러짐 / 정지 자세에서 준비 없이 순간 전진 / 스카프가 신체와 융합.
변형: 걸음 수/카메라 유지, 바람 세기만 증가. 달리기까지 동시에 추가하지 마라.

## P02 / 유리 향수병의 공간 복원

I2V / B 제작 / 10초 / 9:16. 핵심 camera, 보조 temporal·visual. 주변 물체 시차로 orbit과 제품 회전을 구분한다.

첫 프레임 이미지:

```text
An emerald glass perfume bottle with a simple rectangular body, thick clear base, cylindrical brass cap and a plain cream label reading "LUNE" stands upright on a fixed ivory pedestal. A narrow vertical brass light stand is visible in the background left and a soft rectangular window on the right. Three-quarter product photograph, all bottle edges visible, enough space around the pedestal, controlled studio illumination, vertical 9:16. No people.
```

영상:

```text
Keep the perfume bottle and pedestal completely stationary. Move the camera in a slow forty-five-degree clockwise arc around the pedestal at constant height and distance. Reveal the side of the bottle through real perspective change; the background light stand and window shift with parallax. End on the new three-quarter side view. Preserve bottle proportions, the brass cap, the readable label, pedestal geometry and the fixed studio light sources. One continuous take.
```

통과: 제품 정지+배경 시차 / 연속된 측면 드러남 / 캡·라벨·병 비율 유지.
실패: 병만 회전 / 창문·받침대 뒤틀림 / 새 측면이 깜빡이며 교체.
관찰 한계: 시작 이미지에 없는 뒷면의 정확한 디자인 일치는 채점하지 않는다.
변형: 각도만 90도로 증가.

## R01 / 새 장소에서 인물 재연출

R2V / B 제작 / 10초 / 9:16. 핵심 reference, 보조 motion·camera.

필요 파일: REF_01 정체성(얼굴·헤어·체형 보존, 원래 배경·포즈 배제), REF_02 환경(카페 구조·광원 보존, 원래 인물 배제). 얼굴은 REF_01, 공간은 REF_02 우선. 실제 슬롯에 연결한 뒤 플랫폼 태그를 사용하라. 아래 Picture 표기는 설명용이다.

REF_01 이미지:

```text
Identity reference photo of Seoha, an adult Korean woman in her late twenties with shoulder-length black hair, warm brown eyes and natural facial asymmetry, wearing a plain ivory knit sweater and dark trousers. Neutral standing pose, full body and clearly resolved face, uncluttered gray background, even light, realistic proportions and unretouched skin. Single view, vertical 9:16.
```

REF_02 이미지:

```text
An empty modern cafe with a wide central aisle, a wooden table near a large left-side window, cobalt chairs and warm ivory walls. Clear walkable floor, coherent geometry, soft daylight from the window, eye-level interior photograph, vertical 9:16. No people.
```

영상:

```text
Use Picture 1 for the woman's identity and clothing, and Picture 2 for the cafe architecture and daylight. Begin with a new side-on full-body composition inside the cafe, rather than copying the pose or background of Picture 1. She walks along the central aisle toward the window table, slows down, and rests her right hand on the chair back. Track laterally with her at walking speed. Preserve her face, hair and clothing while maintaining the cafe layout and visible hand-to-chair contact. One continuous take.
```

통과: 새 구도·걷기 수행 / 얼굴·의상·공간의 역할별 유지 / 손이 의자 등받이에 닿음.
실패: 원본 포즈 고정 / 중립 배경이 카페 침범 / 환경 참조 인물이 얼굴에 섞임.
기능 미확인 시 선택적 역할 적용의 탐색 테스트로 표시.

## R02 / 가림 뒤 소품 유지

R2V / C 스트레스 / 10초 / 9:16. 핵심 temporal, 보조 reference. R01의 정체성 파일과 별도의 기둥 있는 환경 파일을 사용하라. 바뀐 환경은 새 조건이다.

환경 이미지:

```text
An empty ivory gallery corridor with one narrow square column near the center, visible floor on both sides, a small cobalt bench along the rear wall, coherent straight architecture and soft window light. Eye-level full-body framing, single view, vertical 9:16.
```

영상:

```text
Use the supplied identity image for the adult woman and the gallery image for the space. In a new full-body composition, she carries one closed cobalt umbrella in her right hand and walks from left to right behind the narrow column. She emerges on the other side and stops, still holding the same closed umbrella in the same hand. Static camera, one continuous take. Keep her facial identity, hair, clothing, body proportions, umbrella and gallery layout stable throughout the visible portions.
```

통과: 가림 전후 같은 인물·의상 / 우산 한 개·오른손 유지 / 경로와 재등장 위치 연속.
실패: 가림 뒤 얼굴/의상 교체 / 우산 손 바뀜·복제 / 순간이동.
A/B: 같은 출발/속도/시간/카메라/입력에서 **기둥 폭만** 좁음→넓음으로 변경한 별도 환경 파일 사용. 다른 조건까지 바꾸지 마라. 보이지 않는 동안의 동작은 관찰 성공으로 주장하지 마라.

## F01 / 물방울이 위로 되돌아가는 광고

T2V / B 제작·판타지 / 10초 / 9:16. 핵심 instruction, 보조 temporal·physics(선언한 규칙). 현실 중력 점수는 적용하지 않는다.

```text
One clear glass on an ivory table contains a small amount of water, with a shallow puddle beside it. At first both are still. Small droplets then lift only from the puddle, travel upward in continuous visible arcs, and return through the rim into the glass. The puddle gradually shrinks while the water level in the glass rises. Treat the reversed flow of water as the sole fantasy rule. Keep the glass rigid, the table stationary, and the studio lighting unchanged. Locked close product shot, real-time movement, one continuous take, finish with the water settled inside the glass.
```

통과: 웅덩이→연속 궤적→컵 내부 / 바닥 물 감소와 컵 수위 증가 / 컵·탁자 보존.
실패: 물의 순간 출현 / 컵까지 녹아 변형 / 불필요한 액체 복제.
변형: 현실 흐름 버전은 별도 규칙 트랙으로 설계하라. 중력 위반 자체를 이 조건의 오류로 세지 마라.

## A01 / 한국어 대사와 화자

확장 오디오 / A 진단 / 10초 / 9:16. 핵심 audio, 보조 acting. 오디오/한국어 발화 지원 확인 시만 사용하라.

```text
An adult Korean man sits at a quiet kitchen table, facing an adult Korean woman who remains silent and listens. He looks at her, takes a short breath, then says in Korean exactly once: "오늘은 내가 저녁 준비할게." His mouth movements match the spoken Korean. After he finishes, she gives a small, relieved smile without speaking. Static medium two-shot, natural kitchen light. Keep both faces and seating positions stable. Only one speaking voice, low room tone, no music, no subtitles. One continuous take.
```

통과: 대사 내용과 언어 일치 / 남성 한 명만 발화 / 입 움직임·발화 시점 연결.
실패: 여성 목소리/입에서 발화 / 대사 추가·누락 / 말 끝난 뒤 입만 계속 발화.
변형: 화자 전환은 새 조건으로 분리. 무음 영상이면 audio N/A이며 영상 연기 점수와 혼합하지 마라.
