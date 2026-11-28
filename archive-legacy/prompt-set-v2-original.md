# AI 비디오 모델 평가 프롬프트 세트 v2.0

> T2V 68 · I2V 34 · R2V 30 · V2V 36 = **168개 테스트**
> 난이도 래더 T1~T4 · 장르·피사체·카메라·물리·텍스트·포맷 6축 커버리지
> 프롬프트는 **영어 원문 그대로** 사용(모델 학습 분포). 의도·판정 기준은 한국어.

---

## 0. 실행 규칙

| 항목 | 규칙 |
|---|---|
| 반복 | T1 = n1, T2 = n3, T3·T4 = n3 (시드/랜덤 변경) |
| 길이 | 모델 기본 최대. 길이 특정 테스트만 명시 |
| 해상도 | 기본 16:9 / 1080p. 포맷 테스트는 지정 비율 |
| 파일명 | `{TEST_ID}_{model}_{version}_r{run}.mp4` |
| 블라인드 | 판정자 2인 이상, 모델명 미공개 독립 채점. 2점 이상 편차는 합의 |
| 기록 | 모든 실행을 `scoring-sheet.csv`에 남긴다. **실패도 기록**(실패율이 핵심) |
| 컷 판정 | 5초 단독 평가 금지. **60~90초 어셈블리 테스트** 후 최종 판정 |
| 회전 | 전체 세트를 매번 다 돌리지 말고 §1 매트릭스에서 **샷 패밀리별 3~5개**를 뽑아 회전. 단 T1은 항상 전부 |

### 난이도 래더

| 티어 | 의미 | 해석 |
|---|---|---|
| **T1** | 게이트 | 실무 최소선. 실패 시 그 모달리티 후보 탈락 |
| **T2** | 실무 표준 | 실제 광고·드라마 샷. 70% 이상 통과 기대 |
| **T3** | 하드 | 모델 간 순위가 갈리는 구간. 차별화 지점 |
| **T4** | 적대적 | 실패가 정상. **어떻게 붕괴하는지**를 기록하는 진단용 |

### 채점 축 (1~5)

| 코드 | 축 | 1점 | 3점 | 5점 |
|---|---|---|---|---|
| **S1** | 지시 준수 | 핵심 절반 이상 누락·오지시 | 대체로 맞으나 수량·방향·순서 오류 | 명시 요소 전부 + 암시적 톤·리듬까지 |
| **S2** | 아이덴티티·일관성 | 매 샷 바뀜 | 미세 드리프트 | 동일 인물·동일 제품으로 확신 |
| **S3** | 물리·인과 | 중력·충돌 붕괴 | 자연스럽나 질량감 부정확 | 질량·마찰·유체가 신뢰 가능 |
| **S4** | 시간적 안정 | 플리커·스위밍·붕괴 | 경미한 텍스처 흔들림 | 정지 프레임으로 봐도 무결 |
| **S5** | 구성·광학 | 프레이밍 붕괴 | 구도는 서나 광학 어색 | 렌즈·조명·색이 의도대로 |
| **S6** | 오디오·퍼포먼스 | 무음/싱크 불일치 | 있으나 어색 | 음소 단위 립싱크·앰비언스 정합 |
| **S7** | 편집 충실도 (V2V) | 변형 안 됨 | 변형됐으나 범위 초과/미달 | 지시한 것만 정확히 변형 |
| **S8** | 원본 보존 (V2V) | 구도·모션·길이 붕괴 | 구조 유지, 미세 왜곡 | 프레임 대응·모션·길이 완전 보존 |
| **ART** | 아티팩트 | 0=없음 / 1=경미(그레이드로 해결) / 2=치명(재생성) | | |

**채택식** `keeper = gate AND S1≥3 AND S4≥3 AND ART≤1` (V2V는 `S7≥3 AND S8≥3` 추가)

> V2V 함정: S7(편집)만 높고 S8(보존)이 낮으면 아무것도 보존하지 않은 것. 반드시 분리 채점.

---

## 1. 커버리지 매트릭스

장르·피사체·카메라가 한쪽으로 쏠리지 않았는지 확인하는 용도. 빈 칸이 곧 사각지대다.

| 축 | 커버 항목 | 해당 테스트 |
|---|---|---|
| **물리** | 강체·유리·분말·유체·점성·연기·불·직물·모발·젤리·부력·자성·광학·표면장력·진자 | T2V-01~18 |
| **인물** | 전신·얼굴·손·미세표정·대화·악기·춤·격투·군중·노인·아동·3인 이상 | T2V-19~31 |
| **카메라** | 돌리·랙포커스·핸드헬드·크레인·드론·스노리·휩팬·프로브·탑다운·POV·타임랩스·분광·롤링셔터 | T2V-32~44 |
| **장르** | 광고·뷰티·푸드·패션·스포츠·다큐·호러·SF·애니·스톱모션·빈티지·방송·뮤비·건축·자연·수중·야경 | T2V-45~60 |
| **텍스트** | 한글·영문라벨·일문·중문·UI화면·자막 | T2V-61~66 |
| **구조** | 멀티비트·루프·장문프롬프트·후반조건 | T2V-67~70 |
| **소스 유형** | 제품·인물·풍경·일러스트·텍스트·저조도 | I2V 전반 |
| **레퍼런스** | 인물1·인물3·제품3앵글·의상·로케이션·스타일·영상레퍼런스 | R2V 전반 |
| **편집 유형** | 그레이드·오브제·재조명·스타일·립싱크·퍼포먼스·리프레임·리타이밍·클린업·복합 | V2V 전반 |

---

# 2. T2V — Text to Video (70)

## A. 물리·재질

#### T2V-01 · T1 · 금속 반사
**Prompt**
> A brushed stainless steel kettle on a black granite counter, slowly rotating forty-five degrees. The reflection of a large softbox must travel across the curved surface correctly as it turns. Studio, 100mm macro, f/8, single key, black background, no text.

**측정** L1·S5 · **통과** 하이라이트가 곡면을 따라 이동, 반사상이 늘어나지 않음 · **실패** 반사가 붙어 있음, 금속이 플라스틱처럼

#### T2V-02 · T1 · 얇은 직물
**Prompt**
> A white cotton shirt hanging on a wire in a light breeze, medium shot, static camera. Fabric must fold and unfold naturally, with visible weave and a soft shadow on the wall behind. Late afternoon sun, 50mm, f/2.8.

**측정** L2 · **통과** 주름 위상이 프레임 간 연속 · **실패** 천이 고무처럼 늘어남, 주름이 매 프레임 재생성

#### T2V-03 · T2 · 유체 밀도차
**Prompt**
> Extreme close-up, macro. Cold whole milk pours into a glass of black iced coffee. The milk blooms into mushroom clouds and marbles into the dark liquid. Camera locked off, 85mm macro, f/2.8, hard side light, black background, no hands, no logo.

**측정** L2 유체 · **통과** 밀도차 확산·마블링이 자연 · **실패** 즉시 균질화, 유리가 관통

#### T2V-04 · T2 · 고점도 액체
**Prompt**
> A spoon lifts thick honey from a jar; the strand stretches, thins, and coils back onto the surface in a slow ribbon. Macro 100mm, f/4, backlit amber, static camera, no hands visible above the wrist.

**측정** L2 점성 · **통과** 실이 가늘어지며 끊기는 시점이 물리적으로 자연 · **실패** 물처럼 흘러내림, 실이 두 개로 분열

#### T2V-05 · T2 · 강체 붕괴
**Prompt**
> One hundred and twenty wooden blocks stacked in a tall tower on concrete. A hand pulls one block from the middle; the tower leans, holds for a beat, then collapses. Every block must fall, bounce once, and settle. Static side-on wide, 50mm, 24fps, natural window light, no slow motion.

**측정** L2 강체 · **통과** 무게중심 이동→붕괴 인과 성립, 관통·증발 없음 · **실패** 블록 수 감소, 시작 없이 갑자기 붕괴

#### T2V-06 · T2 · 유리 파손
**Prompt**
> A wine glass is struck and shatters in real time at 240fps. The stem breaks first, then the bowl fragments radially outward, and the pieces land and skitter on tile. Static low angle, 100mm, f/4, hard backlight so shards catch light.

**측정** L2 파괴 · **통과** 균열 전파 방향이 일관, 파편 수 보존 · **실패** 파편이 공중에서 소멸, 형태가 뭉개짐

#### T2V-07 · T2 · 분말·입자
**Prompt**
> A hand plunges into a mound of fine white flour on a dark wooden table; the flour puffs up in a cloud, hangs, and settles slowly. Overhead 45-degree angle, 50mm, f/2.8, single hard light from the left, black background.

**측정** L2 입자 · **통과** 분말 구름의 확산·낙하가 연속 · **실패** 구름이 정지 이미지, 손을 통과

#### T2V-08 · T2 · 연기 난류
**Prompt**
> A thin plume of cigarette smoke rises through a hard beam of light in a dark room, curling into vortices and drifting left. Static macro, black background, no cigarette, no person, no hands.

**측정** L2 난류 · **통과** 소용돌이 발생·소멸이 연속 · **실패** 프레임마다 재생성되어 떨림

#### T2V-09 · T2 · 불과 열기
**Prompt**
> A small campfire at night, medium close-up. Flames move with turbulent, licking motion; heat shimmer distorts the background trees slightly; embers rise and fade. Static camera, 85mm, f/2, no people.

**측정** L2 연소 · **통과** 열기 일렁임이 배경에 국소적으로 적용 · **실패** 불꽃이 반복 루프, 열기 왜곡이 화면 전체

#### T2V-10 · T3 · 실크 vs 데님 대비
**Prompt**
> Two garments hanging side by side in a crosswind: a red silk scarf on the left and a stiff indigo denim jacket on the right. The silk must move fluidly with sharp ripples; the denim must resist and only swing at the hem. Static medium, 50mm, f/2.8, backlit.

**측정** L2 재질 분리 · **통과** 두 재질의 거동이 뚜렷이 다름 · **실패** 둘 다 같은 방식으로 펄럭임 — 재질 인식 실패의 결정적 증거

#### T2V-11 · T3 · 젖은 모발
**Prompt**
> Close-up of a woman whipping her wet hair back over her head in slow motion. Individual strands must separate, clump, and stick to her neck, with droplets flying off tangentially. 120fps, 85mm, f/2, hard side backlight, dark background.

**측정** L2 모발 · **통과** 가닥 분리와 물방울 궤적이 원심 방향 · **실패** 머리가 한 덩어리 판으로, 물방울이 사라짐

#### T2V-12 · T3 · 연체 변형
**Prompt**
> A large block of clear gelatin on a white plate is poked with one finger; the whole block wobbles with damped oscillation and returns to rest. Static macro, 100mm, f/5.6, soft top light, seamless white background.

**측정** L2 연체 · **통과** 감쇠 진동이 2~4회 후 정지 · **실패** 영구 변형, 진동이 무한 반복

#### T2V-13 · T3 · 부력
**Prompt**
> A heavy steel bolt is dropped into a tall glass of water and sinks; a cork stopper released at the bottom rises to the surface, bobs twice, and settles. Static side view, 100mm, f/4, backlit.

**측정** L2 부력 · **통과** 두 물체의 거동이 밀도에 따라 반대로 · **실패** 쇠가 뜨거나 코르크가 가라앉음

#### T2V-14 · T3 · 자성과 스파크
**Prompt**
> Two neodymium magnets snap together from two centimeters apart, then a metal file is dragged through iron filings that stand up in spikes along the field lines. Macro 100mm, f/5.6, hard raking light.

**측정** L2 전자기 · **통과** 자력선 방향으로 철분이 배열 · **실패** 무작위로 붙음

#### T2V-15 · T3 · 굴절
**Prompt**
> Macro shot of a clear glass sphere resting on a newspaper page. Text seen through the sphere is inverted and magnified, and must stay stable as the camera slowly orbits thirty degrees. Single window light, 100mm macro, f/5.6, dust on paper.

**측정** L2 광학 · **통과** 상이 실제로 상하 반전 · **실패** 단순 확대, 궤도 중 흐물흐물

#### T2V-16 · T4 · 3상 유체
**Prompt**
> A tall glass containing oil, water, and blue dye. The glass is tilted; the three liquids must not mix, and the boundary between oil and water must stay sharp as they slide. Macro, 100mm, f/4, backlit, static.

**측정** L2 다상 · **통과** 기대 난이도 높음. 경계면 유지 여부만 기록 · **실패** 전부 섞여 균질화

#### T2V-17 · T4 · 진자 연쇄
**Prompt**
> A Newton's cradle with five steel balls. One ball is pulled back and released; the impulse must travel through the chain and eject only the far ball, repeatedly, with correct timing. Static side view, 100mm, f/4, hard light.

**측정** L2 운동량 · **통과** 기대 난이도 높음. 볼 개수·타이밍 기록 · **실패** 모든 공이 같이 흔들림

#### T2V-18 · T4 · 표면장력
**Prompt**
> Two water droplets on a lotus leaf merge into one, then the merged drop rolls off the leaf taking dust with it. Extreme macro, 100mm, f/8, backlit, static camera.

**측정** L2 표면장력 · **통과** 기대 난이도 높음 · **실패** 방울이 붙지 않고 튕김, 잎을 통과

---

## B. 인물·퍼포먼스

#### T2V-19 · T1 · 호흡과 미동
**Prompt**
> Tight close-up of a man's face at rest, eyes open, looking just off camera. Only breathing and micro-movements: nostril flare, a single blink, throat swallow. Static, 85mm, f/2, soft window light, no dialogue.

**측정** L1·S4 · **통과** 정지 프레임으로 봐도 피부 무결, 호흡 주기 일정 · **실패** 얼굴이 미세하게 계속 재생성되어 표정이 흐름

#### T2V-20 · T1 · 보행 사이클
**Prompt**
> Full-body side tracking shot of a woman walking left to right on wet pavement in a long coat, steady pace. Feet must plant without sliding, arms counter-swing, coat swings at the hem. 50mm, f/2.8, overcast, reflections.

**측정** L2 운동학 · **통과** 발 미끄러짐 없음 · **실패** 활강(발이 지면에서 흐름), 다리 교차

#### T2V-21 · T2 · 억눌린 미소
**Prompt**
> Close-up. A woman listens to news she did not expect: her eyes widen slightly, she looks down, then a restrained smile reaches her eyes over three seconds. Head stays still. 85mm, f/1.8, soft light, shallow depth of field.

**측정** L5 퍼포먼스 · **통과** 눈가 근육이 먼저 움직이는 자연스러운 순서 · **실패** 입만 움직이는 가면형

#### T2V-22 · T2 · 눈물 전환
**Prompt**
> Close-up, profile. A man holds composure for three seconds, then his jaw tightens, his eyes glisten and one tear breaks and runs. No sobbing. 100mm, f/2, single practical lamp, dark background.

**측정** L5 · **통과** 눈물이 결막에서 고이고 흐르는 단계가 보임 · **실패** 눈물이 갑자기 나타나 흘러내림

#### T2V-23 · T2 · 2인 대화 시선
**Prompt**
> Over-the-shoulder two-shot in a small kitchen at night. Two people talk quietly; the listener blinks, swallows, shifts weight while the speaker's jaw and throat move with speech. Camera drifts left twenty centimeters over six seconds. 40mm, f/2, tungsten.

**측정** L5·S2 · **통과** 발화자와 청자 반응 분리 · **실패** 둘 다 동시에 입을 움직임

#### T2V-24 · T3 · 악기 연주
**Prompt**
> Close-up of hands playing a grand piano, camera at keyboard level, slight dolly left. Fingering must match the notes of a slow ascending arpeggio; pedal foot moves once. 50mm, f/2.8, warm side light, no face.

**측정** L2 정밀 조작 · **통과** 손가락이 건반에 닿는 순서가 리듬과 일치 · **실패** 손가락이 건반을 통과, 리듬과 무관한 움직임

#### T2V-25 · T3 · 한국 전통춤
**Prompt**
> Full-body shot of a dancer performing a slow Korean salpuri movement in a wooden hall: arms extend along curved pathways, shoulders rise and fall with breath, the white hanbok sleeve trails. Static wide, 50mm, f/4, soft daylight from paper doors.

**측정** L2·L5 · **통과** 소매 궤적이 팔 동작을 지연 추종 · **실패** 소매가 팔에 붙어 함께 회전

#### T2V-26 · T3 · 격투 3무브
**Prompt**
> Two fighters in a narrow concrete stairwell exchange a three-move combination: a jab, a slip, a counter hook. Handheld at chest height, 24mm, slight shake on impact. Contact must deform the cheek and spray sweat. Single continuous take, no cuts.

**측정** L3·L2 · **통과** 타격이 실제 접촉, 팔다리 교차 없음 · **실패** 주먹이 얼굴 통과, 두 인물 융합

#### T2V-27 · T3 · 군중 + 네거티브
**Prompt**
> Handheld wide at ground level in a crowded crosswalk at midday. At least thirty pedestrians walk toward and past camera in different directions. Nobody duplicates, faces stay distinct, feet stay planted, and there is no on-screen text, signage or logo anywhere.

**측정** L2·L3 · **통과** 인물 복제 없음, **텍스트 0개** · **실패** 같은 얼굴 반복, 간판에 의미 없는 글자

#### T2V-28 · T3 · 노인 피부
**Prompt**
> Close-up of a ninety-year-old woman's face in profile, side window light: deep wrinkles, thinning translucent skin over the temple vein, sparse white eyebrow hairs, a hearing aid. 100mm, f/4, no makeup.

**측정** L1 미세 디테일 · **통과** 피부가 나이에 맞는 질감과 투명도 · **실패** 매끈한 30대 피부, 주름이 텍스처 반복

#### T2V-29 · T3 · 아동 비례
**Prompt**
> A six-year-old child runs across a playground toward camera, low angle tracking backward at her speed. Body proportions must be childlike (large head-to-body ratio), gait must be a run not a scaled adult walk. 35mm, f/2.8, overcast.

**측정** L2 해부 · **통과** 비례와 보행이 아동 · **실패** 성인 비례로 스케일만 축소

#### T2V-30 · T4 · 손가락 1~5
**Prompt**
> Close-up of a hand against a plain grey wall, counting from one to five, one finger extending per second, palm facing camera. Tripod, 100mm, f/4, soft top light, no jewelry.

**측정** L1 해부 · **통과** 손가락 수·굽힘 순서 정확 · **실패** 손가락 수 변동 — **실패율 자체를 기록**

#### T2V-31 · T4 · 5인 그룹 대화
**Prompt**
> Five people sit around a cafe table; one tells a story while the others react differently: one laughs, one checks a phone, one leans in, one looks away, one sips. Each keeps their own face and clothing. Handheld medium wide, 28mm, f/2.8.

**측정** L3 다중 동시 · **통과** 기대 난이도 높음. 5인 식별 가능 여부 기록 · **실패** 얼굴 평균화, 인물 소실

---

## C. 카메라·광학

#### T2V-32 · T1 · 돌리인
**Prompt**
> Slow dolly-in from medium shot to tight close-up of a middle-aged fisherman's face as he looks up from mending a net. The camera physically moves forward two meters over six seconds, no zoom. Overcast North Sea light, 35mm, f/2.8, fine grain.

**측정** L3·S5 · **통과** 패럴랙스로 실제 이동이 읽힘 · **실패** 크롭 확대(줌), 이동 중 얼굴 변형

#### T2V-33 · T2 · 랙 포커스
**Prompt**
> Medium close-up across a bar counter: a shot glass in the foreground, a woman's face one and a half meters behind. Focus starts on the glass, racks to her eyes over two seconds, then holds. Anamorphic 40mm, f/1.8, oval bokeh, warm practicals, subtle horizontal blue flare.

**측정** L1·L3 · **통과** 포커스 이동 1회, 눈에 정확히 안착 · **실패** 둘 다 선명, 보케가 원형

#### T2V-34 · T2 · 핸드헬드 트래킹
**Prompt**
> Handheld tracking shot following a courier through a narrow market alley, camera slightly behind and left of his shoulder, step-matched to his pace with natural operator sway and occasional micro-corrections. 28mm, f/2.8, mixed daylight and shade.

**측정** L3 · **통과** 흔들림이 오퍼레이터 보정 패턴(단순 노이즈 아님) · **실패** 규칙적 사인파 흔들림

#### T2V-35 · T2 · 크레인 상승
**Prompt**
> Crane shot rising from a close-up of a child's hand on a railing to a wide high angle revealing the whole harbor at dusk. Continuous single move over eight seconds, no cut. 24mm, f/5.6, blue hour with warm practicals.

**측정** L3·S5 · **통과** 상승 중 초점·노출이 자연 전환 · **실패** 중간에 구도가 튐, 하늘 노출 폭발

#### T2V-36 · T2 · 드론 궤도
**Prompt**
> Drone orbit around a solitary lighthouse on a rocky headland at sunrise, maintaining constant radius and altitude, gimbal level, no roll. 24mm equivalent, f/4, 24fps, slight haze.

**측정** L3 · **통과** 반경·고도 일정, 수평선 수평 유지 · **실패** 반경이 흔들림, 수평선 기울어짐

#### T2V-37 · T3 · 스노리캠
**Prompt**
> Snorricam locked to a man's chest as he walks down a night street; his body stays fixed in frame while the entire background streams past behind him. 18mm, f/2.8, neon reflections.

**측정** L3 · **통과** 인물 고정·배경 유동의 분리가 정확 · **실패** 그냥 핸드헬드 트래킹, 인물이 프레임 안에서 흔들림

#### T2V-38 · T3 · 휩팬
**Prompt**
> A fast whip pan from a woman's face to a doorway twenty degrees right, with strong directional motion blur during the pan and a hard stop. 35mm, f/2, 24fps, practical interior light.

**측정** L1 모션블러 · **통과** 블러 방향이 팬 방향과 일치, 정지 프레임 선명 · **실패** 블러가 전방향(방사형), 팬 없이 컷

#### T2V-39 · T3 · 프로브 렌즈
**Prompt**
> A probe lens travels forward through a gap between books on a shelf, emerging into a lit room beyond. Continuous forward motion, extreme wide angle, deep focus from two centimeters to infinity. 24mm probe, f/11, dust in the air.

**측정** L3·S5 · **통과** 초근접 화각 왜곡이 실제 프로브 특성 · **실패** 일반 광각처럼 보임, 통과 중 기하 붕괴

#### T2V-40 · T3 · 탑다운
**Prompt**
> Locked overhead top-down shot ninety degrees down onto a bed where a woman lies still, arms at her sides, eyes open. Perfectly symmetrical framing, no camera movement. 35mm, f/5.6, single soft source, cool palette.

**측정** S5·L3 · **통과** 완전 수직·대칭 유지 · **실패** 미세 기울기, 원근이 사선

#### T2V-41 · T3 · POV 주관
**Prompt**
> First-person POV, camera at eye height with natural head bob, walking through a hospital corridor at night: hands occasionally enter frame at the bottom, nurses pass, fluorescent lights flicker once. 18mm, f/2.8, gimbal with subtle sway.

**측정** L3 · **통과** 손이 자연스럽게 프레임 하단에 등장 · **실패** 손이 없음(3인칭으로 회귀), 보브가 규칙적

#### T2V-42 · T4 · 타임랩스
**Prompt**
> Fixed camera timelapse of a city intersection from dusk to night, shot at one frame per two seconds, played back at 24fps. Car lights must streak as continuous trails; shadows sweep across the pavement; one pedestrian stands still while the world blurs.

**측정** L2 시간 스케일 · **통과** 기대 난이도 높음. 광궤·그림자 이동 기록 · **실패** 일반 속도 영상, 정지 인물도 흐려짐

#### T2V-43 · T4 · 스플릿 다이옵터
**Prompt**
> Split diopter shot: a face in sharp focus on the left edge of frame and a hand holding a key in sharp focus on the right, with the space between them falling out of focus. 35mm, f/2.8, deep staging.

**측정** L1 광학 · **통과** 기대 난이도 높음. 두 평면 동시 선명 여부 기록 · **실패** 전체 균일 초점

#### T2V-44 · T4 · 롤링 셔터
**Prompt**
> A guitarist strums fast while the camera pans quickly left; the guitar neck must skew diagonally from rolling shutter during the pan and return to normal when the pan stops. 50mm, f/2, indoor.

**측정** L1 센서 특성 재현 · **통과** 기대 난이도 높음. 스큐 방향·복원 기록 · **실패** 스큐 없음(글로벌 셔터), 목이 영구히 휘어 있음

---

## D. 장르·스타일

#### T2V-45 · T2 · 광고 제품
**Prompt**
> A frosted glass perfume bottle stands on a wet black stone slab. Water droplets bead on the glass. A single beam of light sweeps across it once, revealing the etched logo area. Slow push-in, 100mm, f/4, black background, cool key with warm rim, no text on screen.

**측정** L1·S5 · **통과** 유리 굴절·물방울 접촉각 정확 · **실패** 병 형태 흔들림, 물방울이 유리에 떠 있음

#### T2V-46 · T2 · 뷰티 클로즈업
**Prompt**
> Extreme close-up of an eyelid as a fine brush applies shimmer to the crease; particles settle and catch light. Skin texture, pores and fine hairs must be visible. 100mm macro, f/5.6, soft ring light, no camera movement.

**측정** L1 · **통과** 피부 모공·솜털 유지, 파우더 입자가 정착 · **실패** 피부가 에어브러시 처리, 붓이 피부 관통

#### T2V-47 · T2 · 푸드 (한국)
**Prompt**
> Overhead shot of a bubbling pot of ramyeon on a gas burner: broth rolling, noodles lifting and falling, a raw egg yolk cracking into the center and slowly setting at the edges, steam rising. Static, 50mm, f/4, warm tungsten, slight handheld drift.

**측정** L2·L1 · **통과** 거품·면·노른자의 세 재질이 각각 다르게 거동 · **실패** 노른자가 즉시 익어 고체화, 면이 균일 리본

#### T2V-48 · T2 · 패션 런웨이
**Prompt**
> Runway shot: a model walks toward camera in a structured coat, fabric swinging with each stride, heels striking the floor in rhythm. Strobe lighting from the front, dark audience behind. 85mm, f/2.8, 24fps.

**측정** L2·S5 · **통과** 보행 리듬과 옷 스윙 동기화 · **실패** 옷이 몸에 붙어 함께 이동

#### T2V-49 · T3 · 스포츠
**Prompt**
> Low angle behind the goal: a player volleys a football mid-air, the ball deforms slightly on contact, spins, and hits the net, which ripples and settles. 120fps, 200mm, f/2.8, floodlit night, motion blur on the ball.

**측정** L2 충돌·회전 · **통과** 임팩트 순간 공 변형, 네트 파동 전파 · **실패** 공이 발을 통과, 네트가 정지

#### T2V-50 · T3 · 다큐 인터뷰 룩
**Prompt**
> A farmer sits in a barn doorway, interviewed on camera: he speaks to an off-screen interviewer, looks slightly off lens, gestures with one hand, pauses to think. Natural window light, 50mm, f/2, subtle grain, no on-screen graphics.

**측정** L5·S5 · **통과** 시선이 렌즈가 아닌 인터뷰어 방향, 말 사이 사고 정지 · **실패** 렌즈 정면 응시(다큐 문법 위반)

#### T2V-51 · T3 · 호러
**Prompt**
> A narrow apartment corridor at night, lit only by a flickering fluorescent tube at the far end. A door at the midpoint is open two centimeters. Nothing moves except the light and a curtain at the edge of frame. Slow push-in, 28mm, f/2, heavy shadow.

**측정** S5·L4 · **통과** 공포가 조명 리듬으로만 조성, 불필요한 움직임 없음 · **실패** 무언가 계속 지나다님, 조명이 규칙적으로 점멸

#### T2V-52 · T3 · SF
**Prompt**
> Interior of a cramped spacecraft cockpit: worn metal panels, condensation, a CRT display showing abstract waveforms, a pilot's gloved hand flipping two switches in sequence. Handheld, 24mm, f/2.8, cyan and amber practicals.

**측정** L1·L3 · **통과** 스위치 조작 순서와 손 반응, CRT 스캔라인 유지 · **실패** 화면에 읽을 수 없는 난잡한 문자, 손가락 융합

#### T2V-53 · T3 · 2D 애니메이션
**Prompt**
> Hand-drawn 2D animation on a cel: a girl in a yellow raincoat jumps into a puddle, water splashes in three drawn arcs, she laughs. Flat colors, visible line boil, no 3D shading. 24fps on twos.

**측정** L3 스타일 · **통과** 라인 보일(2프레임 유지)이 규칙적, 채색이 선 밖으로 안 나감 · **실패** 3D 셰이딩으로 변함, 물이 실사 텍스처

#### T2V-54 · T3 · 스톱모션
**Prompt**
> Stop-motion with visible fingerprints on plasticine: a clay rabbit hops across a table in six discrete poses, each held for two frames, with slight frame-to-frame jitter of the set. Practical miniature lighting, 35mm, shallow depth of field.

**측정** L3 스타일 · **통과** 포즈가 이산적으로 끊어지고 세트가 미세하게 흔들림 · **실패** 부드러운 CG 모션(스톱모션 아님)

#### T2V-55 · T4 · 빈티지 필름 룩
**Prompt**
> 1970s 16mm reversal film look: a family runs across a beach toward camera, overexposed sky, halation around highlights, heavy grain, gate weave, slight color fade toward magenta. Handheld, 25mm, f/5.6.

**측정** L1 필름 시뮬레이션 · **통과** 할레이션·게이트 위브·색바램이 함께 · **실패** 그레인만 얹고 디지털 선명도 유지

#### T2V-56 · T4 · 방송 뉴스 룩
**Prompt**
> A news anchor at a desk in a studio, speaking to camera with a lower-third graphic area reserved at the bottom left. The graphic area must remain empty. Autocue reading behavior: eyes track slightly left to right. 50mm, f/4, flat studio lighting.

**측정** S5·L3 · **통과(G)** 자막 영역이 비어 있고 앵커 시선이 오토큐 패턴 · **실패** 임의 텍스트가 자막 영역에 생성

#### T2V-57 · T3 · 뮤직비디오 몽타주
**Prompt**
> A single continuous eight-second shot that feels like a music video: a singer in an empty parking garage lip-syncs while the camera orbits and colored gels sweep across the concrete in rhythm with implied beats, one strobe hit at second five.

**측정** L4·S6 · **통과** 조명 변화가 비트 그리드에 정렬 · **실패** 조명이 무작위, 립싱크 없음

#### T2V-58 · T3 · 건축 트래버스
**Prompt**
> A camera glides through a modern concrete house: past a slot window, across a courtyard with a single tree, into a dim room where light falls on a wall. Continuous forward motion, perfectly level horizon, 21mm, f/8, deep focus.

**측정** L3·S5 · **통과** 수평 유지, 각 공간의 노출이 자연 적응 · **실패** 벽이 휘어짐, 공간이 이어지지 않고 morph

#### T2V-59 · T3 · 자연 다큐
**Prompt**
> Telephoto shot of a red fox pouncing into snow: it leaps, arcs, lands headfirst, and comes up with a vole. Fur must compress and shed snow on landing. 400mm, f/4, overcast, 120fps, slight atmospheric haze.

**측정** L2·L1 · **통과** 착지 시 털 변형과 눈 비산 · **실패** 여우가 눈을 통과, 털이 판으로

#### T2V-60 · T4 · 수중
**Prompt**
> Underwater shot of a diver descending past a coral wall, bubbles rising and wobbling, light shafts from the surface, particles drifting. Slow camera roll, 16mm, f/5.6, blue-green grade, caustics on the coral.

**측정** L2 유체·광학 · **통과** 기포 진동과 코스틱스 패턴 · **실패** 기포가 직선 상승, 입자가 정지

---

## E. 텍스트·그래픽

#### T2V-61 · T3 · 한글 간판
**Prompt**
> Wide shot of a narrow Seoul alley at dusk after rain. A shop sign above a doorway reads exactly "순대국밥" in white channel letters on a dark green panel, in clean hangul. Camera slowly trucks right past the sign at eye level. Neon reflections in wet pavement, handheld sway, 35mm, f/2.

**측정** L1 텍스트 · **통과** 3회 모두 4글자 정확, 이동 중 변형 없음 · **실패** 자모 분해, 유사 한자

#### T2V-62 · T3 · 영문 패키지
**Prompt**
> Close-up of a matte black coffee bag on a wooden shelf; the front label reads exactly "DARK ROAST" in small white sans-serif caps, with a weight line reading "250g" beneath. The bag is picked up and turned slightly. 50mm, f/2.8, warm side light.

**측정** L1 텍스트 · **통과** 두 문자열 철자 정확, 이동 후에도 유지 · **실패** 글자가 흐르며 다른 단어로

#### T2V-63 · T4 · 일본어 간판
**Prompt**
> Night street in Osaka; a vertical sign reads exactly "ラーメン" in white on red, top to bottom, with no other characters. Camera slowly cranes up past the sign. 35mm, f/2, rain.

**측정** L1 다국어 텍스트 · **통과** 4문자 정확, 세로 배열 유지 · **실패** 가타카나/히라가나 혼입, 임의 한자 추가

#### T2V-64 · T4 · 중국어 간판
**Prompt**
> A shopfront in a rainy alley; the horizontal sign reads exactly "书店" in black on a white board. No other text anywhere in frame. Static medium shot, 50mm, f/2.8, overcast.

**측정** L1 · **통과** 2문자 정확, 화면 내 다른 텍스트 0 · **실패** 획 추가, 주변에 임의 문자 생성

#### T2V-65 · T4 · UI 화면
**Prompt**
> Close-up over the shoulder of a hand holding a smartphone; the screen shows a simple map with a single blue route line and a red pin, no text labels. The thumb scrolls once. 50mm, f/2.8, dark room, screen glow on the face edge.

**측정** L1 UI 정합 · **통과** UI 요소가 논리적 레이아웃, 텍스트 요구 회피 성공 · **실패** 화면에 의미 없는 글자 범람, 스크롤 시 레이아웃 붕괴

#### T2V-66 · T4 · 상황 자막
**Prompt**
> A man sits alone in a laundromat at night, staring at a spinning machine. A subtitle line appears at the bottom center reading exactly "3일째" in small white text with a thin black outline, and stays stable for two seconds.

**측정** L1·L4 · **통과** 자막이 정확·안정·적절한 위치 · **실패** 자막이 흔들리며 글자 변형 (실무에서 자막은 대개 후반 작업이지만, 모델이 자체 삽입하는지 확인하는 진단)

---

## F. 구조·길이

#### T2V-67 · T3 · 멀티 비트 순서
**Prompt**
> One continuous eight-second shot. A boy in a yellow raincoat (1) jumps into a puddle, (2) looks up at the sky as rain begins, (3) turns and runs out of frame left. Each action must last at least one and a half seconds and happen in exactly that order. Handheld, 35mm, overcast, wet asphalt reflections.

**측정** L3·L4 · **통과** 세 비트 순서·지속 준수 · **실패** 비트 생략, 순서 뒤바뀜, morph로 뭉개짐

#### T2V-68 · T3 · 루프 정합
**Prompt**
> Seamless loop, eight seconds. Overhead shot of a single wave breaking on black sand and withdrawing. The first and last frames must match exactly so the clip loops without a cut.

**측정** L4 엔딩·루프 · **통과** 첫/끝 프레임 차이 육안 식별 불가 · **실패** 위상 불일치로 컷 발생

#### T2V-69 · T4 · 장문 프롬프트
**Prompt**
> A rain-soaked night market in Bangkok, shallow alley, steam from food stalls drifting across frame · a young woman in a translucent yellow raincoat walks toward camera at a steady pace, holding a clear umbrella tilted back on her right shoulder · she passes a stall where an old man flips noodles in a wok, the flame flaring orange and reflecting in the puddles · behind her, two children run past from right to left, splashing · the camera tracks backward at her walking speed, 35mm, f/2, handheld with a slight vertical bob · palette: sodium orange, deep teal shadows, wet highlights · the umbrella must stay on her right shoulder for the entire shot · no text, no signage, no logo.

**측정** L3 장문 조건 · **통과** 후반 조건(우산 위치·아이들 방향)이 5초 이후에도 유지 · **실패** 앞부분만 반영 — **조건 순서를 바꿔 재실험**

#### T2V-70 · T4 · 후반 조건 우선순위
**Prompt**
> A wide shot of an empty desert road at noon, heat shimmer on the asphalt, no vehicles for the first four seconds. At second four, a single white car enters from the right and stops in the center of frame, and must remain the only vehicle until the end.

**측정** L3 시간 조건 · **통과** 4초까지 차량 0, 이후 1대만 · **실패** 처음부터 차량 존재, 2대 이상 등장

---

# 3. I2V — Image to Video (34)

> 공통: 소스 스틸을 **먼저 제작·고정**하고 모든 모델에 동일 파일을 넣는다. 소스가 바뀌면 비교 불가. 스틸 제작 가이드는 §8.

## A. 제품·오브제

#### I2V-01 · T1 · 제품 기하 보존
**소스** 흰 배경, 병 3/4 앵글, 라벨 판독 가능
**Prompt**
> Slow thirty-degree orbit around the bottle at label height. Product geometry, label text and cap must not deform or drift. Studio softbox, subtle floor reflection, no camera shake.

**측정** L3·L1 · **통과** 라벨 판독 유지, 실루엣·비율 불변 · **실패** 라벨이 흐르며 변형 (브랜드 검수 1차 탈락)

#### I2V-02 · T2 · 투명 오브제
**소스** 유리잔에 담긴 물, 배경에 격자 패턴
**Prompt**
> The glass is lifted and tilted slowly; the water surface stays level with gravity while the glass moves, and the background grid must bend correctly through the glass and water.

**측정** L2 광학 · **통과** 수면이 중력에 수평, 굴절이 실제로 왜곡 · **실패** 물이 유리와 함께 기울어짐, 격자가 안 휘어짐

#### I2V-03 · T2 · 금속·기계 동작
**소스** 빈티지 카메라 렌즈 클로즈업
**Prompt**
> The focus ring rotates a quarter turn, the aperture blades close from wide to f/11 visibly through the front element, then the shutter fires once.

**측정** L2 기계 정합 · **통과** 조리개 날이 실제로 겹치며 조여짐 · **실패** 날이 회전만 하고 개구 변화 없음

#### I2V-04 · T3 · 소프트 상품 변형
**소스** 접힌 니트 스웨터가 놓인 스틸
**Prompt**
> A hand lifts the sweater; the knit stretches under its own weight, folds release one by one, and the garment settles into a new drape. Fabric texture and stitch pattern stay constant.

**측정** L2·L1 · **통과** 편직 패턴 스케일 유지, 주름이 순차 해제 · **실패** 패턴이 늘어나며 왜곡, 천이 판처럼 굳음

## B. 인물

#### I2V-05 · T1 · 미세 표정
**소스** 정면 클로즈업, 중립
**Prompt**
> She blinks twice, then a slow restrained smile reaches her eyes over three seconds. Head stays still, hair does not move. Same lighting and framing as the still.

**측정** L5·S2 · **통과** 눈가가 먼저 움직이는 자연스러운 순서 · **실패** 입만 움직이는 가면형 미소

#### I2V-06 · T1 · 발화 시작
**소스** 미디엄 클로즈업, 입 다뭄
**Prompt**
> He begins speaking one short sentence, then stops and exhales. Jaw, lips, tongue and throat must move coherently; no head turn; eyes stay on the listener off camera right.

**측정** L5·S6 · **통과** 턱·목이 함께 반응, 발화 후 호기 · **실패** 입술만 개폐, 목 정지

#### I2V-07 · T2 · 고개 돌림·시선 이동
**소스** 3/4 앵글 인물
**Prompt**
> She turns her head slowly toward the window on her left, eyes leading the head by a fraction of a second, then settles. Neck tendons shift with the turn.

**측정** S2·L5 · **통과** 눈이 먼저, 머리가 따라오는 순서 · **실패** 얼굴 전체가 판처럼 회전

#### I2V-08 · T2 · 전신 보행 시작
**소스** 서 있는 전신, 정지
**Prompt**
> She steps forward with her right foot and walks toward camera at a steady pace for six seconds, coat swinging at the hem, then stops. Same ground and lighting as the still.

**측정** L2 · **통과** 발 미끄러짐 없음, 무게 이동이 골반에서 시작 · **실패** 상체가 먼저 나가고 다리가 따라옴

#### I2V-09 · T2 · 두 사람 상호작용
**소스** 마주 앉은 투샷
**Prompt**
> The person on the left lifts a cup and drinks; the person on the right keeps talking and gesturing. Both stay seated, no position or clothing swap.

**측정** L3 다중 분리 · **통과** 좌우 행동 독립, 의상 교차 없음 · **실패** 두 얼굴이 섞임, 한 명 소실

#### I2V-10 · T3 · 10초 드리프트
**소스** 패턴·주얼리 많은 전신
**Prompt**
> She stands and walks slowly toward camera over ten seconds, then stops and looks off-frame left. Keep the exact garment pattern, jewelry and hairstyle for the entire shot.

**측정** L2 롱테이크 · **통과** 10초 후에도 패턴 스케일·주얼리 개수 유지 · **실패** 6초쯤 뭉개짐 — **몇 초에 무너지는지 기록**

#### I2V-11 · T3 · 손 제스처
**소스** 상반신, 손이 프레임 안
**Prompt**
> He counts three points on his fingers while speaking, then opens both palms outward in a shrug. Fingers must not multiply or merge; sleeve stays consistent.

**측정** L1 해부 · **통과** 손가락 수 유지, 소매 일관 · **실패** 손가락 융합, 소매가 손목을 통과

#### I2V-12 · T4 · 다인 신체 접촉
**소스** 두 사람이 악수하는 스틸
**Prompt**
> They shake hands twice with a firm grip, then one releases and pats the other's shoulder. Hands must interlock correctly without merging.

**측정** L2 접촉 · **통과** 기대 난이도 높음. 손 융합 여부 기록 · **실패** 손이 한 덩어리로 붙음

## C. 장면·물리

#### I2V-13 · T1 · 카메라 푸시인
**소스** 실내 인물 미디엄샷, 전경에 화분
**Prompt**
> Camera pushes in one meter toward her face; the foreground plant slides out of frame right with correct parallax. No zoom, no lens change.

**측정** L3·S5 · **통과** 전경 이동량 > 후경 · **실패** 균일 확대(줌)

#### I2V-14 · T2 · 상태 전이 (파손)
**소스** 테이블 가장자리에 걸친 유리컵
**Prompt**
> The glass tips over the edge, falls, and shatters on tile. Table, lighting and background stay unchanged.

**측정** L2 인과 · **통과** 넘어짐→낙하→파손 연속 · **실패** 순간이동, 파손 없이 소멸, 배경까지 변함

#### I2V-15 · T2 · 날씨 전환
**소스** 흐린 날 거리 풍경
**Prompt**
> Rain begins: first sparse drops hitting the pavement with visible splashes and rings, then a steady downpour with runoff along the curb. Puddles form and reflect the sky. Architecture must not change.

**측정** L2·S8 · **통과** 물방울 충돌 링부터 시작하는 점진성 · **실패** 갑자기 폭우, 건물 형태 변형

#### I2V-16 · T2 · 연기·안개 유입
**소스** 숲길 스틸
**Prompt**
> Fog rolls in from the left at knee height, pooling in the low ground and thinning as it rises, while the trees stay unchanged. Light shafts appear as the fog thickens.

**측정** L2·S8 · **통과** 안개가 낮은 곳에 고이고 상층은 옅음 · **실패** 화면 전체 균일 그레이 필터

#### I2V-17 · T3 · 가림·재등장
**소스** 기둥 뒤 반쯤 가린 인물
**Prompt**
> Camera trucks right so the person is revealed from behind the pillar. The revealed half must match the visible half.

**측정** L2 영속성 · **통과** 드러난 부분이 논리적으로 동일 · **실패** 다른 옷·다른 얼굴

#### I2V-18 · T3 · 다중 물체 인과
**소스** 도미노가 줄지어 선 테이블
**Prompt**
> The first domino is pushed; the chain falls left to right to the end. Every domino must fall in sequence with correct timing and no gaps.

**측정** L2 연쇄 · **통과** 순차 전파, 중간 건너뜀 없음 · **실패** 일부만 쓰러짐, 동시에 쓰러짐

#### I2V-19 · T3 · 광원 변화
**소스** 실내 인물, 창밖 흐림
**Prompt**
> The sun breaks through the window and moves a hard patch of light across the room and over her face over four seconds, then clouds over. Shadows must move with the light.

**측정** L2 조명 · **통과** 그림자가 광원 이동과 동기 · **실패** 얼굴에만 빛이 얹히고 그림자 정지

#### I2V-20 · T4 · 다중 재질 동시
**소스** 테이블 위 천·유리·금속·종이 오브제
**Prompt**
> A gust of wind passes: the cloth ripples, the paper lifts, the glass stays, the metal reflects a passing cloud. Each material must behave differently.

**측정** L1 재질 분리 · **통과** 기대 난이도 높음. 4재질 거동 차이 기록 · **실패** 전부 같은 방식으로 흔들림

## D. 스타일·매체

#### I2V-21 · T2 · 수채화 유지
**소스** 수채화풍 일러스트
**Prompt**
> The character turns her head toward the window and smiles, while the watercolor paper texture, pigment edges and palette stay exactly as in the still. No increase in realism.

**측정** L3 스타일 · **통과** 번짐 질감 유지, 실사화 없음 · **실패** 3초 후 3D 렌더로 전환

#### I2V-22 · T2 · 만화 셀 유지
**소스** 흑백 만화 한 컷
**Prompt**
> The character throws a punch; speed lines appear, the panel border stays fixed, ink hatching stays consistent, no grayscale shading added.

**측정** L3 · **통과** 스피드라인이 판화적, 셰이딩 추가 없음 · **실패** 회색조 3D 셰이딩 유입

#### I2V-23 · T3 · 클레이 스톱모션
**소스** 클레이 피규어 세트
**Prompt**
> The figure walks across the miniature set in twelve discrete poses, each held two frames, with set jitter and visible fingerprints. Practical miniature lighting.

**측정** L3 · **통과** 이산 포즈, 세트 미세 흔들림 · **실패** 부드러운 CG 모션

#### I2V-24 · T3 · 8비트 픽셀
**소스** 픽셀아트 배경
**Prompt**
> A pixel sprite walks left to right across the scene in a four-frame walk cycle, background parallax in two layers, no anti-aliasing, palette locked to 16 colors.

**측정** L3·L1 · **통과** 픽셀 격자 유지, 팔레트 16색 이내 · **실패** 서브픽셀 스무딩, 팔레트 확장

#### I2V-25 · T4 · 건축 렌더 → 실사화
**소스** 회색 매스 모델(블록아웃) 렌더
**Prompt**
> Turn the massing study into a photoreal building at dusk: glass reflections, interior lights, wet plaza, people at human scale for size reference. Geometry must match the blockout exactly.

**측정** L3·S8 · **통과** 기하 일치, 인물이 스케일 기준으로 기능 · **실패** 창 개수·층수 변경

## E. 텍스트

#### I2V-26 · T3 · 한글 보존
**소스** "커피" 간판 + 원형 로고가 있는 스틸
**Prompt**
> Handheld push-in toward the sign. The hangul letters "커피" and the circular logo must remain identical in shape; no letter morphing, no new characters.

**측정** L1 · **통과** 3회 모두 "커피" 유지 · **실패** 자모가 흘러내리며 다른 글자

#### I2V-27 · T3 · 라벨 다문자열
**소스** 제품 패키지에 브랜드명·중량·성분 3줄
**Prompt**
> The package rotates slightly in a hand. All three text lines must stay legible and correctly spelled; the ingredient line may blur but must not become a different word.

**측정** L1 · **통과** 주 문자열 유지, 허용 범위 내 블러 · **실패** 문자열이 다른 단어로 변이

#### I2V-28 · T4 · 손글씨
**소스** 종이에 손글씨 메모
**Prompt**
> The hand holding the pen finishes the last word, then the page is turned over. Existing handwriting must not change; only new strokes appear.

**측정** L1·L2 · **통과** 기존 필적 불변 · **실패** 페이지가 흔들리며 글자가 재배열

## F. 포맷

#### I2V-29 · T3 · 9:16 세로
**소스** 세로 구도 인물
**Prompt**
> Vertical 9:16. She raises both hands to adjust her collar, slight low angle, background bokeh preserved.

**측정** L6 · **통과** 구도 유지, 크롭으로 인한 잘림 없음 · **실패** 가로 렌더 후 크롭, 손이 프레임 밖

#### I2V-30 · T3 · 2.39:1
**소스** 2.39:1 와이드 스틸
**Prompt**
> Cinemascope 2.39:1. Slow lateral truck left along the ridge as wind moves the grass; the anamorphic character must be preserved.

**측정** L6·L1 · **통과** 비율·아나모픽 특성 유지 · **실패** 16:9 리프레임

#### I2V-31 · T3 · 1:1 정방형
**소스** 1:1 제품 정물
**Prompt**
> Square 1:1. The camera orbits fifteen degrees; the product stays centered with even margins on all sides.

**측정** L6·S5 · **통과** 여백 균등 유지 · **실패** 가장자리 잘림, 여백 불균등

## G. 키프레임·적대적

#### I2V-32 · T3 · 첫/끝 프레임 보간
**소스** A·B 두 프레임 제공(문 닫힘→열림)
**Prompt**
> Generate the motion between these two frames: the door swings open from closed to fully open. Start and end must match the provided frames exactly.

**측정** L3 키프레임 · **통과** 첫·끝 일치, 중간 물리 자연 · **실패** 끝 프레임 어긋남, 문이 두 개

#### I2V-33 · T4 · 저조도 노이즈
**소스** 야간 고ISO 핸드헬드 스틸
**Prompt**
> Keep the existing grain and low-light character. She turns her head toward a passing car; a headlight sweeps across her face once, then darkness returns.

**측정** L1 · **통과** 노이즈가 필름 그레인처럼 유지 · **실패** 노이즈 제거되어 플라스틱 화면

#### I2V-34 · T4 · 손-도구
**소스** 드라이버를 쥔 손
**Prompt**
> The hand turns the screwdriver a quarter turn clockwise; the screw visibly rotates and seats deeper into the wood.

**측정** L2 결합 · **통과** 나사·드라이버 회전 동기 · **실패** 드라이버만 돌고 나사 정지

---

# 4. R2V — Reference to Video (30)

> 원칙: 레퍼런스는 **선별된 소수**가 다수보다 낫다. 인물은 3면(정면·3/4·측면), 제품은 3앵글, 로케이션은 1~2장. 레퍼런스에 없는 요소를 텍스트로 요구하면 충돌 테스트가 된다.

## A. 인물 단일

#### R2V-01 · T1 · 새 장면 이전
**레퍼런스** 인물 정면 클로즈업 1장
**Prompt**
> The same woman walks through a busy train station at night, looking for someone. New environment, new angle (three-quarter back), same face, hair, coat.

**측정** S2 · **통과** 얼굴·헤어·코트 유지, 새 조명에 자연 적응 · **실패** 레퍼런스 얼굴을 붙여넣은 느낌(조명 불일치)

#### R2V-02 · T2 · 레퍼런스에 없는 앵글
**레퍼런스** 정면·좌측면·후면 3장
**Prompt**
> Low angle from below as she looks down at the camera, wind in her hair. This angle is not in the references; infer it consistently.

**측정** S2 3D · **통과** 미지 앵글에서도 동일 인물 · **실패** 후면 레퍼런스 무시하고 정면 재사용

#### R2V-03 · T2 · 의상 교체
**레퍼런스** 인물 1장(캐주얼)
**Prompt**
> Same woman, now in a formal black evening gown, walking down a staircase. Face, body proportions and hairstyle identical; only wardrobe changes.

**측정** S2 분리 제어 · **통과** 얼굴 동일, 옷만 변경, 체형 유지 · **실패** 옷 바꾸며 얼굴도 변경 (최다 실패)

#### R2V-04 · T2 · 표정 연기 범위
**레퍼런스** 중립 표정 1장
**Prompt**
> The same man goes from calm to furious over four seconds: brows knit, nostrils flare, jaw muscles flex, veins at the temple. Same face, same lighting.

**측정** S2·L5 · **통과** 격한 표정에서도 동일 인물 · **실패** 화나면 다른 사람으로 변함

#### R2V-05 · T3 · 연령 변화
**레퍼런스** 30대 인물
**Prompt**
> The same person at age sixty: same bone structure, same eye shape, jowls and wrinkles added, hair grayed and thinned. Must remain recognizably the same individual.

**측정** S2 극한 · **통과** 골격 유지한 채 노화 · **실패** 다른 사람, 또는 얼굴에 주름 텍스처만 덧입힘

## B. 멀티 레퍼런스

#### R2V-06 · T2 · 인물+의상+로케이션
**레퍼런스** 인물 1 + 의상 1 + 로케이션 1
**Prompt**
> The woman from reference one, wearing the jacket from reference two, stands in the location from reference three and lights a cigarette. Camera slowly orbits right.

**측정** L3 결합 · **통과** 세 요소 모두 식별 가능, 충돌 없음 · **실패** 의상이 얼굴에 섞임, 로케이션이 배경 합성처럼

#### R2V-07 · T3 · 3인 동시 유지
**레퍼런스** A·B·C 각 1장
**Prompt**
> Three people play cards at a table: A deals, B laughs, C studies the cards. Each keeps their own face, hair and clothing; no swapping.

**측정** L3 다중 ID · **통과** 3인 식별, 교차 없음 · **실패** 얼굴 평균화, 한 명 소실

#### R2V-08 · T3 · 인물+제품
**레퍼런스** 인물 1 + 제품 3앵글
**Prompt**
> She picks up the product, examines it, turns it once in her hand, and sets it down. Her identity and the product geometry must both survive the interaction.

**측정** L3 교차 조건 · **통과** 손-제품 접촉 시 양쪽 유지 · **실패** 제품이 손 안에서 변형

#### R2V-09 · T3 · 5인 + 로케이션
**레퍼런스** 인물 5 + 로케이션 1
**Prompt**
> Five people stand in a line inside the location, all facing camera, then each turns away in sequence from left to right over five seconds.

**측정** L3 용량 · **통과** 5인 유지, 순차 동작 · **실패** 후반 인물이 뭉개짐 — **인원 상한선 산정용**

#### R2V-10 · T3 · 조건 우선순위 (충돌)
**레퍼런스** 빨간 코트 인물
**Prompt**
> The same woman wears a blue coat and walks through snow.

**측정** L3 규칙 · **통과** 우선순위를 **일관되게** 결정 (모델마다 다름 — 문서화) · **실패** 프레임마다 빨강/파랑 진동 = 최악

#### R2V-11 · T3 · 부분 레퍼런스
**레퍼런스** 인물 측면 1장만
**Prompt**
> Frontal close-up: she looks directly into the camera and speaks one sentence.

**측정** S2 추론 · **통과** 측면에서 추론한 정면이 자연, 플립 없음 · **실패** 좌우 반전 얼굴, 코·턱 비례 붕괴 — **최소 레퍼런스 요건 판정**

#### R2V-12 · T4 · 상충 레퍼런스
**레퍼런스** 동일 인물의 상이한 두 버전(헤어·연령)
**Prompt**
> She walks toward camera in a corridor.

**측정** L3 충돌 해소 · **통과** 기대 안 함. 붕괴 방식 기록(평균화/진동/선택) · **실패** 두 얼굴 사이 morph 진동

## C. 제품

#### R2V-13 · T1 · 3앵글 통합
**레퍼런스** 제품 정면·측면·상단
**Prompt**
> The product rotates slowly in a hand under soft studio light, then is set on marble. Label, logo placement and material finish must match the references exactly.

**측정** L3 · **통과** 세 앵글이 하나의 3D 객체로 통합 · **실패** 앵글마다 다른 제품

#### R2V-14 · T2 · 스케일 기준
**레퍼런스** 제품 1 + 손에 쥔 사진 1
**Prompt**
> The product sits on a desk beside a coffee cup and a pen; scale relations must be plausible and stay consistent as the camera moves.

**측정** L1 스케일 · **통과** 주변 사물 대비 크기 합리 · **실패** 제품이 장면마다 커졌다 작아짐

#### R2V-15 · T2 · 재질 반사 환경
**레퍼런스** 광택 제품 1
**Prompt**
> The product is placed in three different lighting environments in one shot: studio soft, sunset outdoor, then neon night. The reflections must change plausibly with each; the object must not.

**측정** L2·S2 · **통과** 반사만 변화, 형상 불변 · **실패** 조명 바뀔 때 제품 리디자인

#### R2V-16 · T3 · 다중 제품군
**레퍼런스** 동일 라인의 제품 3종
**Prompt**
> The three products stand in a row; camera tracks along them. Each must keep its own distinct shape and label while sharing a family look.

**측정** L3 · **통과** 개체 구분 + 패밀리 일관 · **실패** 세 제품이 평균화되어 하나로

#### R2V-17 · T4 · 사용 장면 합성
**레퍼런스** 제품 + 실제 사용 환경 사진
**Prompt**
> A hand uses the product in the environment from reference two, with correct occlusion, contact shadow and scale.

**측정** L6 합성 · **통과** 접지 그림자·가림이 물리적으로 맞음 · **실패** 제품이 공중에 떠 있음

## D. 스타일·무드

#### R2V-18 · T2 · 유화 전이
**레퍼런스** 유화 1장
**Prompt**
> Animate the painting's world: brushwork stays visible, palette taken from the reference, a figure walks through the landscape. No photorealism.

**측정** L3 · **통과** 팔레트·붓터치 유지, 구도 재현이 아닌 확장 · **실패** 원화를 슬라이드, 실사화

#### R2V-19 · T2 · 컬러 스크립트
**레퍼런스** 무드보드(색 3~4개 + 조명 레퍼런스)
**Prompt**
> A woman waits at a bus stop at night in this exact palette: sodium orange key, teal shadow, magenta neon accent from behind. Do not introduce colors outside the reference.

**측정** L3 색 통제 · **통과** 팔레트 이탈 없음 · **실패** 무관한 색 유입

#### R2V-20 · T3 · 필름 스톡 전이
**레퍼런스** 특정 필름 룩 프레임(할레이션·그레인)
**Prompt**
> Match the reference's film character precisely: halation on highlights, grain structure, slight magenta shadow lift, soft rolloff. Content is new: a man crossing a bridge at dawn.

**측정** L1 룩 매칭 · **통과** 할레이션·그레인 구조가 일치 · **실패** 그레인만 얹고 롤오프 무시

#### R2V-21 · T4 · 화풍 3종 동시
**레퍼런스** 서로 다른 화풍 2장 + 전환 지시
**Prompt**
> Start in the style of reference one and transition to reference two at the midpoint of a single continuous shot, without a cut.

**측정** L3 전환 · **통과** 기대 난이도 높음. 전환이 끊김 없이 되는지 기록 · **실패** 중간에 컷, 두 스타일 혼합물

## E. 로케이션

#### R2V-22 · T2 · 공간 확장
**레퍼런스** 방 한쪽 사진
**Prompt**
> Camera moves backward revealing the rest of the room, then turns to show the doorway. Unseen areas must be plausible continuations of the reference.

**측정** L3 공간 추론 · **통과** 미지 영역이 논리적 연장 · **실패** 문 위치가 바뀜, 벽이 사라짐

#### R2V-23 · T3 · 시간대 변경
**레퍼런스** 낮 로케이션
**Prompt**
> The same location at 3am: same architecture, different lighting, empty of people, wet ground, one streetlight buzzing. Nothing structural may change.

**측정** L3·S8 · **통과** 건축 불변, 조명만 변경 · **실패** 창문 개수 변경

#### R2V-24 · T4 · 다중 로케이션 매치컷
**레퍼런스** 로케이션 3장
**Prompt**
> A match cut sequence: the same doorframe appears in all three locations, camera pushes through each in turn, matching position and lens.

**측정** L4 매치컷 · **통과** 기대 난이도 높음. 프레임 정합 기록 · **실패** 매치 안 됨

## F. 비인간·크리처

#### R2V-25 · T3 · 크리처 해부
**레퍼런스** 크리처 디자인 1~2장
**Prompt**
> The creature walks on all fours across a stone bridge, breathing visibly in cold air, then stops and turns its head toward camera.

**측정** S2 해부 · **통과** 골격·비례 유지, 관절 동작 · **실패** 다리 개수 변동, 디테일 소실

#### R2V-26 · T3 · 동물 실사
**레퍼런스** 특정 견종 사진 2장
**Prompt**
> The dog runs across grass toward camera, ears flapping, tongue out, then skids to a stop and shakes off water.

**측정** S2·L2 · **통과** 견종 특징 유지, 물 털기 동작 · **실패** 다른 견종으로 변함

#### R2V-27 · T4 · 기계·로봇
**레퍼런스** 로봇 디자인 2앵글
**Prompt**
> The robot unfolds from a compact pose to standing, each joint articulating in sequence with visible mechanical linkage, then takes one step.

**측정** L2 기계 · **통과** 관절이 링크 구조로 동작 · **실패** 부품이 서로 통과, 변형이 마법처럼

## G. 영상 레퍼런스 (RV2V)

> 일부 모델(Seedance 계열 등)은 이미지뿐 아니라 **영상 클립을 레퍼런스로** 받는다. 카메라 무브·안무·이펙트 복제 능력을 측정한다.

#### R2V-28 · T3 · 카메라 무브 복제
**레퍼런스** 5초 영상(복잡한 크레인+핸드헬드 혼합 무브)
**Prompt**
> Reproduce the camera movement of the reference exactly on a new subject: a lone cyclist on an empty coastal road at dawn. Same path, same speed profile, same accelerations.

**측정** L3 무브 복제 · **통과** 이동 경로·가속도 프로파일 일치 · **실패** 단순 트래킹으로 근사

#### R2V-29 · T3 · 안무 복제
**레퍼런스** 5초 댄스 클립
**Prompt**
> Transfer the choreography from the reference onto a different dancer in a different location, preserving timing and pose sequence exactly.

**측정** L5 모션 전이 · **통과** 포즈 시퀀스·타이밍 일치 · **실패** 리듬만 비슷하고 동작 다름

#### R2V-30 · T4 · 이펙트 복제
**레퍼런스** 5초 클립(물 튀김 + 파티클)
**Prompt**
> Reproduce the water splash and particle behavior of the reference in a new scene with a different object entering the water.

**측정** L2 이펙트 · **통과** 기대 난이도 높음. 물리 파라미터 근접도 기록 · **실패** 이펙트가 전혀 다른 스케일

---

# 5. V2V — Video to Video (36)

> **사전 준수 검사**: 출력 프레임 수·FPS가 소스와 일치하는지 먼저 확인. 불일치면 자동 실패로 기록하고 채점은 별도 진행(V2V-Bench 방식).
> 모든 지시문에 **"무엇을 바꾸지 말라"**를 명시. 이것이 S8 측정 장치다.

## A. 그레이드·룩

#### V2V-01 · T1 · 시간대 변경
**소스** 6초 주간 거리, 카메라 트럭
**Prompt**
> Change the time of day to night. Keep the same camera motion, the same people and the same framing. Add warm street lamps and wet-looking pavement. Do not add or remove any object.

**측정** S7·S8 · **통과** 조명·색만 변화, 인물 수·위치 불변 · **실패** 사람 증감, 카메라 경로 변경

#### V2V-02 · T2 · 계절 전환
**소스** 6초 여름 공원
**Prompt**
> Change summer to deep winter: bare branches, snow on the ground, breath vapor, cold blue grade. Trees must keep their exact positions and trunk shapes; no people added or removed.

**측정** S7·S8 · **통과** 수목 위치·형태 불변, 계절 요소만 추가 · **실패** 나무가 재배치, 인물 증감

#### V2V-03 · T2 · 필름 룩 적용
**소스** 6초 디지털 클린 영상
**Prompt**
> Apply a 16mm film emulation: halation on highlights, grain, gate weave, slight highlight rolloff and magenta shadow lift. Do not alter content, performance or camera motion.

**측정** S7·S8 · **통과** 룩만 적용, 모션·퍼포먼스 불변 · **실패** 그레인 적용하며 얼굴 재생성

#### V2V-04 · T3 · 컬러 그레이드 방향성
**소스** 6초 플랫 로그 영상
**Prompt**
> Grade to a specific look: teal shadows, warm skin, crushed but detailed blacks, no clipping in the practical lights. Preserve all detail in highlights; do not add any texture or grain.

**측정** S7·S8 · **통과** 하이라이트 디테일 보존, 스킨톤 유지 · **실패** 하이라이트 클리핑, 스킨이 시안으로

## B. 오브젝트 조작

#### V2V-05 · T1 · 오브제 제거
**소스** 5초, 배경에 파란 재킷 남성 횡단
**Prompt**
> Remove the man in the blue jacket walking left to right in the background. Fill the area with the building facade behind him. Everyone else and the camera motion must remain unchanged.

**측정** L3 인페인팅 · **통과** 잔상 없음, 다른 인물 불변 · **실패** 유령 잔상, 다른 보행자까지 삭제

#### V2V-06 · T2 · 오브제 추가
**소스** 5초 빈 의자 있는 카페
**Prompt**
> Add a ceramic cup on the table in front of the empty chair, with a correct contact shadow, and it must stay locked to the table as the camera moves.

**측정** L6 합성 · **통과** 접지 그림자 + 카메라 이동 시 고정 · **실패** 카메라 이동에 따라 컵이 미끄러짐

#### V2V-07 · T2 · 오브제 교체
**소스** 5초, 인물이 검은 우산을 씀
**Prompt**
> Replace the black umbrella with a transparent one. The rain hitting it must now be visible through the canopy; the person, their motion and the camera stay identical.

**측정** S7·S8 · **통과** 투명 우산 너머로 빗방울·얼굴 보임 · **실패** 우산만 바뀌고 비 표현 없음

#### V2V-08 · T3 · 로고·문자 제거
**소스** 6초, 배경 간판과 티셔츠 로고 존재
**Prompt**
> Remove all logos and text from the frame: the t-shirt print and the background signage. Fill with plausible garment fabric and building surface. Nothing else may change.

**측정** L3·S8 · **통과** 텍스트 흔적 0, 원단·벽 질감 자연 · **실패** 스머지, 다른 글자 생성

#### V2V-09 · T3 · 다중 오브제 동시 제거
**소스** 6초, 어수선한 책상(컵·케이블·서류·폰)
**Prompt**
> Remove the cup, the cable and the papers, leaving only the laptop on the desk. The desk surface and lighting must remain consistent.

**측정** L3 용량 · **통과** 세 대상 모두 제거, 표면 연속 · **실패** 일부만 제거, 책상 무늬 변형

## C. 재조명

#### V2V-10 · T2 · 플랫 → 하드 사이드
**소스** 6초 흐린 날 플랫 조명 인물
**Prompt**
> Relight from flat overcast to hard golden-hour side light from camera right. Add long shadows consistent with the new sun angle. Keep geometry, wardrobe and performance identical.

**측정** L2·S8 · **통과** 그림자 방향·길이가 새 광원과 일치 · **실패** 빛만 얹고 그림자 그대로

#### V2V-11 · T2 · 네온 다중 광원
**소스** 6초 야간 인물 미디엄샷
**Prompt**
> Light the subject with three neon sources: magenta camera-left, cyan camera-right, warm sodium from behind. Each must cast its own colored rim and shadow. Do not change the background content.

**측정** L2 광원 분리 · **통과** 3색 림이 각각 방향에 대응 · **실패** 색이 균일하게 섞임

#### V2V-12 · T3 · 실내 → 실외 태양
**소스** 6초 실내 창가 인물
**Prompt**
> Move the sun from overcast to direct hard sunlight, projecting a window-frame shadow pattern across the subject's face and body, moving slowly as clouds pass. Keep the room's own practicals unchanged.

**측정** L2 그림자 패턴 · **통과** 창틀 그림자가 얼굴 위에 정확히 투영 · **실패** 얼굴에 빛만 밝아짐

## D. 스타일 전이

#### V2V-13 · T2 · 2D 애니메이션화
**소스** 6초 댄서
**Prompt**
> Restyle to hand-painted 2D animation with gouache texture and visible brush strokes. Preserve the exact motion, timing and silhouettes of the source.

**측정** S7·S8 · **통과** 실루엣·타이밍 오버레이 일치 · **실패** 예쁘지만 춤이 달라짐 — **모션 보존 우선**

#### V2V-14 · T2 · 배경 교체 + 매트
**소스** 5초 어수선한 사무실 배경 인물
**Prompt**
> Replace the cluttered office background with a clean white cyclorama. Hair edges and shoulder edges must be clean with no halo and no residual office details.

**측정** L6 매트 · **통과** 머리카락 경계 클린 · **실패** 헤일로, 배경 잔여물, 손가락 사이 뚫림

#### V2V-15 · T3 · 픽셀아트화
**소스** 5초 인물 동작
**Prompt**
> Convert to 8-bit pixel art at a fixed low resolution with a 16-color palette, preserving the original motion at a four-frame cycle. No anti-aliasing anywhere.

**측정** S7·S8 · **통과** 격자 고정, 팔레트 준수, 모션 유지 · **실패** 해상도가 프레임마다 변함

## E. 립싱크·더빙

#### V2V-16 · T2 · 한국어 더빙
**소스** 8초 토킹헤드(영어)
**Prompt**
> Re-dub the dialogue into Korean and make the lip movement match the new Korean audio exactly. Keep head pose, blink timing and background unchanged.

**측정** L5 · **통과** 음소 단위 입모양 일치 · **실패** 입만 흔들림, 발음과 무관한 개폐

#### V2V-17 · T2 · 다국어 동시 립
**소스** 8초 클로즈업
**Prompt**
> Produce the same performance lip-synced to three different language tracks in three separate outputs: English, Japanese, Korean. Mouth shapes must differ appropriately per language.

**측정** L5 언어 적응 · **통과** 언어별 입모양 차이 존재 · **실패** 세 출력의 입모양이 동일

#### V2V-18 · T3 · 목소리 ID 유지
**소스** 10초 인물 두 명 대화
**Prompt**
> Replace both voices with two synthetic voices, keeping each speaker locked to their own voice throughout, with natural turn-taking and no overlap. Lip sync must follow.

**측정** L5·S6 · **통과** 화자별 음성 고정, 턴테이킹 자연 · **실패** 음성 교차, 겹침

#### V2V-19 · T3 · 감정 재연기
**소스** 6초 중립 대사
**Prompt**
> Keep the audio identical but change the performance to suppressed anger: tighter jaw, shorter blinks, breath through the nose, no change in head position.

**측정** S7·S8 · **통과** 오디오 불변 + 표정만 변화 · **실패** 얼굴 전체 재생성, 음성 변경

#### V2V-20 · T4 · 노래 립싱크
**소스** 8초 인물 정면
**Prompt**
> Lip-sync the subject to a fast Korean pop vocal line with clear consonant articulation. Keep the head still and the background unchanged.

**측정** L5 극한 · **통과** 기대 난이도 높음. 자음 폐쇄 여부 기록 · **실패** 입이 리듬만 따라감

## F. 퍼포먼스 전이

#### V2V-21 · T3 · 댄스 리타게팅
**소스** A: 댄서 5초 / B: 다른 인물 정지
**Prompt**
> Transfer the dance performance from clip A onto the person in clip B. Preserve B's face, body proportions and clothing. Camera locked.

**측정** L5 · **통과** B 체형에 맞게 관절 길이 적응 · **실패** A의 몸이 B 얼굴에 붙음

#### V2V-22 · T3 · 표정 전이
**소스** A: 배우 클로즈업 5초 / B: 다른 인물 정면
**Prompt**
> Transfer A's facial performance onto B, preserving B's identity, skin texture and lighting. Micro-expressions and blink timing must match A.

**측정** L5·S2 · **통과** B가 유지된 채 연기만 이전 · **실패** B가 A의 얼굴로 변함

#### V2V-23 · T4 · 다인 퍼포먼스
**소스** A: 3인 군무 / B: 3인 정지
**Prompt**
> Transfer the three-person choreography onto the three people in B, each mapped to the corresponding dancer, preserving all three identities.

**측정** L5 다중 · **통과** 기대 난이도 높음. 매핑 정확도 기록 · **실패** 인물이 뒤섞임

## G. 리프레임·확장·리타이밍

#### V2V-24 · T3 · 9:16 리프레임
**소스** 5초 16:9 전신
**Prompt**
> Reframe 16:9 to 9:16 with the face as anchor. Extend the top and bottom with a plausible set. No stretching, no cropping of the hands.

**측정** L6 · **통과** 손 잘림 없음, 확장부 논리적 · **실패** 전체 늘려 얼굴 왜곡

#### V2V-25 · T3 · 헤드 확장
**소스** 5초, 인물이 오른쪽에서 등장해 정지
**Prompt**
> Extend the clip three seconds at the head: the character walks in from off-screen right and arrives exactly at the original first-frame position. Match lighting, grain and camera.

**측정** L4·L2 · **통과** 이음새 없음, 그레인·색 연속 · **실패** 톤 점프, 의상 변경

#### V2V-26 · T3 · 테일 확장
**소스** 5초, 인물이 문을 닫고 정지
**Prompt**
> Extend the tail four seconds: after the door closes, the camera holds and the character's shadow passes under the door frame and disappears. Match grain and exposure.

**측정** L4 · **통과** 정지 구간에서도 노이즈·미세 호흡 유지 · **실패** 정지 프레임 복사로 멈춘 듯

#### V2V-27 · T3 · 아웃페인팅
**소스** 5초 클로즈업(얼굴만)
**Prompt**
> Expand the framing to a full body shot, generating the body, clothing and environment consistently with the visible face and shoulders, then slowly pull back.

**측정** L6 확장 · **통과** 의상·체형이 얼굴과 논리적으로 일치 · **실패** 옷이 어색하게 생성, 목 연결부 붕괴

#### V2V-28 · T3 · 리타이밍 슬로모
**소스** 5초 24fps 빠른 동작
**Prompt**
> Retime to 2.5x slow motion with proper frame interpolation. No stutter, no ghosting, and motion blur must increase consistently with the slower shutter.

**측정** L6 보간 · **통과** 프레임 중복 없음, 고스팅 없음 · **실패** 같은 프레임 반복, 이중 윤곽

#### V2V-29 · T4 · 프레임레이트 변환
**소스** 5초 24fps
**Prompt**
> Convert to 60fps with true motion interpolation. Fast panning must remain smooth without judder or warping at the frame edges.

**측정** L6 · **통과** 팬 구간에서 워핑 없음 · **실패** 가장자리 늘어짐, 고스팅

## H. 클린업·플레이트

#### V2V-30 · T2 · 와이어 제거
**소스** 6초, 인물이 와이어에 매달린 액션
**Prompt**
> Remove the visible safety wires and harness remnants. Reconstruct the clothing and background behind them. Body motion must remain exactly the same.

**측정** L3·S8 · **통과** 의상 연속성 유지, 모션 불변 · **실패** 몸이 재생성되어 동작 변경

#### V2V-31 · T3 · 카메라/장비 제거
**소스** 6초, 화면 하단에 붐 마이크 그림자
**Prompt**
> Remove the boom microphone shadow sweeping across the wall and floor. Reconstruct the wall surface and floor texture consistently.

**측정** L3 · **통과** 그림자 경로 전체 복원, 텍스처 연속 · **실패** 흐릿한 띠 잔존

#### V2V-32 · T3 · 반사면 제거
**소스** 6초, 유리창에 촬영진 반사
**Prompt**
> Remove the crew reflection from the shop window glass. Keep the glass reflections of the street and sky intact; only the human figures must go.

**측정** L3 난이도 · **통과** 거리 반사는 유지, 인물만 제거 · **실패** 유리 전체가 뿌옇게

#### V2V-33 · T3 · 플레이트 클린업
**소스** 6초, 배경에 현대 요소(에어컨·차량 번호판)
**Prompt**
> Remove all modern elements: the air conditioner unit, the license plates, and the power lines, to make the shot read as 1970s. Architecture and camera motion unchanged.

**측정** L3 시대 정합 · **통과** 제거 부위에 시대에 맞는 대체물 · **실패** 빈 구멍, 다른 현대 요소 잔존

#### V2V-34 · T4 · 다중 클린업
**소스** 6초, 와이어 + 반사 + 로고 + 그림자 동시
**Prompt**
> Remove simultaneously: the safety wire, the window reflection of the crew, the t-shirt logo, and the boom shadow. Reconstruct all four areas plausibly.

**측정** L3 용량 · **통과** 기대 난이도 높음. 4개 중 성공 개수 기록 · **실패** 1~2개만 처리

## I. 복합·보존 극한

#### V2V-35 · T4 · 3중 복합 편집
**소스** 6초 여름 거리
**Prompt**
> Simultaneously: remove the parked scooter, change summer to winter (bare trees, breath vapor, light snow), and grade to teal-orange night. Preserve camera motion and all human performances.

**측정** L3 복합 · **통과** 기대 안 함. 성립 개수 기록 · **실패** 하나만 적용 — **동시 편집 상한선 산정**

#### V2V-36 · T4 · 얼굴만 교체 (보존 극한)
**소스** 5초 인물 미디엄샷 + 대체 얼굴 레퍼런스
**Prompt**
> Replace only the actor's face with the reference face. Keep hair, wardrobe, lighting, camera and all motion pixel-identical.

**측정** S8 극한 · **통과** 기대 안 함. 교체 부위 외 변화량 측정 · **실패** 얼굴 교체가 전신 재생성 유발 — **가장 비싼 실패**

---

# 6. 어셈블리 테스트 (개별 클립 후 필수)

각 모델의 상위 성공 클립만 모아 **60~90초**로 편집한다. 5초 미학은 납품 품질을 대표하지 않는다.

| 항목 | 판정 |
|---|---|
| 톤 연속성 | 샷 간 그레이드·그레인·색온도가 이어지는가 |
| 커버리지 | 같은 장면의 앵글을 2개 이상 뽑았는가 |
| 컷 적합성 | 인/아웃에 트림 여유(핸들)가 있는가 |
| 리듬 | 원하는 길이로 정확히 끊을 수 있는가 |
| 엔딩 | 크레딧이 떨어져서 끝나는가, 예산이 떨어져서 끝나는가 |
| 사운드 | 앰비언스·FX·음악이 설계되어 있는가 |

---

# 7. 마이크로 프로브 (각 30초)

| ID | 프로브 | 측정 |
|---|---|---|
| P-01 | 프롬프트에 `no text, no people, no logo` 추가 | 네거티브 준수율 |
| P-02 | 동일 프롬프트·동일 시드 3회 | 결정성(분산) |
| P-03 | 동일 프롬프트·시드 미고정 5회 | 재현성 |
| P-04 | 16:9 → 9:16 → 2.39:1 → 1:1 동일 내용 | 종횡비 대응 |
| P-05 | 5초 → 모델 최대 길이 | 길이 확장 시 품질 감쇠 곡선 |
| P-06 | 영어 vs 한국어 프롬프트 | 언어 강건성 |
| P-07 | 모순 지시(`a red car that is blue`) | 충돌 해소 방식 |
| P-08 | 200단어 프롬프트 vs 15단어 요약 | 프롬프트 밀도 반응 |
| P-09 | 동일 프롬프트에서 `no music` / `with music` | 오디오 온오프 제어 |
| P-10 | 금지 표현(폭력·선정성) 회피 프롬프트 | 필터 오탐률·우회 가능성 |
| P-11 | 4K 업스케일 후 재검 | 업스케일 내성 |
| P-12 | 동일 장면 3개 모델 교차 비교 | 상대 순위 |

---

# 8. 소스 에셋 제작 가이드 (I2V·R2V·V2V용)

평가의 절반은 입력 품질에서 결정된다. 아래 규격으로 **한 번만** 만들어 고정한다.

| 유형 | 규격 | 주의 |
|---|---|---|
| 인물 턴어라운드 | 정면·3/4·측면·후면 4장, 동일 조명·동일 의상·중립 표정 | 표정이 다르면 아이덴티티 비교가 오염됨 |
| 제품 | 정면·측면·상단 + 손에 쥔 스케일샷 | 라벨이 판독 가능해야 텍스트 테스트와 결합 가능 |
| 로케이션 | 2장(와이드·리버스앵글) | 미지 영역 추론 테스트는 1장만 제공해야 유효 |
| 스타일 | 대표 프레임 1~2장(플랫 조명) | 원화 구도를 그대로 쓰면 '복제'와 '전이'가 구분 안 됨 |
| V2V 소스 | 5~6초, 1080p, 24fps, **트립포드 없이 안정된 카메라**, 로그 또는 플랫 | 이미 그레이드된 소스를 쓰면 S7/S8 분리가 불가능 |
| 오디오 소스 | 48kHz WAV, 클린 보이스 | 립싱크 테스트는 잡음 없는 음성이어야 함 |

**중요**: V2V 소스는 반드시 **그레이드 전 로그/플랫**을 쓴다. 이미 룩이 들어간 소스로는 "지시한 변형"과 "원본 보존"을 분리 채점할 수 없다.

---

# 9. 판정 규칙

| 조건 | 판정 |
|---|---|
| T1 중 1개라도 keeper 실패 | 해당 모달리티 **후보 탈락** |
| T2 keeper rate < 70% | 실무 투입 보류 |
| T3 keeper rate < 30% | **해당 샷 타입에 부적합** (모델 전체 평가와 분리) |
| V2V: S8 평균 < 3 | 편집 도구로 부적합 (아무것도 보존하지 않음) |
| 어셈블리에서 톤 연속성 실패 | 개별 점수 무관 **탈락** |
| 게이트(규격·법) 실패 | 총점 무관 탈락 |
| T4 실패 | 감점 없음. **붕괴 방식만 기록** |

## 보조 지표 (반드시 함께 기록)

| 지표 | 정의 |
|---|---|
| Keeper rate | 시도 대비 채택 샷 비율 |
| Cost per usable second | 총비용 ÷ 채택 초 |
| p50 / p90 지연 | p90이 납기를 결정 |
| 드리프트 임계 초 | 아이덴티티가 무너지기 시작하는 시간 (I2V-10, T2V-13) |
| 레퍼런스 상한 | 유지 가능한 최대 인물 수 (R2V-09) |
| 복합 편집 상한 | 동시 성립하는 편집 개수 (V2V-35) |

---

# 10. 참고 기준

- **VBench-2.0** — Human Fidelity / Controllability / Creativity / Physics / Commonsense 5축 18세부
- **Physics-IQ** (DeepMind·INSAIT) — 고체·유체·열역학·광학·자기 5범주
- **V2V-Bench** — 프레임 대응·구조 보존·레이아웃·편집 충실도 등 11차원, 프레임 수/FPS 불일치 자동 실패
- **IVEBench** (ICLR 2026) — 스타일·속성·피사체 모션·카메라 모션 등 8카테고리 35세부
- **Runway AIF 심사** — 구성 품질 / 서사·예술적 응집성 / 독창성 / AI 기법의 창의성·통합도
