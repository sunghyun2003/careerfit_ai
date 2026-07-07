# CareerFit AI — Design Skill

React UI를 바이브코딩할 때 이 문서를 따른다. 목표: **전문성 + 친근함**.
사용자는 취업·공모전을 준비하는 대학생이다 — 신뢰감을 주되(커리어 조언 서비스), 딱딱한 기업 대시보드처럼 굴지 않는다. 과도하게 화려하기보다 **설명 가능한 디자인**: 발표 화면에서 입력→분석→근거가 한눈에 읽혀야 한다.

- 스택: React 19 + Tailwind CSS v3.4 (Vite)
- 이 문서와 기존 코드가 충돌하면 **이 문서가 우선**한다. 기존 코드의 알려진 결함은 §6 목록 참고.

---

## 1. 컬러 팔레트

Tailwind 기본 팔레트만 사용한다. 임의 헥스값(`bg-[#...]`) 금지.
아래 대비율은 WCAG 2.x 공식으로 계산·검증된 값이다. 규칙만 따르면 되고 수치는 근거용 참고치다.

| 역할 | 클래스 | 헥스 | 용도 |
|---|---|---|---|
| Primary | `blue-600` | #2563eb | 주 액션 버튼 배경, 링크 (흰 글자 대비 5.17:1, AA 통과) |
| Primary hover | `blue-700` | #1d4ed8 | 버튼 hover (흰 글자 대비 6.70:1) |
| 포커스 링 | `blue-500` | #3b82f6 | `focus:ring-2 focus:ring-blue-500` 전용 (비텍스트 UI는 3:1 기준이라 통과. 단 **글자 배경으로는 금지** — 흰 글자 대비 3.68:1로 미달) |
| Secondary (성공 강조) | `emerald-500` | #10b981 | 결과 카드 왼쪽 보더 등 **장식 전용** (흰 배경 대비 2.54:1 — 텍스트·아이콘 색 금지) |
| Secondary 텍스트 | `emerald-700` | #047857 | 성공 관련 텍스트가 필요할 때 (대비 5.48:1) |
| 페이지 배경 | `slate-50` | #f8fafc | body 배경 |
| 카드 배경 | `white` | #ffffff | 카드/입력 폼 |
| 제목 h1 | `slate-800` | #1e293b | 페이지 제목 |
| 제목 h2·h3 | `slate-700` | #334155 | 카드/섹션 제목 |
| 본문 | `slate-600` | #475569 | 일반 본문 (대비 7.58:1) |
| 보조 텍스트 | `slate-500` | #64748b | 캡션·설명. **white 또는 slate-50 배경 위에서만** (각 4.76:1 / 4.55:1로 통과. red-50 등 유색 배경 위에서는 미달하므로 금지) |
| 카드 보더 | `slate-200` | #e2e8f0 | 카드 테두리, 구분선 |
| 입력 보더 | `slate-300` | #cbd5e1 | input 테두리 |
| 에러 텍스트 | `red-700` | #b91c1c | 에러 메시지 글자 (red-50 위 5.91:1) |
| 에러 배경 | `red-50` | #fef2f2 | 에러 배너 배경 |
| 에러 보더 | `red-200` | #fecaca | **보더 전용, 배경으로 승격 금지** (red-700 글자와 4.47:1로 미달) |

규칙:
- 버튼 배경은 `blue-600`, hover는 `blue-700`. **어떤 상태에서든 흰 글자의 배경으로 `blue-500` 금지.**
- disabled 버튼은 `disabled:bg-slate-300 disabled:text-slate-500` (흰 글자는 slate-300 위에서 1.48:1로 판독 불가).
- 상태(성공/에러)를 색으로만 전달하지 않는다 — 텍스트 라벨을 병행한다.
- 새 색이 필요하면 위 표의 계열(slate/blue/emerald/red) 안에서 고른다. 새 계열 도입 금지.
  예외 1건 사전 승인: 향후 신뢰도(confidence) 표시가 구현되면 low confidence 경고에 `amber` 계열을 쓴다 (§7).

## 2. 타이포그래피

시스템 폰트 스택(`font-sans`, Tailwind 기본)을 그대로 쓴다. 웹폰트는 추가하지 않는다.

| 요소 | 클래스 |
|---|---|
| h1 (페이지 제목, 페이지당 1개) | `text-2xl font-bold text-slate-800` |
| h2 (카드/섹션 제목) | `text-lg font-semibold text-slate-700` |
| h3 (카드 내 소제목) | `text-base font-semibold text-slate-700` |
| 본문 | `text-sm text-slate-600 leading-relaxed` |
| 보조/캡션 | `text-xs text-slate-500` (§1의 배경 제한 준수) |
| 버튼 라벨 | `text-sm font-medium` |
| 입력 라벨 | `text-sm font-medium text-slate-600` |

규칙:
- 제목 계층을 건너뛰지 않는다: h1 → h2 → h3.
- 한국어 본문은 `leading-relaxed` 필수 (기본 행간은 답답함).
- LLM 응답처럼 줄바꿈 있는 텍스트는 `whitespace-pre-line`으로 렌더링한다.
- 장식용 이모지는 `<span aria-hidden="true">📊</span>`처럼 분리한다 (스크린리더 낭독 방지).
- 굵기는 `font-medium`/`font-semibold`/`font-bold` 3단계만. `font-light` 금지.

## 3. 컴포넌트 구조와 UI 상태

```
App (src/App.jsx)
├── InputForm    — 사용자 입력 수집
├── (error 배너)  — App이 직접 렌더
├── (loading 표시) — App이 직접 렌더
├── ResultCard   — LLM 분석 결과 표시
└── SourceCard   — 참고 공고 출처 목록
```

**UI 상태 5종** — 화면은 항상 이 중 하나이며, 사용자가 지금 어느 상태인지 알 수 있어야 한다:

| 상태 | 조건 | 렌더 |
|---|---|---|
| empty | 분석 전 | InputForm만 |
| loading | 요청 중 | InputForm(버튼 disabled) + 로딩 표시 |
| error | 요청/분석 실패 | InputForm + 에러 배너 |
| success | 결과 수신 | InputForm + ResultCard + SourceCard |
| no sources | 결과는 있으나 sources 빈 배열 | InputForm + ResultCard + **"참고한 공고 데이터가 없습니다" 안내** (App이 렌더 — 출처 없음을 숨기지 않는다) |

**App** — 서버 상태의 유일한 소유자 (`result`, `isLoading`, `error`). API 호출(fetch)은 App에만 존재한다.
- API 주소: `frontend/src/api.js`의 `API_BASE_URL`을 import해서 쓴다 (환경변수 `VITE_API_BASE_URL`, 기본값 `http://localhost:8000`) — 컴포넌트에서 주소를 하드코딩하지 않는다
- **백엔드 계약**: `/analyze`는 실패 시에도 HTTP 200으로 `answer`가 `"[오류]"` 또는 `"[API 한도 초과]"`로 시작하는 문자열을 반환할 수 있다. `setResult(data)` 호출 **전에** `data.answer`의 프리픽스를 검사해, 해당하면 `setResult` 대신 아래 매핑 표의 문구로 `setError`를 호출한다 (원문은 `console.error`로만).
- **에러 문구 매핑 표** (화면에는 항상 이 문구만, 원시 메시지 금지):

  | 상황 | 표시 문구 |
  |---|---|
  | 네트워크 실패 (`err instanceof TypeError`) | `서버에 연결할 수 없습니다. 백엔드 서버가 실행 중인지 확인해주세요.` |
  | HTTP 4xx/5xx | `서버 오류가 발생했습니다. (코드: {status})` |
  | answer가 `[API 한도 초과]` 시작 | `AI 사용량 한도에 도달했어요. 잠시 후 다시 시도해주세요.` |
  | answer가 `[오류]` 시작 / 그 외 | `분석에 실패했습니다. 잠시 후 다시 시도해주세요.` |

- 에러 배너: `role="alert"` + `mt-4 p-4 bg-red-50 border border-red-200 rounded-lg text-red-700 text-sm`
- 로딩 표시: `role="status"` + `mt-8 text-center text-slate-500`, 문구는 `분석 중입니다... 최대 30초 정도 걸릴 수 있어요.` (LLM 대기가 길므로 기대 시간을 알려준다)

**InputForm** — 반드시 `<form onSubmit={...}>` + `<button type="submit">` 구조 (Enter 제출 지원).
- 모든 input은 `id`를 갖고 label은 `htmlFor`로 연결한다. placeholder는 예시 표기용이지 label 대용이 아니다.
- `maxLength`: 전공 50, 스킬 200, 직무 50.
- 제출 버튼 비활성 조건: `isLoading` 중이거나 세 필드 중 하나라도 빈 값일 때.
- 제출 버튼 클래스: `w-full bg-blue-600 hover:bg-blue-700 disabled:bg-slate-300 disabled:text-slate-500 text-white font-medium py-2 px-4 rounded-lg transition-colors text-sm`

**ResultCard** — 성공 결과 전용.
- 전체 클래스 (카드 셸 + 시그니처, 이 문자열 그대로): `bg-white rounded-xl shadow-sm border border-slate-200 border-l-4 border-l-emerald-500 p-6`
  (왼쪽만 에메랄드가 되려면 반드시 `border-l-emerald-500`을 쓴다 — `border-emerald-500`은 4면 색을 전부 덮는다)
- `answer`가 없거나 빈 문자열이면 렌더하지 않는다 (빈 성공 카드 금지). 에러 프리픽스 문자열은 App 단계에서 이미 걸러져 이 카드에 도달하지 않는다.

**SourceCard** — 공고 출처 리스트. 항목당: 회사명 — 직무명 (`text-sm font-medium text-slate-700`) + 부가 정보 한 줄 (`text-xs text-slate-500`).
- 부가 정보는 백엔드 `sources` 배열에 실제로 존재하는 필드만 표시한다 (현재: company, title, required_skills, distance — 없는 필드를 상상해서 표시하지 않는다).
- 빈 배열 처리는 §3 UI 상태 표의 "no sources" 규칙을 따른다 (안내는 App이 렌더, SourceCard 내부에 도달 불가능한 빈 상태 분기를 두지 않는다).

새 컴포넌트를 만들 때: 카드형 UI는 §4의 카드 셸을 그대로 쓰고, 서버 데이터·로딩·에러 상태는 App에 두고 props로 내린다. 접힘/펼침 같은 순수 로컬 UI 상태는 해당 컴포넌트의 useState로 둬도 된다.

## 4. 레이아웃 규칙

- **페이지 셸**: `min-h-screen bg-slate-50 py-10 px-4` > `max-w-2xl mx-auto` — 모든 화면은 이 단일 중앙 컬럼 안에 산다. 2컬럼 레이아웃 금지 (모바일 우선 — 대학생 사용자는 폰으로 본다).
- **카드 셸**: `bg-white rounded-xl shadow-sm border border-slate-200 p-6` — 모든 카드의 기본형. 그림자는 `shadow-sm`까지만 (가벼운 느낌 유지).
- **간격**: 카드·섹션 등 블록 사이 수직 간격은 부모 컨테이너의 `space-y-4`(섹션 그룹 사이는 `mt-8`)로 준다. 텍스트 요소 내부의 소간격(`mb-1`, `mb-2`, `mt-1`)은 자유.
- **둥글기**: 카드 `rounded-xl`, 입력/버튼 `rounded-lg`. 이 두 값만 쓴다.
- **입력 필드**: `w-full border border-slate-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500` — `focus:outline-none`은 반드시 `focus:ring-*`와 함께 (포커스 표시 제거 금지).
- 반응형 분기(`sm:` 등)는 필요할 때만 추가하고, 기본(모바일)이 항상 완결된 화면이어야 한다.

## 5. 금지 사항

**보안**
- `dangerouslySetInnerHTML` 절대 금지 — LLM 응답은 항상 JSX 텍스트 노드로 렌더링한다 (React 자동 이스케이프 유지).
- API 키·비밀값을 프론트 코드/`VITE_` 환경변수에 넣지 않는다 (`VITE_` 변수는 번들에 공개된다).
- 원시 예외 메시지(`err.message`)를 화면에 출력하지 않는다 — §3의 매핑 표 문구만 표시하고 원문은 `console.error`.

**정직성 (AI 서비스 윤리)**
- sources(근거 공고)를 숨기지 않는다 — 출처가 없으면 없다고 표시한다 (§3 "no sources").
- 실제 없는 채용 정보처럼 보이게 꾸미지 않는다 (가짜 로고·가짜 마감일·있어 보이는 placeholder 데이터 금지).
- 신뢰도(confidence) 표시가 구현되면 낮은 값을 숨기거나 생략하지 않는다.

**접근성**
- label 없는 input 금지 (`htmlFor` + `id` 필수).
- `focus:outline-none`을 포커스 링 대체 없이 쓰지 않는다.
- 흰 글자 + `blue-500` 배경 조합 금지 (§1).
- `index.html`의 `lang`은 `"ko"`.

**스타일**
- 인라인 `style={{...}}` 금지, 임의값(`w-[123px]`, `bg-[#abc]`) 금지 — Tailwind 스케일만.
- 새 색 계열·웹폰트·아이콘 라이브러리를 추가하지 않는다 (§1의 amber 예외 제외).
- 과도한 애니메이션 금지 — 허용 범위는 `transition-colors` 수준까지 (스피너 회전은 허용).
- `<div onClick>`으로 버튼 흉내 금지 — 클릭 가능한 것은 `<button>` 또는 `<a>`.

**구조**
- 자식 컴포넌트에서 fetch 금지 — API 호출은 App에만.
- 서버 데이터·로딩·에러 상태를 자식 컴포넌트의 useState로 만들지 않는다 (순수 로컬 UI 상태는 허용 — §3).

## 6. 알려진 기존 코드 결함 (이 문서 기준으로 고칠 것)

새 코드는 이 문서를 따르고, 아래는 만나는 대로 고친다. 위쪽이 우선순위 높음:

1. `App.jsx` — `"[오류]"`/`"[API 한도 초과]"` 응답이 성공 카드로 렌더됨 (§3 프리픽스 검사 없음), `setError(err.message)`로 원시 메시지 노출, 에러 배너 `role="alert"` 없음, 로딩 `role="status"` 없음, API_BASE 하드코딩
2. `InputForm.jsx` — `<form>` 없음(Enter 제출 불가), label-input 미연결, 버튼이 `bg-blue-500 hover:bg-blue-600`(규정: `blue-600`/`blue-700`), maxLength 없음
3. `index.html` — `lang="en"` → `"ko"`, `<title>frontend</title>` → `CareerFit AI`
4. `ResultCard.jsx` — 카드 셸의 `border border-slate-200` 누락, answer 빈 값 가드 없음
5. `SourceCard.jsx` — 도달 불가능한 빈 상태 분기 (죽은 코드) — §3 "no sources" 방식으로 이관
6. (여유 있을 때) `ResultCard.jsx`/`SourceCard.jsx` — 제목 이모지 aria-hidden 분리

## 7. 기획 단계 필드 (백엔드 미구현 — 구현 시 이 규격으로)

초기 기획의 응답 필드 중 아직 백엔드가 반환하지 않는 것들. **구현 전까지 UI에 상상해서 그리지 않는다** (§3 "존재하는 필드만" 규칙). 백엔드가 반환하기 시작하면:

- `matched_skills` / `missing_skills` / `recommended_projects` → ResultCard 내부에 h3 소제목으로 구획해 표시
- `confidence` → ResultCard 상단에 텍스트+수치로 표시하되, **낮은 신뢰도를 숨기지 않는다**. low confidence 경고 색은 `amber` 계열 사용 (§1에서 사전 승인된 유일한 추가 색 계열 — 채택 시 대비 검증 필수: `amber-700` #b45309는 흰 배경 위 4.52:1로 AA 통과, `amber-500` 이하 밝기는 텍스트 금지)
- sources의 `matched_reason`(왜 이 공고가 매칭됐는지) → SourceCard 부가 정보 줄에 표시

## 발표용 기준

발표자가 화면을 보며 다음을 설명할 수 있어야 한다:
1. 사용자가 무엇을 입력하는가? (InputForm)
2. AI가 어떤 분석 결과를 주는가? (ResultCard)
3. 어떤 공고·데이터가 근거인가? (SourceCard — 근거를 숨기지 않는 것이 이 서비스의 정체성)
4. 신뢰도가 높거나 낮은 이유는 무엇인가? (confidence 구현 후)
