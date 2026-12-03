# CareerFit AI
> 취업·공모전 데이터 기반 맞춤형 AI 포트폴리오 코치

취업을 준비하는 학부생이 전공·보유 스킬·관심 직무를 입력하면,
채용 공고 데이터를 근거로 **스킬 매칭 분석과 준비 방향**을 제시하는 AI 서비스입니다.

- 🔗 **Live Demo**: https://careerfit-ai-frontend-zgkd.onrender.com/
- ⚙️ **Backend API (Swagger)**: https://careerfit-ai-q3nx.onrender.com/docs
- Render 무료 플랜이라 15분간 접속이 없으면 슬립됩니다 — 첫 접속·분석이 깨어나는 데 최대 1분쯤 걸릴 수 있어요

## 핵심 기능
- **RAG 기반 AI 커리어 분석**: ChromaDB에서 유사 공고 상위 3건을 검색해 근거로 주입하고, 출처(sources)와 함께 답변 (`/analyze`)
- **멀티 LLM 지원**: `LLM_MODEL` 환경변수 하나로 Gemini(기본) / Mistral / HuggingFace / Ollama(로컬) 전환
- **React UI**: 전공·스킬·직무 입력 폼 → 분석 결과 카드 + 출처 카드
- **공고 조회 API**: CSV 기반 채용 공고 목록/상세 조회 (`/jobs`, `/jobs/{id}`)
- **데이터 전처리 파이프라인**: 결측치 처리 → 중복 제거 → 스킬 표준화 → 마감일 정규화·기업유형 분류 → SQLite 저장 → RAG 문서 변환 (`data/preprocess.py`)
- **Mock Mode**: API 키 없이도 전체 플로우 테스트 가능 (시연·협업용)

## 기술 스택
| 영역 | 기술 |
|---|---|
| 백엔드 | Python, FastAPI |
| LLM | Gemini 2.5 Flash-Lite (기본) · Mistral · HuggingFace · Ollama 전환 가능 |
| 임베딩·벡터 검색 | ChromaDB (기본 임베딩 all-MiniLM-L6-v2) |
| 데이터 | Pandas, SQLite |
| 프론트엔드 | React 19, Vite, Tailwind CSS |
| 실행 환경 | Docker (백엔드·프론트엔드 각각 컨테이너화) + Render 배포 |

## 아키텍처
**서비스 흐름** — 분석 요청이 처리되는 경로:
```mermaid
flowchart LR
    A[React UI<br>localhost:5173] -->|POST /analyze| B[FastAPI<br>localhost:8000]
    B -->|유사 공고 검색| C[(ChromaDB)]
    C -->|관련 문서 3건| B
    B -->|프롬프트 + 컨텍스트| E[LLM API<br>Gemini 기본]
    E -->|answer + sources| B
    B -->|JSON 응답| A
```

**데이터 파이프라인** — 원본 공고가 검색 가능한 데이터가 되기까지:
```mermaid
flowchart LR
    F[jobs.csv<br>원본 공고 18건] -->|preprocess.py<br>결측 처리·중복 제거·표준화| H[rag_documents.json<br>정제 공고 15건]
    F -->|preprocess.py| G[(SQLite<br>careerfit.db)]
    H -->|Docker 빌드 / 서버 기동 시 자동 적재| C[(ChromaDB)]
```
> SQLite는 정제 데이터의 검증·조회용 저장소이고, 실제 `/analyze` 검색은 ChromaDB가 담당합니다.

## AI 모델
| 용도 | 모델 |
|---|---|
| 기본 LLM | Gemini 2.5 Flash-Lite (`LLM_MODEL`로 교체 가능) |
| 임베딩 | all-MiniLM-L6-v2 (ChromaDB 기본) |
| Fallback | Mock Response (API 한도 초과·키 미설정 대비) |

모델 선정 기준과 테스트 프레임: [docs/MODEL_BENCHMARK.md](docs/MODEL_BENCHMARK.md) (벤치마크 진행 중)

## 폴더 구조
```
careerfit_ai/
├── backend/
│   ├── main.py           # FastAPI 앱 진입점 (CORS는 FRONTEND_ORIGINS 환경변수로 설정)
│   ├── requirements.txt
│   ├── .env.example      # 백엔드 환경변수 템플릿 (실제 키 금지)
│   ├── Dockerfile        # 빌드 시 RAG 문서 생성 + ChromaDB 웜업 (+ compose.yaml, .dockerignore)
│   ├── chroma_db/        # (생성됨) ChromaDB 벡터 저장소
│   ├── routers/          # health, jobs, analyze 엔드포인트
│   ├── services/         # llm_service(멀티 LLM 호출·프롬프트), rag_service(ChromaDB 검색)
│   └── data/             # jobs.csv, competitions.csv, preprocess.py, load_chroma.py, test_search.py
│                         #  ↳ 실행 시 생성: careerfit.db, rag_documents.json
├── frontend/             # React 19 + Vite + Tailwind
│   ├── Dockerfile        # Vite 빌드 → nginx 정적 서빙 (Render용, + nginx.conf, .dockerignore)
│   ├── .env.example      # VITE_API_BASE_URL 템플릿
│   └── src/
│       ├── App.jsx       # 상태 관리 + /analyze 호출
│       ├── api.js        # 백엔드 주소 설정 (VITE_API_BASE_URL)
│       └── components/   # InputForm, ResultCard, SourceCard
├── docs/                 # 기획서, 체크리스트, 개발 일지, 모델 벤치마크, Render 배포 가이드
└── harness/              # AI 코딩 도구 공용 규칙 (Claude/Cursor/Gemini 등)
```

## 실행 방법
백엔드와 프론트엔드를 **각각 다른 터미널**에서 실행합니다.

### 터미널 1 — 백엔드
> ⚠️ 반드시 `backend/` 디렉터리 **안에서** 실행해야 합니다.
> (루트에서 실행하면 `from routers import ...` 임포트 에러 발생)

```powershell
git clone <repo-url>
cd careerfit_ai/backend

# 1. 가상환경 생성 및 활성화
python -m venv venv
.\venv\Scripts\Activate.ps1     # macOS/Linux: source venv/bin/activate

# 2. 패키지 설치
pip install -r requirements.txt

# 3. 환경변수 설정 — backend/.env.example을 같은 폴더의 .env로 복사
copy .env.example .env          # macOS/Linux: cp .env.example .env
# GEMINI_API_KEY 입력. 키가 없으면 MOCK_MODE=true로 바꿔 Mock 응답으로 실행 가능

# 4. 데이터 전처리 파이프라인 (필수 — /analyze가 산출물을 사용)
$env:PYTHONUTF8 = "1"           # 한글 Windows 콘솔에서 UnicodeEncodeError 방지
python data\preprocess.py

# 5. 서버 실행 (python main.py 아님!)
uvicorn main:app --reload
```
- 서버: http://127.0.0.1:8000 · API 문서(Swagger): http://127.0.0.1:8000/docs
- 첫 `/analyze` 호출 시 ChromaDB에 문서를 자동 적재하고 임베딩 모델을 최초 1회 다운로드합니다 (인터넷 필요)

### 터미널 2 — 프론트엔드
> Node 20.19+ 또는 22.12+ 필요 (`node -v`로 확인)

```powershell
cd careerfit_ai/frontend
npm install
npm run dev                     # http://localhost:5173
```
- 기본 CORS 허용 오리진은 localhost/127.0.0.1의 **5173·3000 포트** — 다른 주소는 백엔드 `FRONTEND_ORIGINS` 환경변수에 추가

### Docker로 실행
백엔드 — 이미지 빌드 중에 RAG 문서 생성(preprocess.py)과 ChromaDB 웜업(임베딩 모델 다운로드 + 문서 적재)까지 자동 수행되므로, 사전 작업 없이 바로 빌드하면 됩니다:
```powershell
cd careerfit_ai/backend
docker build -t careerfit-backend .
docker run --env-file .env -p 8000:8000 careerfit-backend
```

프론트엔드 — Vite 빌드 후 nginx 정적 서빙(Render 배포용, 10000 포트). `VITE_API_BASE_URL`은 빌드 시점에 번들에 고정됩니다:
```powershell
cd careerfit_ai/frontend
docker build -t careerfit-frontend --build-arg VITE_API_BASE_URL=http://localhost:8000 .
docker run -p 10000:10000 careerfit-frontend
```
- `docker compose up --build`(backend/)도 가능하지만, 현재 compose.yaml은 환경변수를 주입하지 않아 LLM 호출이 되지 않습니다 (`env_file` 추가 예정)
- 프론트 컨테이너를 로컬(:10000)에서 띄우면 백엔드 `.env`의 `FRONTEND_ORIGINS`에 `http://localhost:10000`을 추가해야 CORS를 통과합니다
- Render 배포 절차: [docs/render-frontend-deploy.md](docs/render-frontend-deploy.md) 참고

## 환경변수 설정
백엔드: `backend/.env.example`을 복사해 `backend/.env`에 설정합니다. (`.env`는 절대 커밋하지 않습니다)

| 변수 | 필수 | 설명 |
|---|---|---|
| `MOCK_MODE` | 선택 | `true`면 LLM 호출 없이 Mock 응답 (기본 `false`) |
| `LLM_MODEL` | 선택 | 사용할 LLM. `gemini-2.5-flash-lite`(기본) · `mistral-small-latest` · `huggingface:<모델>` · `ollama:<모델>` |
| `GEMINI_API_KEY` | Gemini 사용 시 | Google AI Studio 발급 키 |
| `MISTRAL_API_KEY` | Mistral 사용 시 | Mistral API 키 |
| `HUGGINGFACE_TOKEN` | HuggingFace 사용 시 | Hugging Face 액세스 토큰 |
| `OLLAMA_BASE_URL` | 선택 | 로컬 Ollama 주소 (기본 `http://localhost:11434`) |
| `FRONTEND_ORIGINS` | 배포 시 | CORS 허용 프론트엔드 주소 목록(쉼표 구분). 미설정 시 localhost/127.0.0.1의 5173·3000 허용 |

프론트엔드: 기본으로 `http://localhost:8000`의 백엔드를 호출합니다. 다른 주소를 쓰려면 `frontend/.env`에 `VITE_API_BASE_URL=<백엔드 주소>`를 설정하세요(템플릿: `frontend/.env.example`). Docker/Render 빌드에서는 이 값이 **빌드 시점**에 번들에 고정되므로 변경하면 재빌드가 필요합니다. (API 키는 절대 `VITE_` 변수에 넣지 않기 — 브라우저에 노출됩니다)

## API 문서
| 메서드 | 경로 | 설명 |
|---|---|---|
| GET | `/health` | 서버 상태 확인 |
| GET | `/jobs` | 채용 공고 전체 목록 |
| GET | `/jobs/{job_id}` | 공고 상세 (없으면 404) |
| POST | `/analyze` | RAG 기반 AI 커리어 분석 |

**POST /analyze 예시**
```json
// 요청
{ "major": "화학공학", "skills": ["Python", "Excel"], "job_type": "데이터 분석" }
// 응답 — sources는 ChromaDB 검색 상위 3건 (distance가 낮을수록 유사)
{
  "answer": "…스킬 평가·준비 방향·추천 프로젝트 분석 답변…",
  "sources": [
    { "company": "테크스타트업A", "title": "데이터 분석가", "required_skills": "", "job_type": "데이터 분석", "distance": 0.8312 }
  ]
}
```

## 개발 진행 현황
- [x] 1일차: 프로젝트 기획 및 개발 환경 세팅
- [x] 2일차: FastAPI 서버 구축 및 Gemini API 연결
- [x] 3일차: 데이터 파이프라인 구축 (CSV 전처리 → SQLite 저장 → RAG 문서 변환)
- [x] 4일차: ChromaDB 검색 + RAG 기반 /analyze + React UI
- [x] 5일차: Docker 컨테이너화 + Render 배포 완료

> 일차별 상세 개발 일지는 [docs/DEVLOG.md](docs/DEVLOG.md) 참고

## 문제 해결 방법
| 증상 | 원인 / 해결 |
|---|---|
| `ImportError: routers` | 루트에서 실행함 → `backend/` 안에서 `uvicorn main:app --reload` |
| `python main.py` 해도 아무 반응 없음 | `__main__` 블록 없음 → uvicorn으로 실행 |
| 답변이 `[MOCK 응답]`으로 나옴 | `MOCK_MODE=true` 상태 → 사용할 프로바이더의 키 설정 후 `MOCK_MODE=false` |
| `[API 한도 초과]` (429) | LLM 무료 한도 초과 → `MOCK_MODE=true`로 전환하거나 `LLM_MODEL`로 다른 프로바이더 사용 |
| 로컬에서 첫 `/analyze` 호출이 오래 걸리거나 실패 | 최초 1회 임베딩 모델 다운로드 + ChromaDB 적재 → 인터넷 연결 확인 후 재시도 (Docker 이미지는 빌드 시 웜업되어 해당 없음) |
| 프론트에서 CORS 에러 | 프론트 주소가 허용 목록에 없음 → 백엔드 `FRONTEND_ORIGINS`에 주소 추가 (기본 허용: localhost/127.0.0.1의 5173·3000) |
| `npm run dev` 실행 실패 | Node 버전 부족 → 20.19+ 또는 22.12+로 업그레이드 |
| preprocess.py 실행 시 `UnicodeEncodeError: 'cp949' codec ...` | 한글 Windows 콘솔 인코딩 문제 → `$env:PYTHONUTF8="1"` 설정 후 실행 |
| jobs.csv 수정이 반영 안 됨 | 공고는 서버 시작 시 1회 로드 → 서버 재시작 필요 |
| `GET /jobs` 500 에러 (알려진 이슈) | 서버가 정제 전 원본 CSV를 직접 읽어 결측 deadline이 JSON 변환에 실패 → 추후 수정 예정 (RAG 분석 경로 `/analyze`는 정상) |
| 컨테이너 답변이 `[오류] GEMINI_API_KEY가 .env에 없습니다` | 컨테이너에 환경변수 미주입 → `docker run --env-file .env ...`로 실행 |
| 컨테이너에서 `LLM_MODEL=ollama:...` 연결 실패 | 컨테이너 안의 localhost는 컨테이너 자신 → `OLLAMA_BASE_URL=http://host.docker.internal:11434` 설정 |

## 향후 계획
- 이력서 PDF 자동 분석
- 공모전 마감일 캘린더 연동
- 공모전 데이터(competitions.csv) 검색 연동
- 분석 결과 구조화(매칭·부족 스킬 필드) 및 결과 카드 확장

## 사용한 오픈소스
| 구성 요소 | 라이선스 |
|---|---|
| FastAPI | MIT |
| React | MIT |
| ChromaDB | Apache-2.0 |
| SQLite | Public Domain |
| pandas | BSD-3-Clause |
| Docker | Apache-2.0 |
| Ollama | MIT |

## 라이선스
이 프로젝트는 MIT 라이선스로 공개합니다. 자세한 내용은 LICENSE 파일을 참고하세요.

## Developer
- **Name**: 성현 (Seonghyeon)
- **Role**: Backend / AI Service Development
- **GitHub**: [@sunghyun2003](https://github.com/sunghyun2003)
- **Email**: sunghyun2003@gmail.com
