# 1. 베이스 이미지 선택
# Python 3.11 슬림 버전 — 불필요한 것 없이 가벼운 이미지
# 요리 비유: 기본 주방 설비가 갖춰진 빈 주방을 가져오는 것
FROM python:3.11-slim

# 2. 작업 디렉토리 설정
# 컨테이너 안에서 코드를 놓을 폴더
WORKDIR /app

# 3. 패키지 목록 먼저 복사 (캐싱 최적화)
# requirements.txt 가 변경되지 않으면 pip install 단계를 다시 실행하지 않음
COPY requirements.txt .
# 4. 패키지 설치
RUN pip install --no-cache-dir -r requirements.txt

# 5. 나머지 코드 복사
# .env 파일은 복사하지 않습니다 — docker run 시 환경변수로 주입
COPY . .

# 5-1. RAG 문서 생성
# rag_documents.json은 재생성 가능한 산출물이라 git에 없으므로(.gitignore),
# 컨테이너 빌드 시점에 jobs.csv에서 직접 만든다
RUN python data/preprocess.py

# 5-2. ChromaDB 웜업
# 임베딩 모델 다운로드(79MB)와 문서 적재를 빌드 시점에 끝내둔다.
# Render 무료 플랜은 슬립/재배포 때 디스크가 초기화되므로, 이걸 안 하면
# 깨어난 뒤 첫 요청마다 모델을 다시 받느라 1분 이상 걸린다
RUN python -c "from services.rag_service import get_or_create_collection; c = get_or_create_collection(); print('ChromaDB 준비 완료:', c.count(), '건')"

# 6. 포트 선언
# 컨테이너 내부에서 8000번 포트를 사용한다고 선언
EXPOSE 8000

# 7. 실행 명령
# docker run 시 자동으로 실행되는 명령어
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]