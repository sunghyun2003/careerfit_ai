# UI Test Check

## 확인 시점
frontend/ UI 컴포넌트를 수정한 후 확인한다.

## 상태 체크 (design-skill §3 UI 상태 5종)
1. empty: 첫 화면에 InputForm만 보이는가?
2. loading: 요청 중 버튼이 비활성화되고 로딩 표시가 보이는가?
3. error: 실패 시 빨간 배너가 뜨고, 원시 오류 메시지가 아닌 미리 정의된 한국어 문구인가?
4. success: ResultCard가 보이고, sources가 있으면 SourceCard도 함께 보이는가?
5. no sources: sources가 비면 "참고한 공고 데이터가 없습니다" 안내가 보이는가? (출처 없음을 숨기지 않는다)

## 입력 체크
6. 입력 필드에서 Enter 키로 제출되는가? (`<form>` + `type="submit"`)
7. 필수 필드가 비어 있으면 제출 버튼이 비활성화되는가?
8. label을 클릭하면 해당 input에 포커스가 가는가? (htmlFor/id 연결)
9. 각 입력에 maxLength가 걸려 있는가? (전공 50, 스킬 200, 직무 50)

## 표시 체크
10. 백엔드 응답에 실제로 없는 필드를 상상해서 그리지 않는가? (없는 필드는 구획 자체를 렌더하지 않는다)
11. 색이 design-skill §1 팔레트를 따르는가? (버튼 배경 blue-600 — blue-500 배경 금지, disabled는 slate-300 배경 + slate-500 글자)
12. Tab 키만으로 첫 입력부터 제출 버튼까지 이동 가능하고, 포커스 링이 보이는가?

## 확인 방법
- 백엔드: `backend/`에서 `.\venv\Scripts\python.exe -m uvicorn main:app --reload`
- 프론트: `frontend/`에서 `npm run dev` → http://localhost:5173
- 상태 5종 재현: 정상 요청(4), 백엔드 끄고 요청(3), 요청 직후 관찰(2)
