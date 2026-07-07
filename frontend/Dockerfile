# ─── 1단계: 빌드 — Node 컨테이너에서 Vite 정적 파일 생성
# 요리 비유: 재료 손질과 조리는 큰 주방(Node)에서 하고,
FROM node:22-alpine AS build
WORKDIR /app

# 의존성 먼저 설치 (package.json이 안 바뀌면 이 단계는 캐시 재사용)
COPY package*.json ./
RUN npm ci

# 소스 복사
COPY . .

# 백엔드 API 주소 주입
# - Render는 대시보드 환경변수를 build arg로 자동 전달하지만,
#   Dockerfile에 ARG 선언이 없으면 Docker가 그 값을 버린다 (선언 필수!)
# - Vite는 빌드 시점에 VITE_* 값을 번들에 굽는다 (런타임 주입 불가)
ARG VITE_API_BASE_URL
ENV VITE_API_BASE_URL=$VITE_API_BASE_URL
RUN npm run build

# ─── 2단계: 서빙 — 완성된 정적 파일만 작은 nginx 컨테이너로
# 손님상은 작은 서빙 카트(nginx)로 내보낸다. Node는 이미지에 포함되지 않는다.
FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Render 웹 서비스의 기본 PORT는 10000 — nginx.conf의 listen과 일치해야 한다
EXPOSE 10000
CMD ["nginx", "-g", "daemon off;"]
