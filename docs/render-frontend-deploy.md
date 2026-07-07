# CareerFit AI — 프론트엔드 Render 배포 가이드

React/Vite 프론트엔드를 Docker 기반으로 Render에 배포하고, 이미 배포된 FastAPI 백엔드와 연결하는 전체 과정.
(Render 공식 문서 기준으로 검증됨 — 2026-07)

---

## 1. 로컬 실행 방법

터미널 2개가 필요하다:

```powershell
# 터미널 1 — 백엔드
cd backend
.\venv\Scripts\python.exe -m uvicorn main:app --reload

# 터미널 2 — 프론트엔드
cd frontend
npm run dev        # → http://localhost:5173
```

환경변수를 아무것도 설정하지 않아도 로컬에서는 동작한다:
- 프론트는 기본값 `http://localhost:8000`으로 백엔드를 호출 ([frontend/src/api.js](../frontend/src/api.js))
- 백엔드 CORS는 기본값으로 `localhost:5173/3000` 계열을 허용 ([backend/main.py](../backend/main.py))

## 2. 프론트엔드 환경변수 (VITE_API_BASE_URL)

| 환경 | 값 | 설정 위치 |
|---|---|---|
| 로컬 | (설정 불필요 — 기본값 localhost:8000) | `frontend/.env` (선택) |
| Render | `https://<백엔드-서비스>.onrender.com` | Render 대시보드 → Environment |

⚠️ **Vite 환경변수는 "빌드 시점"에 번들에 구워진다.** 배포 후 값을 바꾸면 반드시 **재배포(rebuild)** 해야 반영된다. 그리고 `VITE_` 접두사 변수는 사용자 브라우저에 그대로 공개되므로 **API Key를 절대 넣지 않는다** — 주소만 넣는다.

## 3. 백엔드 CORS 환경변수 (FRONTEND_ORIGINS)

백엔드가 "어느 프론트엔드 주소의 요청을 허용할지" 목록. 쉼표로 구분:

```
FRONTEND_ORIGINS=http://localhost:5173,http://127.0.0.1:5173,https://<프론트-서비스>.onrender.com
```

- 설정하지 않으면 로컬 개발 기본값(localhost:5173/3000 계열)만 허용된다
- **Render의 백엔드 서비스 환경변수에 프론트엔드 URL을 반드시 포함**해야 배포된 프론트가 API를 호출할 수 있다
- `allow_origins=["*"]`는 쓰지 않는다 (아무 사이트나 우리 API를 호출할 수 있게 됨)

## 4. 프론트엔드 Dockerfile 설명

[frontend/Dockerfile](../frontend/Dockerfile)은 **멀티 스테이지 빌드**다:

```
1단계 (node:22-alpine): npm ci → vite build → dist/ 생성   ← 큰 주방에서 조리
2단계 (nginx:alpine):   dist/만 복사해서 정적 서빙          ← 작은 카트로 서빙
```

- 최종 이미지에는 Node/소스코드가 없고 정적 파일 + nginx만 들어가 매우 작다
- `ARG VITE_API_BASE_URL` 선언이 핵심: Render는 대시보드 환경변수를 빌드 인자로 자동 전달하는데, **Dockerfile에 ARG 선언이 없으면 Docker가 그 값을 무시**한다 ([Render 공식 문서](https://render.com/docs/docker) "Environment variable translation")
- nginx는 `listen 10000` — Render 웹 서비스의 기본 PORT가 10000이라서다 ([문서](https://render.com/docs/web-services))

## 5. Render에 프론트엔드 배포하기 (전체 과정)

1. 모든 변경을 GitHub에 push한다
2. [Render 대시보드](https://dashboard.render.com) → **New → Web Service**
3. GitHub 저장소 `careerfit_ai` 연결
4. 설정 입력:
   | 항목 | 값 |
   |---|---|
   | Name | `careerfit-frontend` (원하는 이름) |
   | Language | **Docker** |
   | Branch | `main` |
   | **Root Directory** | **`frontend`** ← 모노레포의 핵심 설정 |
   | Instance Type | Free |
5. **Environment Variables**에 추가: `VITE_API_BASE_URL` = 백엔드 URL (아래 §6)
6. **Create Web Service** → 빌드 로그를 지켜본다 (첫 빌드 3~5분)
7. 완료되면 `https://careerfit-frontend.onrender.com` 형태의 URL이 발급된다
8. **백엔드 서비스로 이동** → Environment → `FRONTEND_ORIGINS`에 방금 발급된 프론트 URL 추가 → 백엔드 재배포

Root Directory를 `frontend`로 지정하면: Dockerfile을 `frontend/Dockerfile`에서 찾고, 빌드 컨텍스트도 `frontend/`가 되며, **backend만 바뀐 커밋으로는 프론트가 재배포되지 않는다** ([모노레포 문서](https://render.com/docs/monorepo-support)).

## 6. Render 환경변수 설정값 정리

**프론트엔드 서비스** (careerfit-frontend):
```
VITE_API_BASE_URL=https://<백엔드-서비스이름>.onrender.com
```

**백엔드 서비스** (기존에 배포된 것):
```
GEMINI_API_KEY=<실제 키 — 대시보드에만 입력, 코드/GitHub 금지>
FRONTEND_ORIGINS=http://localhost:5173,http://127.0.0.1:5173,https://<프론트-서비스이름>.onrender.com
```

`<...>` 부분은 각자의 실제 서비스 이름으로 교체한다.

## 7. 배포 후 확인 방법

1. 브라우저에서 프론트 URL 접속 → CareerFit AI 화면이 뜨는지
2. F12 → Network 탭을 열고 분석 요청 제출 → `/analyze` 요청의 URL이 **백엔드 onrender.com 주소**로 나가는지 (localhost:8000이면 VITE_API_BASE_URL 미적용 → 값 확인 후 재배포)
3. 응답 200 + 화면에 분석 결과 카드가 뜨면 성공
4. 백엔드 직접 확인: `https://<백엔드>.onrender.com/health` → `{"status":"ok",...}`

⚠️ **무료 플랜 주의**: 15분간 트래픽이 없으면 서비스가 잠들고, 다시 깨어나는 데 **약 1분** 걸린다 ([문서](https://render.com/docs/free)). 발표 직전에 미리 한 번 접속해서 깨워두면 시연이 매끄럽다. 월 750시간 무료 한도도 있다.

## 8. CORS 오류 해결 방법

콘솔에 `blocked by CORS policy`가 보이면:

1. **백엔드**의 `FRONTEND_ORIGINS`에 프론트 URL이 정확히 들어있는지 확인 — 흔한 실수:
   - 끝에 슬래시를 붙임 (`...onrender.com/` ❌ → `...onrender.com` ⭕)
   - `http`/`https` 혼동 (Render는 https)
   - 오타, 대소문자
2. 환경변수 수정 후 **백엔드를 재배포**했는지 (env 변경은 재시작해야 반영)
3. 그래도 안 되면 백엔드 로그에서 실제 요청의 Origin 헤더를 확인해 목록과 대조

참고: `ERR_CONNECTION_REFUSED`는 CORS가 아니라 "백엔드가 안 떠 있음"이고, CORS 오류는 반드시 콘솔에 "CORS"라는 단어가 나온다.

## 9. Git에 올리면 안 되는 파일 목록

| 올리면 안 됨 ❌ | 올려도 됨 ✅ |
|---|---|
| `.env`, `backend/.env`, `frontend/.env` (실제 키) | `.env.example`, `backend/.env.example`, `frontend/.env.example` (placeholder만) |
| `backend/venv/`, `frontend/node_modules/` | `requirements.txt`, `package.json`, `package-lock.json` |
| `frontend/dist/` (빌드 산출물) | `frontend/Dockerfile`, `frontend/nginx.conf` |
| `backend/chroma_db/`, `*.db` | 소스 코드 전부 |

`.gitignore`가 이미 이 목록을 강제한다. 커밋 전 `git status`에서 `.env`가 보이면 **절대 add 하지 말 것**. 실수로 키를 올렸다면 키를 삭제하는 게 아니라 **발급처에서 키를 폐기하고 재발급**해야 한다 (GitHub 히스토리에 영원히 남으므로).

---

참고: 프론트엔드처럼 정적 파일만 서빙하는 경우 Render의 **Static Site** 타입(무료, CDN 서빙, 슬립 없음)이 더 간단한 대안이지만, 이 가이드는 Docker 학습 목적에 맞춰 Docker Web Service 기준으로 작성됐다.
