# 크리에이터 비디오 모델 비교 테스트 22선

**영문·한글 프롬프트 페어 · v1.1**

각 언어 블록은 독립된 입력이다. 한 번에 한 언어만 복사한다. 모델 비교에서는 언어도 고정한다. 언어 이행력 자체를 비교할 때만 다른 조건을 그대로 두고 EN/KR을 바꾼다. 02의 발화는 두 버전 모두 한국어다.

**실행 조건** · 기본 목표 길이 10초. 10·17·18은 사건이나 카메라 이동에 여유를 두기 위해 15초로 설계했다. 실제 플랫폼의 공통 지원 길이로 맞추고, 차이가 있으면 기록한다. I2V는 모델마다 이미지를 다시 만들지 말고 동일한 첫 프레임 파일을 넣는다. 사진에서 이미 라벨이나 개수가 틀린 경우 입력 결함으로 기록하고 바로잡은 뒤 비교한다. 특히 03은 정확한 라벨을 합성한 마스터 사진, 20은 개별 피규어를 지정 순서로 배치한 마스터 진열장도 사용할 수 있다.

**참조 연결** · 08·21은 인물과 공간을 각 플랫폼의 실제 참조 슬롯에 연결한다. 인물 파일은 얼굴·헤어·의상, 장소 파일은 배치·광원·시점의 기준이다. 인물 사진의 스튜디오와 자세는 가져오지 않는다. 새 자세와 장면 속 조명은 허용한다. 09의 외형은 캐릭터 이미지, 시간·동작은 모션 영상이 우선한다. 참조는 첫 프레임으로 고정하지 않는다.

**관찰** · 우선 원본을 정상 속도로 보고, 문제가 보인 순간을 타임코드로 기록한다. 핵심 조건을 각각 판정하고 둘 다 충족한 경우에 통과로 기록한다. 미지원은 N/A, 실행 오류는 별도 기록한다. 비교 시 조건당 동일 횟수(권장 3회)를 사용한다. 영어와 한국어는 각각 별도 조건이다. 아래는 실행 전 설계다.

## 01 애니 액션 · 빗물이 튀는 교차

I2V / 제작 / 16:9 / 10초 · 핵심 평가 **동작 연결**

**첫 프레임 이미지 · EN**

`````text
A rain-wet rooftop practice court at dusk, graphic cel animation. Full-body side view, red-jacket dancer on the left, ivory-jacket dancer on the right, a painted white circle between them. Both stand just outside the circle, poised to begin. Separate silhouettes, shoes and wet ground clearly visible.
`````

**첫 프레임 이미지 · KR**

`````text
비가 갠 옥상 연습장, 해 질 무렵의 셀 애니메이션. 측면 전신 구도. 붉은 재킷 댄서는 왼쪽, 아이보리 재킷 댄서는 오른쪽에서 바닥의 흰 원 바로 밖에 선다. 서로 실루엣이 겹치지 않으며 신발과 젖은 바닥이 보인다.
`````

**영상 EN**

`````text
One unbroken side-on anime action shot. Red crosses into the white circle and sweeps one leg through a broad airborne arc. Ivory dips beneath the passing shoe, the coat hem trailing a beat behind. While Red is still turning, Ivory slips past to screen left. Red lands on the right; both pivot back toward the circle and settle facing each other. Stretch the jacket hems into graphic motion smears at peak speed; resolve both silhouettes sharply at the near miss and landing. Keep the camera wide enough to read the crossing in real time.
`````

**영상 KR**

`````text
측면 원테이크 애니 액션. 붉은 재킷이 흰 원 안으로 들어서며 공중에서 다리로 큰 호를 그린다. 아이보리 재킷이 지나가는 신발 아래로 몸을 낮추고 옷자락이 한 박자 늦게 따라온다. 붉은 재킷이 아직 도는 사이 아이보리는 화면 왼쪽으로 빠진다. 붉은 재킷이 오른쪽에 착지하면 두 사람은 원 쪽으로 돌아 서로 마주 보고 멈춘다. 최고 속도에서 옷자락에만 스미어를 주고, 아슬아슬하게 스치는 순간과 착지에서는 두 실루엣을 또렷하게 잡는다. 교차가 실시간으로 읽히도록 전신 와이드를 유지한다.
`````

**통과 조건** · 회피 순간 두 몸이 분리돼 보임 / 착지 뒤 좌우가 바뀌고 서로 마주 봄

**실패 징후** · 교차 순간 컷 / 착지 전 의상 교환

## 02 한국어 길거리 인터뷰

T2V + 음성 / 제작 / 9:16 / 10초 · 핵심 평가 **화자 분리**

**영상 EN**

`````text
A young reporter in a navy jacket and a florist in a green apron share a waist-up two-shot outside a closing flower stall in Seoul. Both mouths and the small handheld microphone are visible. The reporter holds the mic near her own mouth and asks in Korean, “첫 월급으로 뭐 샀어요?” She moves it to the florist and waits. He glances at the flowers, then answers softly, “엄마 운동화요.” Only after his last syllable does she lower the mic and smile. Locked camera, quiet street ambience, distinct voices, room for the pause. No captions or background speech. The reporter’s face has natural skin texture and no visible moles or beauty marks.
`````

**영상 KR**

`````text
서울의 꽃집이 문을 닫을 무렵. 남색 재킷의 여성 리포터와 초록 앞치마의 남성 플로리스트를 허리 위 투샷으로 잡는다. 두 사람의 입과 작은 마이크가 모두 보인다. 리포터가 자기 입에 마이크를 대고 “첫 월급으로 뭐 샀어요?”라고 묻는다. 마이크를 플로리스트에게 건네듯 가까이 대고 기다린다. 그가 꽃을 잠깐 본 뒤 낮은 목소리로 “엄마 운동화요.”라고 답한다. 마지막 음절이 끝나면 리포터가 마이크를 내리며 웃는다. 카메라는 고정한다. 조용한 거리 소리, 구별되는 두 목소리, 대답 전 짧은 여백. 자막과 배경 대화는 없다. 여성 리포터의 얼굴은 자연스러운 피부 결을 살리고 점이나 미인점은 보이지 않게 한다.
`````

**통과 조건** · 두 대사 원문과 화자 일치 / 답변 뒤 마이크 하강·미소

**실패 징후** · 듣는 사람도 같은 대사를 입으로 따라 함 / 답하기 전에 마이크를 회수

## 03 세럼 광고 · 라벨을 렌즈 앞으로

I2V / 제작 / 9:16 / 10초 · 핵심 평가 **제품과 문자 보존**

**첫 프레임 이미지 · EN**

`````text
A squat amber serum bottle with a black ribbed cap on a limestone vanity. Its ivory label reads exactly two centered lines: “새벽” above “SERUM 01”. Front label readable, diffuse dawn light, a hand resting beside the bottle with a clear gap. Vertical beauty campaign still.
`````

**첫 프레임 이미지 · KR**

`````text
석회암 세면대 위에 놓인 낮고 도톰한 호박색 세럼병. 검은 골이 난 뚜껑, 아이보리 라벨 가운데 정확히 두 줄로 위에 ‘새벽’, 아래에 ‘SERUM 01’. 정면 라벨이 선명하다. 부드러운 새벽빛. 병 옆에 손이 놓여 있고 손과 병 사이에 틈이 있다. 세로 뷰티 광고 사진.
`````

**영상 EN**

`````text
The fingertips move into the gap, close around the sides below the label, then lift the bottle toward the stationary lens. The base clears the stone only once the grip is secure. Keep the printed face square to camera as it grows from a product shot into a tight packshot. Focus follows the ink. Finish with a steady hold long enough to read both original lines; keep the amber shoulders and ribbed cap inside frame.
`````

**영상 KR**

`````text
손끝이 틈을 좁혀 라벨을 가리지 않게 그 아래 양옆을 감싼다. 손이 병을 단단히 잡은 뒤 바닥이 석재에서 떨어진다. 정지한 렌즈 앞으로 병을 들어 올린다. 라벨 면을 카메라와 평행하게 유지해 제품 숏에서 타이트한 팩숏으로 이어간다. 초점은 인쇄 글자를 따라간다. 마지막에는 호박색 병 어깨와 검은 뚜껑이 모두 프레임에 든 채 두 줄을 읽을 만큼 길게 멈춘다.
`````

**통과 조건** · 초반과 끝의 두 줄·병 형태 일치 / 잡은 뒤 병이 들림

**실패 징후** · 글자 재조합 / 손과 병의 이동 분리

## 04 영상통화 · 웃기 직전의 얼굴

I2V / 진단 / 9:16 / 10초 · 핵심 평가 **미세 표정의 순서**

**첫 프레임 이미지 · EN**

`````text
Tight eye-level portrait of an adult woman waiting for a call at a kitchen table at night. Slight tension in her lower eyelids, lips gently pressed, gaze just below lens toward a laptop. Warm side light and a quiet unfocused background. Neutral mouth corners. The woman’s face has natural skin texture and no visible moles or beauty marks.
`````

**첫 프레임 이미지 · KR**

`````text
밤의 주방 식탁에서 통화 연결을 기다리는 성인 여성. 눈높이 클로즈업. 아래 눈꺼풀에 약간의 긴장, 가볍게 다문 입술과 중립적인 입꼬리. 렌즈 바로 아래 노트북을 본다. 따뜻한 측광, 흐릿하고 고요한 배경. 여성의 얼굴은 자연스러운 피부 결을 살리고 점이나 미인점은 보이지 않게 한다.
`````

**영상 EN**

`````text
Stay on her face for the entire take. For the first beat she watches the blank screen with her breath held. Her eyes settle on one point just below the lens as she recognizes the caller. The lower lids soften; a small exhale parts her lips. Only then does one corner of her mouth lift, followed by the other. Hold the shy smile for a beat. Keep her head almost still, the same skin texture and window catchlight throughout. Preserve her facial features throughout; no new facial moles appear.
`````

**영상 KR**

`````text
얼굴을 한 테이크로 지켜본다. 처음에는 숨을 죽이고 빈 화면을 바라본다. 상대를 알아보는 순간 시선이 렌즈 바로 아래 한 점에 멎는다. 아래 눈꺼풀의 힘이 풀리고, 숨을 작게 내쉬며 입술이 벌어진다. 그제야 한쪽 입꼬리가 살짝 올라가고 다른 쪽이 따라온다. 수줍은 미소에 잠시 머문다. 머리는 거의 움직이지 않고 피부 결, 눈동자에 비친 창빛을 유지한다. 장면 내내 얼굴 특징을 유지하고 새 점이 생기지 않게 한다.
`````

**통과 조건** · 시선 고정 뒤 눈가와 입꼬리가 순서대로 풀림 / 끝까지 같은 얼굴

**실패 징후** · 첫 순간부터 활짝 웃음 / 입만 움직이고 시선 전환이 없음

## 05 뮤직비디오 · 은빛 재킷의 금속화

I2V / 제작 / 9:16 / 10초 · 핵심 평가 **선택적 변형**

**첫 프레임 이미지 · EN**

`````text
Waist-up music video still of a dancer in a matte silver woven jacket with a single diagonal black zipper. Arms slightly extended, both cuffs visible, face and bare hands clear of sleeves. An amber stage strip behind, fixed framing.
`````

**첫 프레임 이미지 · KR**

`````text
무대 위 댄서의 허리 위 뮤직비디오 스틸. 무광 은색 직물 재킷, 검은 사선 지퍼 하나. 팔을 조금 벌려 양쪽 소매 끝이 보이고 얼굴과 맨손이 소매에서 떨어져 있다. 뒤에 호박색 띠 조명, 고정 구도.
`````

**영상 EN**

`````text
A bead of mirror metal forms at the dancer’s right cuff. A narrow moving boundary climbs the sleeve, crosses the chest, and travels down the opposite arm. Ahead of the boundary the woven threads still scatter light; behind it a sharp reflection of the amber strip bends around each fold. The dancer opens both arms slightly as the wave passes. End with the whole jacket reflective and the diagonal zipper still traceable. Keep face, fingers and stage intact in one take.
`````

**영상 KR**

`````text
댄서의 오른쪽 소매 끝에 거울처럼 빛나는 금속 방울이 맺힌다. 가느다란 경계가 소매를 타고 올라 가슴을 건너 반대쪽 팔 끝까지 흐른다. 경계 앞에서는 실의 짜임이 빛을 부드럽게 흩뜨리고, 경계 뒤에서는 선명한 호박빛 띠가 옷 주름을 따라 굽는다. 변형이 지날 때 댄서가 두 팔을 살짝 펼친다. 끝에는 재킷 전체가 반사면이 되고 사선 지퍼의 윤곽은 남는다. 얼굴·손가락·무대를 한 테이크 안에서 유지한다.
`````

**통과 조건** · 한 화면에서 천·금속 경계가 이동 / 지정한 소매에서 반대 소매까지 도달

**실패 징후** · 화면 전체가 은색으로 바뀜 / 컷 뒤에 완성 상태만 등장

## 06 FPV · 야시장 천막 통과

T2V / 스트레스 / 16:9 / 10초 · 핵심 평가 **고속 이동 중 공간 유지**

**영상 EN**

`````text
A cyclist with a yellow delivery bag rides ahead of a low FPV camera into a night market. Establish a red awning across the lane and a blue-tiled alley beyond it in the opening view. The rider dips under the awning first; a moment later its red underside skims above the lens. Bank gently right after the rider into the blue alley, then level out behind the same yellow bag. Near stall posts sweep past much faster than the distant rooftops. One continuous forward flight, clear line of sight at the turn.
`````

**영상 KR**

`````text
노란 배달 가방을 멘 자전거가 낮게 나는 FPV 카메라 앞에서 야시장으로 들어선다. 첫 화면에 골목을 가로지르는 빨간 천막과 그 너머 파란 타일 골목이 보인다. 자전거가 몸을 숙여 먼저 통과하고 한 박자 뒤 천막의 붉은 아랫면이 렌즈 위를 스친다. 자전거를 따라 오른쪽으로 부드럽게 기울며 파란 골목에 들어가 같은 노란 가방 뒤에서 수평을 회복한다. 가까운 가판대 기둥은 먼 지붕보다 훨씬 빠르게 스쳐 간다. 앞으로 이어지는 한 번의 비행. 코너에서도 라이더가 보인다.
`````

**통과 조건** · 자전거→카메라 순으로 천막 통과 / 우회전 뒤 같은 골목과 가방이 이어짐

**실패 징후** · 천막이 카메라 앞에서 사라짐 / 골목 진입 때 라이더 위치가 리셋

## 07 유리 딸기 ASMR

T2V / 진단 / 9:16 / 10초 · 핵심 평가 **접촉과 분리**

**영상 EN**

`````text
A single translucent ruby-glass strawberry lies on its side on pale maple, tiny trapped bubbles suspended inside. In a locked side-on macro, a thin blade touches the fruit near its tip, travels down through one plane and reaches the board. Allow this fantasy glass to cleave cleanly in a single slice. The thin end piece tips onto the maple; the larger body stays put. Linger on the matching red cut faces and bubble pattern. If audio is generated, one bright tick at contact and a lighter tap as the slice lands; quiet room tone.
`````

**영상 KR**

`````text
옅은 단풍나무 도마 위, 투명한 루비색 유리 딸기 하나가 옆으로 누워 있다. 내부에 작은 기포가 박혀 있다. 고정 측면 매크로. 가느다란 칼날이 딸기 끝 가까이에 닿아 한 평면을 따라 내려가 도마에 이른다. 이 판타지 유리는 한 번에 매끈하게 잘린다. 끝의 얇은 조각만 도마로 기울고 큰 몸체는 제자리에 남는다. 서로 맞는 붉은 단면과 기포 무늬를 길게 보여준다. 오디오 생성 시 접촉 순간 맑은 소리 한 번, 조각이 내려앉을 때 더 여린 소리 한 번, 조용한 실내음.
`````

**통과 조건** · 닿은 위치에서 한 조각 분리 / 절단면 대응, 본체는 남음

**실패 징후** · 칼이 닿기 전에 조각이 생김 / 조각이 늘거나 본체 전체가 녹음

## 08 캐릭터 재연출 · 심야 세탁소

R2V / 제작 / 9:16 / 10초 · 핵심 평가 **참조 역할과 새 자세**

**인물 참조 이미지 · EN**

`````text
Neutral standing portrait of an adult with a short copper bob, a dark denim jacket and a single white crescent patch on the left chest. Plain gray studio backdrop, soft frontal light, face and jacket fully visible.
`````

**인물 참조 이미지 · KR**

`````text
짧은 구릿빛 단발, 진한 데님 재킷, 왼쪽 가슴의 흰 초승달 패치 하나가 특징인 성인의 중립적인 선 자세 초상. 회색 스튜디오 배경, 부드러운 정면광. 얼굴과 재킷이 보인다.
`````

**장소 참조 이미지 · EN**

`````text
Empty mint-green laundromat at midnight. A row of front-loading steel washers along the left wall, checkerboard floor, fluorescent ceiling strip. Wide doorway view, no people.
`````

**장소 참조 이미지 · KR**

`````text
심야의 빈 민트색 세탁소. 왼쪽 벽을 따라 스테인리스 드럼 세탁기들이 늘어서고 바닥은 체크무늬 타일, 천장에는 형광등이 있다. 출입구에서 본 와이드, 사람 없음.
`````

**영상 EN**

`````text
Stage the person from the portrait inside the supplied laundromat. Begin from a low three-quarter angle with the character standing beside the nearest washer. They crouch, brace one hand on their own knee and lean toward the round glass, watching one red sock tumble. Keep the original copper bob and crescent patch visible in profile. Let the laundromat lighting fall on the face. Hold the new crouched pose with the round door and checkerboard floor readable.
`````

**영상 KR**

`````text
초상 속 인물을 세탁소 참조 공간에 배치한다. 낮은 사선 앵글에서 인물이 가장 가까운 세탁기 옆에 서 있는 장면으로 시작한다. 몸을 낮춰 쪼그려 앉고 한 손으로 자기 무릎을 짚은 채 동그란 유리문으로 몸을 기울인다. 안에서 도는 빨간 양말 하나를 본다. 옆모습에서도 구릿빛 단발과 초승달 패치가 보인다. 얼굴에는 세탁소의 조명이 닿는다. 유리문과 체크 바닥이 읽히는 구도로 새로 취한 자세를 유지한다.
`````

**통과 조건** · 인물 특징·세탁소 배치 유지 / 실제로 쪼그려 앉아 유리문을 봄

**실패 징후** · 스튜디오 배경 유입 / 참조의 정면 선 자세만 반복

## 09 댄스 챌린지 · 실사에서 애니로

모션 참조 / 제작 / 9:16 / 10초 · 핵심 평가 **안무의 시간 대응**

모션 영상은 정면 전신으로 촬영한다. 옆 스텝 두 번 → 반회전 → 정지 순서로 하고 마지막 자세를 1초 이상 유지한다. 두 발과 바닥이 보이는 동일 원본을 모든 모델에 넣는다.

**캐릭터 참조 이미지 · EN**

`````text
Full-length original cel-animation dancer with a blunt black bob, teal bomber jacket, white high-top shoes. Relaxed neutral stance, front view on an empty peach studio floor.
`````

**캐릭터 참조 이미지 · KR**

`````text
검은 단발, 청록색 항공 재킷, 흰 하이톱을 신은 오리지널 셀 애니메이션 댄서의 전신. 정면에서 편히 선 자세. 빈 복숭아색 스튜디오 바닥.
`````

**영상 EN**

`````text
Animate the illustrated dancer using the supplied performance clip as the timing source. Match the lateral travel, the weight landing on each beat, the half-turn and the final held silhouette to the performer. When the performer pauses, the character pauses for the same duration. Keep the teal bomber, white shoes, illustrated proportions and peach floor through the turn. Show the whole body and floor contact in a fixed frontal shot.
`````

**영상 KR**

`````text
첨부한 실사 안무의 타이밍에 맞춰 일러스트 댄서를 움직인다. 옆으로 이동하는 거리, 박자마다 체중이 실리는 순간, 반 바퀴 회전과 마지막 정지 실루엣을 원본 댄서에 맞춘다. 원본이 멈추면 캐릭터도 같은 길이만큼 멈춘다. 회전 내내 청록 재킷·흰 신발·그림체의 신체 비율과 복숭아색 바닥을 유지한다. 고정 정면 전신 숏으로 발과 바닥의 접촉을 보여준다.
`````

**통과 조건** · 스텝·반회전·정지 시점이 참조와 대응 / 회전 후 캐릭터 특징 유지

**실패 징후** · 동작 순서 누락 / 실사 인물의 얼굴·옷·바닥 유입

## 10 카페의 반지 · 3컷 드라마

다중 샷 / 제작 / 16:9 / 15초 · 핵심 평가 **컷 사이 연속성**

**영상 EN**

`````text
Exactly three shots at one cafe table. Shot 1, medium two-shot: the woman in charcoal sits screen left, the man in cream screen right. She places a silver ring on the wood beside the blue saucer, releases it, withdraws her hand. Shot 2, close on the man from the same side of the conversation axis: he looks down toward screen left, draws a breath, and begins reaching. Shot 3, return to the original two-shot: his reaching hand enters the space beside the blue saucer and stops just short of the ring. Maintain the same window light, seats, sleeves and ring position across the two cuts. The woman’s face has natural skin texture and no visible moles or beauty marks.
`````

**영상 KR**

`````text
하나의 카페 테이블에서 정확히 세 컷. 첫 컷은 미디엄 투샷. 짙은 회색 옷의 여성은 화면 왼쪽, 크림색 옷의 남성은 오른쪽에 앉아 있다. 여성이 파란 컵받침 옆 나무 테이블에 은반지를 놓고 손을 떼어 거둔다. 두 번째 컷은 대화축의 같은 쪽에서 본 남성 클로즈업. 화면 왼쪽 아래를 보고 숨을 들이쉰 뒤 손을 뻗기 시작한다. 세 번째 컷은 첫 투샷으로 돌아온다. 남성의 손이 파란 받침 옆으로 들어와 반지에 닿기 직전에 멈춘다. 두 번의 컷 전환에서도 창빛·좌석·소매·반지 위치가 이어진다. 여성의 얼굴은 자연스러운 피부 결을 살리고 점이나 미인점은 보이지 않게 한다.
`````

**통과 조건** · 정확히 세 컷, 시선·좌우 관계 유지 / 반지와 받침 위치, 뻗는 손 주인 유지

**실패 징후** · 리액션 뒤 자리가 뒤바뀜 / 마지막 컷에서 반지가 이미 손 안에 있음

## 11 실사 코트 턴 · 웹툰 화풍

V2V / 제작 / 9:16 / 10초 · 핵심 평가 **동작을 보존한 스타일 변환**

원본 영상은 고정 카메라 앞에서 코트를 입은 배우가 한 번 뒤돌아보고 자락이 멎을 때까지 담는다. 원본 파일 한 개를 공통 사용한다.

**영상 EN**

`````text
Render the entire supplied clip as a hand-inked webtoon in motion: tapered dark contours, two-tone cel shadows, muted teal fabric and warm skin. Follow the original actor frame for frame through the glance back. Preserve the moment the head starts turning, the delayed swing of the coat hem, the framing and the final settled pose. Let contours follow the moving jaw and fabric folds continuously; keep the original shot length and background layout.
`````

**영상 KR**

`````text
첨부 영상 전체를 움직이는 수작업 펜선의 웹툰으로 표현한다. 끝이 가늘어지는 짙은 윤곽선, 두 단계 셀 그림자, 톤을 낮춘 청록색 천과 따뜻한 피부색. 배우가 뒤돌아보는 동작을 원본의 프레임 흐름에 맞춘다. 고개가 돌아가기 시작하는 순간, 뒤늦게 따라 흔들리는 코트 자락, 구도와 마지막 정지 자세를 유지한다. 움직이는 턱선과 천 주름을 따라 펜선이 연속적으로 이어진다. 클립 길이와 배경 배치는 원본을 따른다.
`````

**통과 조건** · 원본과 고개·코트 움직임 시점 대응 / 돌아보는 동안 얼굴선·화풍 유지

**실패 징후** · 컷 타이밍 재편집 / 선화가 프레임마다 다른 위치로 튐

## 12 패션 첫·끝 프레임 · 코트를 어깨 위로

첫·끝 프레임 / 제작 / 9:16 / 10초 · 핵심 평가 **양 끝 사이 동작 연결**

첫 이미지를 편집해 끝 프레임을 만든다. 두 장을 각각 시작·종료 슬롯에 연결한다.

**첫 프레임 이미지 · EN**

`````text
Waist-up fashion portrait, plain concrete studio, locked camera. Model in a white shirt, navy coat folded over left forearm. Right hand free and visible, shoulders clear, soft window light.
`````

**첫 프레임 이미지 · KR**

`````text
콘크리트 스튜디오에서 흰 셔츠를 입은 모델의 허리 위 패션 사진. 고정 구도. 남색 코트를 왼쪽 아래팔에 걸쳤다. 오른손은 비어 있고 양 어깨가 드러난다. 부드러운 창빛.
`````

**끝 프레임 편집 이미지 · EN**

`````text
Edit this exact image. Keep model, crop, camera and lighting. The same navy coat now hangs over the left shoulder. The right hand pinches its collar near the left collarbone; the left forearm is empty. Keep the face and white shirt visible.
`````

**끝 프레임 편집 이미지 · KR**

`````text
이 사진을 그대로 편집한다. 모델·크롭·카메라·광원 유지. 같은 남색 코트가 이제 왼쪽 어깨에 걸려 있다. 오른손은 왼쪽 쇄골 근처에서 코트 깃을 잡고 왼쪽 아래팔은 비어 있다. 얼굴과 흰 셔츠가 보인다.
`````

**영상 EN**

`````text
Bridge the supplied frames in one continuous fashion take. The right hand finds the collar on the left forearm, grips it and lifts; the left forearm slips out as the hem drops under gravity. Carry the collar to the left shoulder. Let the fabric settle, then hold the second image’s hand placement and shoulder silhouette. Keep the hand-to-collar connection visible through the lift.
`````

**영상 KR**

`````text
두 입력 프레임을 한 번의 연속적인 패션 숏으로 잇는다. 오른손으로 왼쪽 아래팔 위 코트의 깃을 찾아 잡고 들어 올린다. 왼쪽 아래팔이 빠져나오며 자락은 중력에 따라 내려온다. 오른손이 깃을 왼쪽 어깨까지 가져간다. 천이 어깨에 자리를 잡으면 끝 이미지의 손 위치와 어깨 실루엣을 유지한다. 들어 올리는 동안 손과 깃이 맞닿은 지점이 보인다.
`````

**통과 조건** · 손이 잡고 어깨에 닿는 과정 / 끝 자세와 코트 위치 일치

**실패 징후** · 중간에 코트가 순간이동 / 마지막 순간 강제 전환

## 13 골목 추격 · 이어 달리기

영상 연장 / 제작 / 16:9 / 10초 · 핵심 평가 **연결점 속도·자세**

공통 원본은 추적 카메라가 달리는 인물 뒤를 따라가다 오른쪽 벽돌 코너에 닿는 순간 끝나는 클립이다. 마지막 수 걸음이 보이고 원본 끝에 감속·페이드가 없어야 한다. 표기 길이는 추가 생성 구간 목표다.

**영상 EN**

`````text
Continue immediately from the final stride of the supplied clip. Carry the runner’s existing forward momentum and the tracking camera’s speed through the right-hand corner. The same runner passes the brick edge, pushes off into the next stride and enters the adjoining lane. The original sidelight stays on the same world-facing wall. Keep the jacket, travel direction and cadence continuous across the join, then follow for several strides.
`````

**영상 KR**

`````text
입력 클립의 마지막 보폭에서 바로 이어간다. 달리던 인물의 전진 관성과 추적 카메라의 속도를 유지한 채 오른쪽 코너를 돈다. 같은 인물이 벽돌 모서리를 지나 다음 보폭을 내디디며 이어진 골목으로 진입한다. 원래 측광은 공간상 같은 방향을 향한 벽에 남는다. 연결점 전후로 재킷·진행 방향·발 구르는 박자를 잇고 몇 걸음 더 따라간다.
`````

**통과 조건** · 연결점 발 위상·이동 속도 연속 / 코너 뒤 진행 방향·광원 유지

**실패 징후** · 경계에서 재출발 / 지나온 코너 재등장

## 14 설원 · 백호의 포효를 듣는 소녀

I2V / 제작 / 16:9 / 10초 · 핵심 평가 **두 주체의 반응 타이밍**

**첫 프레임 이미지 · EN**

`````text
Wide lateral two-shot on a frozen plain. On the left, a teenage East Asian traveler in a weathered layered coat with snow on her shoulders and frost on her lashes. On the right, a huge white tiger stands side-on facing her across six metres of untouched snow. All feet and paws visible, eye lines meet, fine spindrift crossing the gap. The traveler’s face has natural skin texture and no visible moles or beauty marks.
`````

**첫 프레임 이미지 · KR**

`````text
얼어붙은 평야의 측면 와이드 투샷. 왼쪽에는 낡은 겹옷을 입은 동아시아 십 대 여행자. 어깨에는 눈이 쌓이고 속눈썹에는 서리가 맺혔다. 오른쪽에는 거대한 백호가 옆모습으로 소녀를 향해 서 있다. 둘 사이에는 발자국 없는 눈밭 6미터. 발과 앞발, 서로 마주 보는 시선이 보이고 가는 눈발이 사이를 가로지른다. 소녀의 얼굴은 자연스러운 피부 결을 살리고 점이나 미인점은 보이지 않게 한다.
`````

**영상 EN**

`````text
Hold the distance between them. The tiger draws breath, lifts its muzzle and opens its jaws into a single sustained roar. A cloud of breath rolls sideways in the crosswind; its front paws remain planted. The traveler holds its gaze through the intake, then recoils one short step only after the jaws open. Powder compresses beneath her rear boot. End in the same wide shot with both still facing each other, snow caught on her shoulders. Preserve her facial features throughout; no new facial moles appear.
`````

**영상 KR**

`````text
둘 사이 거리를 유지한다. 백호가 숨을 들이마시고 주둥이를 들어 입을 크게 벌리며 길게 한 번 포효한다. 입김이 옆바람에 밀려가고 앞발은 눈밭에 단단히 붙어 있다. 소녀는 백호가 숨을 들이마시는 동안 그 눈을 바라보다가, 입을 벌린 뒤에야 한 걸음 짧게 물러난다. 뒤쪽 장화 밑에서 가루눈이 눌린다. 같은 와이드 숏에서 둘이 여전히 서로를 향하고 소녀의 어깨에 눈이 쌓인 모습으로 끝낸다. 장면 내내 얼굴 특징을 유지하고 새 점이 생기지 않게 한다.
`````

**통과 조건** · 포효 전후 호랑이 앞발 고정 / 포효 시작 뒤 소녀가 한 발 후퇴

**실패 징후** · 호랑이가 돌진 / 소녀가 먼저 움직이거나 상대를 안 봄

## 15 심야 정비소 · 포털의 반사광

I2V / 제작 / 16:9 / 10초 · 핵심 평가 **VFX와 주변 조명의 상호작용**

**첫 프레임 이미지 · EN**

`````text
Locked wide shot inside an empty repair bay at night. A silver car on the right, shallow puddle on the floor, bare concrete wall opposite the car. A steady warm work lamp at left. Unbroken wall and dark puddle, no portal yet.
`````

**첫 프레임 이미지 · KR**

`````text
밤의 빈 정비소를 고정 와이드로 촬영한다. 오른쪽에 은색 자동차, 바닥에는 얕은 물웅덩이, 차 맞은편에 맨 콘크리트 벽. 왼쪽의 따뜻한 작업등은 일정한 밝기다. 벽은 온전하고 웅덩이는 어둡다. 아직 포털은 없다.
`````

**영상 EN**

`````text
A hairline of electric blue opens vertically on the bare wall, widens into a luminous oval and holds. A narrow curved highlight traces the nearest silver fender; a broken inverted blue oval shivers in the puddle. The distant shelves stay warm and dim. The opening pinches shut from both ends. The blue reflections shrink with it and vanish, leaving the original amber lamp on the car. Hold the restored garage in the same exposure and locked composition.
`````

**영상 KR**

`````text
맨 벽에 머리카락처럼 가느다란 전기빛 파란 선이 수직으로 열려 빛나는 타원으로 넓어진 뒤 잠시 머문다. 가장 가까운 은색 펜더에는 가늘고 굽은 하이라이트가 걸리고, 물웅덩이에서는 거꾸로 비친 파란 타원이 물결을 따라 끊겨 흔들린다. 먼 선반은 따뜻하고 어둡다. 포털이 양 끝에서 오므라들어 닫힌다. 푸른 반사도 함께 줄어 사라지고 차에는 원래의 호박색 작업등만 남는다. 같은 노출과 고정 구도로 복원된 정비소를 잠시 보여준다.
`````

**통과 조건** · 포털 크기에 맞춰 차체·물 반사광 변화 / 닫힌 뒤 원래 광원만 남음

**실패 징후** · 화면 전체 색조만 바뀜 / 포털 소실 뒤 푸른 반사 잔류

## 16 박물관 · 석상 파괴 후 남은 흔적

I2V / 스트레스 / 16:9 / 10초 · 핵심 평가 **사건 이후 상태 보존**

**첫 프레임 이미지 · EN**

`````text
Museum gallery, intact weathered limestone statue on a broad waist-high plinth. A distinctive raised spiral on the statue’s left shoulder. Broad empty upper surface of the plinth directly below. Fixed three-quarter wide shot, raking daylight.
`````

**첫 프레임 이미지 · KR**

`````text
박물관 전시실, 허리 높이의 넓은 좌대에 놓인 온전한 석회암 석상. 석상의 왼쪽 어깨에 도드라진 나선 문양 하나. 바로 아래 좌대 윗면이 널찍하게 비어 있다. 낮은 각도로 들어오는 자연광, 고정 사선 와이드.
`````

**영상 EN**

`````text
A fine crack travels around the spiral on the statue’s left shoulder. One wedge carrying that spiral separates and drops onto the top of the plinth. At impact a low plume of chalk dust rises, briefly veils the wedge and drifts clear. Hold the final frame: the missing wedge is visible in the shoulder, and the detached piece rests below with its spiral still readable. The statue’s face, opposite shoulder and gallery walls stay steady throughout.
`````

**영상 KR**

`````text
석상의 왼쪽 어깨에서 나선 문양 둘레로 가는 균열이 번진다. 나선이 새겨진 쐐기 모양 조각 하나가 떨어져 좌대 윗면에 부딪힌다. 충돌 순간 흰 돌가루가 낮게 피어올라 조각을 잠시 가렸다가 걷힌다. 마지막 화면을 유지한다. 어깨에는 쐐기 모양 빈자리가 있고 아래에 멈춘 조각에서는 나선을 알아볼 수 있다. 석상의 얼굴과 반대쪽 어깨, 전시실 벽은 고정돼 있다.
`````

**통과 조건** · 조각 낙하→충돌→먼지 / 마지막에 빈자리와 나선 조각이 함께 보임

**실패 징후** · 먼지 이전에 파손 결과 출현 / 먼지 뒤 석상이 복원

## 17 심야 호텔 · 세 사람의 인계

T2V / 스트레스 / 16:9 / 15초 · 핵심 평가 **역할·수신자·행동 순서**

**영상 EN**

`````text
Three adults at a low brass hotel counter, all hands visible. A guest in yellow stands center with a silver case; a burgundy bellhop waits left; a clerk in navy stands behind the counter with one red keycard. The guest sets the case down and releases it. The bellhop takes that same case and walks out screen left. Let him clear the frame. Only then does the clerk extend the red card across the counter; the guest takes it, and the clerk’s hand opens empty. End on the guest holding the card. Play the whole exchange in a single fixed wide shot, at an unhurried but purposeful pace.
`````

**영상 KR**

`````text
낮은 황동 호텔 카운터에 성인 세 명, 모두의 손이 보인다. 노란 옷의 손님은 은색 가방을 들고 중앙에, 버건디 유니폼의 벨보이는 왼쪽에, 남색 옷의 직원은 빨간 키카드 한 장을 들고 카운터 뒤에 있다. 손님이 가방을 카운터에 놓고 손을 뗀다. 벨보이가 바로 그 가방을 들어 화면 왼쪽으로 걸어 나간다. 그가 프레임 밖으로 완전히 나갈 때까지 기다린다. 그제야 직원이 카운터 너머로 카드를 내민다. 손님이 받으면 직원이 빈손을 펼친다. 카드가 손님 손에 보이는 채로 끝낸다. 한 번의 고정 와이드 안에서 서두르지 않되 머뭇거리지 않고 진행한다.
`````

**통과 조건** · 손님이 가방을 놓음→벨보이가 같은 가방을 들고 왼쪽 퇴장 / 퇴장 뒤 직원→손님에게 카드 전달, 손님이 보유

**실패 징후** · 카드와 가방 수신자 혼동 / 두 인계를 동시에 처리

## 18 DJ 부스 · 접근에서 선회와 상승까지

I2V / 스트레스 / 16:9 / 15초 · 핵심 평가 **복합 카메라 경로**

**첫 프레임 이미지 · EN**

`````text
From mixer height in the stage wing, a DJ stands still behind a mixing desk. The near corner of the mixer anchors the foreground; an amber lamp is fixed behind the DJ. Audience is downstage beyond the booth to camera right. Three-quarter view, clean stage geometry.
`````

**첫 프레임 이미지 · KR**

`````text
무대 측면에서 믹서 높이로 바라본 DJ 부스. DJ는 믹서 뒤에 선다. 믹서의 가까운 모서리가 전경을 잡고, DJ 뒤에는 고정된 호박색 램프 하나가 있다. 관객은 카메라 오른쪽, 부스 너머 무대 앞쪽에 있다. 사선 구도에서 무대 구조가 뚜렷하다.
`````

**영상 EN**

`````text
Shoot one continuous move in three readable phrases. First glide forward at mixer height: the near fader bank sweeps past faster than the DJ grows. Next arc a quarter circle around the DJ’s right side, arriving at a side profile; the fixed amber lamp shifts behind the silhouette. From that side position crane upward until the top surface of the deck and the crowd beyond the booth open into view together. Ease into the high wide finish. The DJ stays planted, hands on the same deck; carry the stage geometry through every transition.
`````

**영상 KR**

`````text
카메라를 세 구간이 읽히는 하나의 연속 동작으로 움직인다. 먼저 믹서 높이에서 전진한다. 가까운 페이더 열이 빠르게 스치고 DJ는 그보다 천천히 커진다. 이어 DJ의 오른쪽으로 원의 4분의 1만큼 선회해 옆얼굴에 도달한다. 고정된 호박색 램프가 실루엣 뒤에서 위치를 달리한다. 그 측면 위치에서 크레인으로 상승해 데크의 상판과 부스 너머 관객이 함께 드러나게 한다. 높은 와이드 구도에서 부드럽게 멈춘다. DJ의 발은 제자리, 두 손은 같은 데크 위에 둔다. 이동 내내 무대 구조를 유지한다.
`````

**통과 조건** · 접근 시 믹서·DJ 시차 / 약 90도 선회 뒤 상승해 상판과 관객 공개

**실패 징후** · DJ나 무대가 대신 회전 / 컷으로 높이를 건너뜀

## 19 플랫폼 초상 · 24mm와 85mm

T2V A/B / 진단 / 9:16 / 10초 · 핵심 평가 **같은 얼굴 크기에서의 원근 차이**

A와 B 모두 눈높이와 인물 크기, 실제 장면 치수를 맞춘다. 카메라 거리와 초점거리를 한 쌍으로 바꾼다. 시계 위치·크기나 인물 프레이밍이 처음부터 서로 다르면 원근 비교는 판정 보류한다.

**영상 A · 24mm · EN**

`````text
A woman in a rust coat stands on a quiet platform at blue hour. A round station clock is five metres behind her; identical pillars recede along the platform. Eye-level frontal portrait, top of hair to chin occupies one third of frame height, eyes on the upper third. Use a 24 mm full-frame-equivalent lens from close range; position the camera to meet the framing. Keep the clock face and pillar edges legible in deep focus. She blinks once and remains on her mark. Locked shot, natural evening light. The woman’s face has natural skin texture and no visible moles or beauty marks.
`````

**영상 A · 24mm · KR**

`````text
해 질 무렵 조용한 플랫폼에 적갈색 코트의 여성이 서 있다. 5미터 뒤에는 둥근 역 시계, 플랫폼을 따라 같은 모양의 기둥이 줄지어 있다. 눈높이 정면 초상. 머리 꼭대기부터 턱까지가 화면 높이의 3분의 1, 눈은 위쪽 3분할선에 위치한다. 풀프레임 환산 24mm 렌즈로 가까운 거리에서 이 구도를 맞춘다. 깊은 초점으로 시계 문자판과 기둥 모서리가 읽히게 한다. 여성이 한 번 눈을 깜박이고 제자리에 머문다. 고정 숏, 자연스러운 저녁빛. 여성의 얼굴은 자연스러운 피부 결을 살리고 점이나 미인점은 보이지 않게 한다.
`````

**영상 B · 85mm · EN**

`````text
A woman in a rust coat stands on a quiet platform at blue hour. A round station clock is five metres behind her; identical pillars recede along the platform. Eye-level frontal portrait, top of hair to chin occupies one third of frame height, eyes on the upper third. Use a 85 mm full-frame-equivalent lens from farther back; position the camera to meet the framing. Keep the clock face and pillar edges legible in deep focus. She blinks once and remains on her mark. Locked shot, natural evening light. The woman’s face has natural skin texture and no visible moles or beauty marks.
`````

**영상 B · 85mm · KR**

`````text
해 질 무렵 조용한 플랫폼에 적갈색 코트의 여성이 서 있다. 5미터 뒤에는 둥근 역 시계, 플랫폼을 따라 같은 모양의 기둥이 줄지어 있다. 눈높이 정면 초상. 머리 꼭대기부터 턱까지가 화면 높이의 3분의 1, 눈은 위쪽 3분할선에 위치한다. 풀프레임 환산 85mm 렌즈로 더 먼 거리에서 이 구도를 맞춘다. 깊은 초점으로 시계 문자판과 기둥 모서리가 읽히게 한다. 여성이 한 번 눈을 깜박이고 제자리에 머문다. 고정 숏, 자연스러운 저녁빛. 여성의 얼굴은 자연스러운 피부 결을 살리고 점이나 미인점은 보이지 않게 한다.
`````

**통과 조건** · 같은 얼굴 크기에서 B의 시계가 상대적으로 크게 보임 / B에서 배경 기둥 간격의 원근 압축을 읽을 수 있음

**실패 징후** · 얼굴 크기부터 다름 / 흐림만 달라지고 원근 단서가 같음

## 20 수집가의 진열장 · 열두 피규어

I2V / 스트레스 / 16:9 / 10초 · 핵심 평가 **다량 에셋의 개별 보존**

**첫 프레임 이미지 · EN**

`````text
Straight-on catalogue photograph of three long open shelves, exactly four clearly separated palm-sized figures per shelf. Left to right: top, horned red robot, yellow duck, blue astronaut, ivory bear; middle, green frog, transparent rabbit, orange fox, silver diver; bottom, purple owl, brown dog, striped cat, pink seal. All twelve fully visible with generous side margins, distinct silhouettes, even display lighting.
`````

**첫 프레임 이미지 · KR**

`````text
긴 개방형 선반 세 단을 정면에서 찍은 카탈로그 사진. 단마다 손바닥 크기 피규어 네 개씩, 사이가 떨어져 있다. 왼쪽부터 윗단은 외뿔 빨간 로봇·노란 오리·파란 우주인·아이보리 곰, 중간은 초록 개구리·투명 토끼·주황 여우·은색 잠수부, 아랫단은 보라 부엉이·갈색 개·줄무늬 고양이·분홍 물범. 열두 개 모두 보이고 좌우에 넉넉한 여백, 식별되는 실루엣과 균일한 진열 조명.
`````

**영상 EN**

`````text
Make a short, slow lateral slider move to camera right, less than one figurine width. Keep all three shelves and their outer ends in frame. Let side faces of the toys gradually appear; the figures themselves stay planted in their original slots. Give the translucent rabbit a subtle traveling reflection as the angle changes. Settle at the new viewpoint and hold long enough to count four figures on each shelf and identify their immediate neighbors.
`````

**영상 KR**

`````text
카메라를 오른쪽으로 피규어 하나의 폭보다 짧게, 천천히 수평 이동한다. 세 선반의 양쪽 끝을 계속 프레임 안에 둔다. 장난감의 옆면이 조금씩 드러나고 피규어들은 원래 칸에 고정돼 있다. 시점이 달라지며 투명 토끼 표면에 작은 반사광이 흐른다. 새 시점에 멈춰 단마다 네 개를 세고 바로 옆 피규어를 알아볼 만큼 오래 보여준다.
`````

**통과 조건** · 세 단 모두 네 개씩 유지 / 외뿔 로봇·투명 토끼·줄무늬 고양이의 이웃과 형태 유지

**실패 징후** · 둘이 합쳐져 다른 개체로 재등장 / 선반 사이로 표식 이동

## 21 레코드숍 · 가림을 통과하는 참조 인물

R2V / 스트레스 / 16:9 / 10초 · 핵심 평가 **인물·세트의 동시 보존**

**인물 참조 이미지 · EN**

`````text
Full-length neutral studio portrait of an adult with a blunt black bob, cropped blue jacket with a yellow sun patch on the left chest, dark straight trousers and white shoes. Face and patch readable.
`````

**인물 참조 이미지 · KR**

`````text
일자 검은 단발, 왼쪽 가슴에 노란 해 패치가 달린 짧은 파란 재킷, 어두운 일자 바지와 흰 신발을 착용한 성인의 중립적인 스튜디오 전신 초상. 얼굴과 패치가 보인다.
`````

**장소 참조 이미지 · EN**

`````text
Empty record shop from a fixed interior viewpoint. Entrance at rear left, one narrow red structural column midway down the aisle, oak counter at front right. The line from entrance to counter passes behind the column. Floor tile grid and all three landmarks visible.
`````

**장소 참조 이미지 · KR**

`````text
고정된 실내 시점에서 본 빈 레코드숍. 뒤쪽 왼쪽에 출입구, 통로 중간에 폭이 좁은 빨간 구조 기둥 하나, 앞쪽 오른쪽에 참나무 카운터가 있다. 입구와 카운터를 잇는 길이 기둥 뒤를 지난다. 격자 바닥과 세 구조물이 모두 보인다.
`````

**영상 EN**

`````text
Use the supplied shop as the set and the supplied person as the actor. From the fixed interior viewpoint, follow their progress with the eye only: they enter at rear left and walk toward the front-right counter. The red column passes in front of the moving body, briefly hiding the sun patch. The same actor emerges on the other side, growing naturally larger along the tile grid. They stop at the counter and turn the patch toward camera. Hold the entrance, column and counter at fixed screen positions.
`````

**영상 KR**

`````text
장소 참조의 레코드숍을 세트로, 인물 참조의 사람을 배우로 사용한다. 고정된 실내 시점에서 눈으로만 인물을 따라간다. 뒤쪽 왼편 입구로 들어온 배우가 앞쪽 오른편 카운터로 걸어온다. 빨간 기둥이 보행 중인 몸 앞을 가로질러 가슴의 해 패치를 잠시 가린다. 같은 배우가 반대편으로 나오며 바닥 타일의 깊이에 맞춰 자연스럽게 커진다. 카운터 앞에 멈춰 패치가 카메라를 향하게 몸을 돌린다. 출입구·기둥·카운터는 화면상의 같은 자리에 둔다.
`````

**통과 조건** · 가림 전후 얼굴·패치·체형 유지 / 바닥 깊이와 가림 순서 일치, 세 구조물 고정

**실패 징후** · 기둥이 인물을 따라 이동 / 재등장 때 옷이나 체형 교체

## 22 막차 뒤의 플랫폼 · 돌리 줌

I2V / 스트레스 / 9:16 / 10초 · 핵심 평가 **동시 돌리·화각 변화**

**첫 프레임 이미지 · EN**

`````text
Chest-up frontal portrait of a lone commuter on an empty station platform. Face centered, hairline and chin clearly framed. A large readable analog clock and a row of straight pillars recede behind her. Compressed telephoto perspective, deep focus, level horizon. The commuter’s face has natural skin texture and no visible moles or beauty marks.
`````

**첫 프레임 이미지 · KR**

`````text
빈 역 승강장에 혼자 선 승객의 정면 가슴 위 초상. 얼굴은 중앙, 머리선과 턱이 분명하게 보인다. 뒤로 큰 아날로그 시계와 직선 기둥 열이 이어진다. 압축된 망원 원근감, 깊은 초점, 수평선은 반듯하다. 여성 승객의 얼굴은 자연스러운 피부 결을 살리고 점이나 미인점은 보이지 않게 한다.
`````

**영상 EN**

`````text
The commuter stands absolutely still. Dolly straight toward her while continuously zooming out from a longer to a wider field of view. Counterbalance the two moves so her hairline and chin stay at nearly the same heights in frame. Behind her, the distant station clock becomes smaller relative to her head and the line of pillars appears to stretch away. Keep their edges straight, the horizon level and the focal plane on her eyes. Ease both moves to a simultaneous stop and hold. Preserve her facial features throughout; no new facial moles appear.
`````

**영상 KR**

`````text
승객이 꼼짝하지 않고 서 있다. 카메라는 승객을 향해 곧게 전진하면서 동시에 망원 쪽에서 넓은 화각으로 연속 줌아웃한다. 두 움직임을 상쇄해 화면에서 머리선과 턱의 높이를 거의 일정하게 맞춘다. 뒤쪽의 먼 시계는 머리보다 상대적으로 작아지고 기둥 줄은 멀리 늘어나는 듯 보인다. 모서리는 곧게, 수평선은 반듯하게 두고 초점은 눈에 둔다. 전진과 줌아웃을 동시에 부드럽게 끝내고 그 구도를 유지한다. 장면 내내 얼굴 특징을 유지하고 새 점이 생기지 않게 한다.
`````

**통과 조건** · 머리 높이는 거의 고정 / 시계는 얼굴 대비 작아지고 기둥 직선 유지

**실패 징후** · 디지털 확대만 실행 / 배경이 고무처럼 휘거나 얼굴이 늘어남
