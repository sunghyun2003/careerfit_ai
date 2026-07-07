import os
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import health, jobs, analyze

load_dotenv()  # .env의 FRONTEND_ORIGINS 등을 읽기 위해 (이미 로드됐어도 무해)
# FastAPI 앱 객체 생성
# title과 version은 /docs 페이지에 표시된다
app = FastAPI(
title="CareerFit AI",
description="취업·공모전 데이터 기반 맞춤형 AI 포트폴리오 코치",
version="0.1.0"
)
# CORS 설정: 허용할 프론트엔드 주소(origin) 목록
# FRONTEND_ORIGINS 환경변수(쉼표 구분)가 있으면 그 값을 쓰고,
# 없으면 로컬 개발 기본값을 쓴다. allow_origins=["*"]는 쓰지 않는다.
# 요리 비유: 다른 건물(프론트엔드)에서 오는 배달 요청을 허용하는 설정
DEFAULT_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]
_env_origins = os.getenv("FRONTEND_ORIGINS", "")
ALLOW_ORIGINS = [o.strip() for o in _env_origins.split(",") if o.strip()] or DEFAULT_ORIGINS

app.add_middleware(
CORSMiddleware,
allow_origins=ALLOW_ORIGINS,
allow_credentials=True,
allow_methods=["*"],
allow_headers=["*"],
)

# 라우터 등록
app.include_router(health.router)
app.include_router(jobs.router)
app.include_router(analyze.router)

# 라우터 등록은 실습 4·5·6에서 추가한다
@app.get("/")
def root():
    return {"message": "CareerFit AI 서버가 실행 중입니다."}