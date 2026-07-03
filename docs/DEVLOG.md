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
