// 공통 API 설정
// 모든 백엔드 호출(/health, /jobs, /analyze)은 이 주소를 기준으로 한다.
// - 로컬 개발: 환경변수가 없으면 http://localhost:8000 을 사용
// - Render 배포: VITE_API_BASE_URL 환경변수로 백엔드 URL을 주입 (빌드 시점에 결정됨)
// - 끝의 슬래시는 제거해 `${API_BASE_URL}/analyze` 형태의 조합이 항상 안전하게 한다
// ⚠️ API Key는 절대 여기(프론트엔드)에 넣지 않는다 — VITE_ 변수는 번들에 공개된다
export const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || "http://localhost:8000").replace(/\/$/, "");
