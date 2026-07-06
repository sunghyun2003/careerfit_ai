import { useState } from "react";
import InputForm from "./components/InputForm";
import ResultCard from "./components/ResultCard";
import SourceCard from "./components/SourceCard";

const API_BASE = import.meta.env.VITE_API_BASE ?? "http://localhost:8000";
// ⚠️ API Key는 절대 여기에 넣지 않습니다 (VITE_ 환경변수도 번들에 공개되므로 주소만)

function App() {
  const [result, setResult] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  async function handleAnalyze(formData) {
    setIsLoading(true);
    setError(null);
    setResult(null);

    try {
      const response = await fetch(`${API_BASE}/analyze`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          major: formData.major,
          skills: formData.skills,
          job_type: formData.jobType,
        }),
      });

      if (!response.ok) {
        console.error(`HTTP ${response.status}`);
        setError(`서버 오류가 발생했습니다. (코드: ${response.status})`);
        return;
      }
      const data = await response.json();

      // 백엔드는 실패 시에도 HTTP 200으로 "[오류]..." answer를 보낼 수 있다 (design-skill §3)
      if (typeof data.answer === "string" && data.answer.startsWith("[API 한도 초과]")) {
        console.error(data.answer);
        setError("AI 사용량 한도에 도달했어요. 잠시 후 다시 시도해주세요.");
      } else if (typeof data.answer === "string" && data.answer.startsWith("[오류]")) {
        console.error(data.answer);
        setError("분석에 실패했습니다. 잠시 후 다시 시도해주세요.");
      } else {
        setResult(data);
      }

    } catch (err) {
      console.error(err);  // 원시 메시지는 콘솔로만 (design-skill §5)
      if (err instanceof TypeError) {
        setError("서버에 연결할 수 없습니다. 백엔드 서버가 실행 중인지 확인해주세요.");
      } else {
        setError("분석에 실패했습니다. 잠시 후 다시 시도해주세요.");
      }
    } finally {
      setIsLoading(false);
    }
  }

  return (
    <div className="min-h-screen bg-slate-50 py-10 px-4">
      <div className="max-w-2xl mx-auto">
        <h1 className="text-2xl font-bold text-slate-800 mb-2">CareerFit AI</h1>
        <p className="text-slate-500 text-sm mb-8">취업·공모전 데이터 기반 맞춤형 AI 포트폴리오 코치</p>

        <InputForm onSubmit={handleAnalyze} isLoading={isLoading} />

        {error && (
          <div role="alert" className="mt-4 p-4 bg-red-50 border border-red-200 rounded-lg text-red-700 text-sm">{error}</div>
        )}

        {isLoading && (
          <div role="status" className="mt-8 text-center text-slate-500">분석 중입니다... 최대 30초 정도 걸릴 수 있어요.</div>
        )}

        {result && (
          <div className="mt-8 space-y-4">
            <ResultCard
              answer={result.answer}
              matchedSkills={result.matched_skills}
              missingSkills={result.missing_skills}
              recommendedProjects={result.recommended_projects}
              confidence={result.confidence}
            />
            {result.sources && result.sources.length > 0 ? (
              <SourceCard sources={result.sources} />
            ) : (
              <div className="bg-slate-50 rounded-xl border border-slate-200 p-4 text-sm text-slate-500">
                참고한 공고 데이터가 없습니다.
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

export default App;


