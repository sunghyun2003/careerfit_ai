# 개발 일지 (DEVLOG)

일차별 상세 진행 기록. 전체 진행 현황 체크리스트는 [README.md](../README.md#개발-진행-현황) 참고.

## 🚀 1일차: 프로젝트 기획 및 개발 환경 세팅 (2026-06-29)
- 문제 정의 및 기획: 타겟 유저(취업 준비 학부생), 사용 시나리오, 데이터 계획 수립 → [PROJECT_PLAN.md](PROJECT_PLAN.md)
- 프로젝트 구조 세팅: 폴더 구조, .gitignore, .env.example, Cursor 규칙 작성
- 하네스 문서 작성: CHECKLIST.md, EVAL_QUESTIONS.md, PROMPTS.md
- GitHub 저장소 생성 및 첫 커밋

## 🚀 2일차: 백엔드 기본 세팅 및 API 연동 (2026-06-30)
- Python 환경 구축: 가상환경(venv) 세팅 및 백엔드 필수 패키지 설치 완료
- FastAPI 서버 구축: 상태 확인(/health), 공고 조회(/jobs), AI 분석(/analyze) 핵심 엔드포인트 구현
- AI 모델 연동: Gemini 2.5 Flash-Lite API를 연결하여 맞춤형 분석 로직의 뼈대 완성
- 개발 환경 최적화: 원활한 테스트 및 프론트엔드 협업을 위한 Mock Mode 환경변수 적용

## 🚀 3일차: 데이터 파이프라인 구축 (2026-07-03)
- 실습 데이터 확보: jobs.csv 18건, competitions.csv 12건 (결측치·중복·표기 불일치가 포함된 원본)
- 전처리 파이프라인(preprocess.py): 결측치 확인·처리 → 중복 제거 → 스킬 표준화(대소문자·동의어 통일) → 18건을 15건으로 정제
- SQLite 저장: careerfit.db의 jobs 테이블에 15행 저장 및 검증 쿼리(직무별 집계, 스킬 검색) 확인
- RAG 문서 변환: 공고를 자연어 문장으로 변환해 rag_documents.json 15건 생성 (4일차 ChromaDB 입력용)

## 🚀 4일차: RAG 연동 및 React UI 구축 (2026-07-06)
- ChromaDB 벡터 검색(rag_service.py): 질의 시 유사 공고 상위 3건 검색, 컬렉션 자동 적재(backend/chroma_db 영속화)
- /analyze RAG 전환: 검색 결과를 프롬프트 근거로 주입하고 실제 출처(sources) 반환, 할루시네이션 방지 규칙 적용
- 멀티 LLM 프로바이더(llm_service.py 재작성): LLM_MODEL 환경변수로 Gemini/Mistral/HuggingFace/Ollama 전환, ollama_service.py는 통합 후 삭제
- 전처리 보강: 마감일 정규화(YYYY-MM-DD), 기업 유형 분류(company_type) 메타데이터 추가
- React UI(React 19 + Vite + Tailwind): 입력 폼 → 분석 결과 카드 + 출처 카드, 로딩·에러 처리
- 모델 벤치마크 프레임 작성(docs/MODEL_BENCHMARK.md): 평가 기준·테스트 질문 셋 정의

## 🚀 5일차: Docker 컨테이너화 및 Render 배포 (2026-07-07)
- 백엔드 Dockerfile: python:3.11-slim 기반, requirements 선복사로 레이어 캐시 최적화, uvicorn 실행(EXPOSE 8000), 빌드·/health 검증 완료
- 빌드 시점 자동화: `RUN preprocess.py`로 RAG 문서를 이미지 안에서 생성(gitignore 산출물 누락 문제 해결), ChromaDB 웜업(임베딩 모델 79MB 다운로드 + 문서 적재)으로 Render 슬립 후 콜드스타트 제거
- .dockerignore 구성: venv·.env·chroma_db 제외 — API 키와 대용량 파일이 이미지에 들어가지 않도록 차단
- 프론트엔드 Dockerfile: node:22-alpine 멀티스테이지 빌드 → nginx:alpine 정적 서빙(Render 기본 PORT 10000), SPA 새로고침 404 방지(try_files)
- 배포 설정 정비: CORS를 FRONTEND_ORIGINS 환경변수로 전환(기본 localhost 5173·3000), 백엔드 주소 모듈화(frontend/src/api.js, VITE_API_BASE_URL), backend/·frontend/ .env.example 분리
- Render 프론트엔드 배포 가이드 작성(docs/render-frontend-deploy.md)
- requirements.txt 정리: tokenizers(ChromaDB 버전 충돌 해결), requests-oauthlib 추가
- Render 배포 완료: 프론트엔드 https://careerfit-ai-frontend-zgkd.onrender.com · 백엔드 https://careerfit-ai-q3nx.onrender.com — 대시보드 환경변수(VITE_API_BASE_URL, FRONTEND_ORIGINS, GEMINI_API_KEY)로 두 서비스 연결, /health·프론트 접속 확인
- 남은 작업: compose에 env_file 주입(선택), 팀 리플렉션 발표 준비
