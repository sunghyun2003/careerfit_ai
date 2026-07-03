# CareerFit AI
> 취업·공모전 데이터 기반 맞춤형 AI 포트폴리오 코치

취업을 준비하는 학부생이 전공·보유 스킬·관심 직무를 입력하면,
채용 공고 데이터를 근거로 **스킬 매칭 분석과 준비 방향**을 제시하는 AI 서비스입니다.

- 🔗 **Live Demo**: (5일차 Docker 배포 후 추가 예정)

## 핵심 기능
- **공고 조회 API**: CSV 기반 채용 공고 목록/상세 조회 (`/jobs`, `/jobs/{id}`)
- **AI 커리어 분석**: Gemini 2.5 Flash-Lite가 ① 현재 스킬 평가 → ② 부족 스킬과 준비 방향 → ③ 추천 프로젝트·공모전 3단계로 답변 (`/analyze`)
- **Mock Mode**: API 키 없이도 전체 플로우 테스트 가능 (프론트엔드 협업·시연용)
- **데이터 전처리 파이프라인**: 결측치 처리 → 중복 제거 → 스킬 표준화(`python`/`PYTHON` → `Python`) → SQLite 저장 → RAG 문서 변환 (`data/preprocess.py`, 공고 18건 → 15건 정제)
- (4일차 예정) ChromaDB 기반 RAG로 실제 공고를 근거로 인용하는 답변

## 기술 스택
| 영역 | 기술 |
|---|---|
| 백엔드 | Python, FastAPI |
| AI API | Gemini 2.5 Flash-Lite (google-generativeai) |
| 데이터 | Pandas, SQLite, ChromaDB |
| 프론트엔드 | React, Vite (4일차 예정) |
| 실행 환경 | Docker (5일차 예정) |

## 폴더 구조
```
careerfit_ai/
├── .env.example          # 환경변수 템플릿 (실제 키 금지)
├── backend/
│   ├── main.py           # FastAPI 앱 진입점
│   ├── requirements.txt
│   ├── routers/          # health, jobs, analyze 엔드포인트
│   ├── services/         # llm_service (Gemini 호출·프롬프트)
│   └── data/             # 원본 CSV(jobs·competitions), preprocess.py
│                         #  ↳ 실행 시 생성: careerfit.db, rag_documents.json
├── docs/                 # 기획서, 체크리스트, 평가 질문, 프롬프트 규칙
└── frontend/             # React + Vite (4일차 예정)
```

## 실행 방법
> ⚠️ 서버는 반드시 `backend/` 디렉터리 **안에서** 실행해야 합니다.
> (루트에서 실행하면 `from routers import ...` 임포트 에러 발생)

```powershell
git clone <repo-url>
cd careerfit_ai/backend

# 1. 가상환경 생성 및 활성화
python -m venv venv
.\venv\Scripts\Activate.ps1     # macOS/Linux: source venv/bin/activate

# 2. 패키지 설치
pip install -r requirements.txt

# 3. 환경변수 설정 — .env는 backend/ 안에 있어야 함
copy ..\.env.example .env       # macOS/Linux: cp ../.env.example .env
# .env를 열어 GEMINI_API_KEY 입력 (키가 없으면 MOCK_MODE=true)

# 4. (선택) 데이터 전처리 파이프라인 — careerfit.db, rag_documents.json 생성
#    아직 서버는 이 산출물을 읽지 않음 (4일차 ChromaDB 연동 때 필수가 됨)
$env:PYTHONUTF8 = "1"           # 한글 Windows 콘솔에서 UnicodeEncodeError 방지
python data\preprocess.py

# 5. 서버 실행 (python main.py 아님!)
uvicorn main:app --reload
```
- 서버: http://127.0.0.1:8000 · API 문서(Swagger): http://127.0.0.1:8000/docs

## 환경변수 설정
`backend/.env` 파일에 설정합니다. (`.env`는 절대 커밋하지 않습니다)

| 변수 | 필수 | 설명 |
|---|---|---|
| `GEMINI_API_KEY` | 실제 응답 시 | Gemini API 키. 없으면 자동으로 Mock 응답 |
| `MOCK_MODE` | 선택 | `true`면 API 호출 없이 Mock 응답 (기본 `false`) |

## API 문서
| 메서드 | 경로 | 설명 |
|---|---|---|
| GET | `/health` | 서버 상태 확인 |
| GET | `/jobs` | 채용 공고 전체 목록 |
| GET | `/jobs/{job_id}` | 공고 상세 (없으면 404) |
| POST | `/analyze` | AI 커리어 분석 |

**POST /analyze 예시**
```json
// 요청
{ "major": "화학공학", "skills": ["Python", "Excel"], "job_type": "데이터 분석" }
// 응답
{ "answer": "…3단계 분석 답변…", "sources": [] }
```

## 개발 진행 현황
- [x] 1일차: 프로젝트 기획 및 개발 환경 세팅
- [x] 2일차: FastAPI 서버 구축 및 Gemini API 연결
- [x] 3일차: 데이터 파이프라인 구축 (CSV 전처리 → SQLite 저장 → RAG 문서 변환)
- [ ] 4일차: ChromaDB 검색 + RAG 기반 /analyze + React UI
- [ ] 5일차: Docker + 포트폴리오 완성

> 일차별 상세 개발 일지는 [docs/DEVLOG.md](docs/DEVLOG.md) 참고

## 문제 해결 방법
| 증상 | 원인 / 해결 |
|---|---|
| `ImportError: routers` | 루트에서 실행함 → `backend/` 안에서 `uvicorn main:app --reload` |
| `python main.py` 해도 아무 반응 없음 | `__main__` 블록 없음 → uvicorn으로 실행 |
| 답변이 `[MOCK 응답]`으로 나옴 | `GEMINI_API_KEY` 미설정 또는 `MOCK_MODE=true` |
| `[API 한도 초과]` (429) | Gemini 무료 한도 초과 → `MOCK_MODE=true`로 전환 후 실습 계속 |
| jobs.csv 수정이 반영 안 됨 | 공고는 서버 시작 시 1회 로드 → 서버 재시작 필요 |
| preprocess.py 실행 시 `UnicodeEncodeError: 'cp949' codec ...` | 한글 Windows 콘솔 인코딩 문제 → `$env:PYTHONUTF8="1"` 설정 후 실행 |
| `GET /jobs` 500 에러 (알려진 이슈) | 서버가 정제 전 원본 CSV를 직접 읽어 결측 deadline이 JSON 변환에 실패 → 4일차에 정제 데이터 연동으로 해결 예정 |

## 향후 계획
- 이력서 PDF 자동 분석
- 공모전 마감일 캘린더 연동
- 공모전 데이터 추가 (현재는 채용 공고만)

## Developer
- **Name**: 성현 (Seonghyeon)
- **Role**: Backend / AI Service Development
- **GitHub**: [@sunghyun2003](https://github.com/sunghyun2003)
- **Email**: sunghyun2003@gmail.com
