import { useState } from "react";

function InputForm({ onSubmit, isLoading }) {
  const [major, setMajor] = useState("");
  const [skillsInput, setSkillsInput] = useState("");
  const [jobType, setJobType] = useState("");

  function handleSubmit(e) {
    e.preventDefault();  // form 기본 동작(페이지 새로고침) 방지
    const skills = skillsInput.split(",").map(s => s.trim()).filter(Boolean);
    onSubmit({ major, skills, jobType });
  }

  return (
    <form onSubmit={handleSubmit} className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
      <h2 className="text-lg font-semibold text-slate-700 mb-4">내 정보 입력</h2>
      <div className="space-y-4">
        <div>
          <label htmlFor="major" className="block text-sm font-medium text-slate-600 mb-1">전공</label>
          <input id="major" type="text" maxLength={50} value={major} onChange={e => setMajor(e.target.value)}
            placeholder="예: 통계학과"
            className="w-full border border-slate-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500" />
        </div>
        <div>
          <label htmlFor="skills" className="block text-sm font-medium text-slate-600 mb-1">보유 스킬 (쉼표 구분)</label>
          <input id="skills" type="text" maxLength={200} value={skillsInput} onChange={e => setSkillsInput(e.target.value)}
            placeholder="예: Python, SQL, R"
            className="w-full border border-slate-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500" />
        </div>
        <div>
          <label htmlFor="jobType" className="block text-sm font-medium text-slate-600 mb-1">관심 직무</label>
          <input id="jobType" type="text" maxLength={50} value={jobType} onChange={e => setJobType(e.target.value)}
            placeholder="예: 데이터 분석"
            className="w-full border border-slate-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500" />
        </div>
        <button type="submit"
          disabled={isLoading || !major || !skillsInput || !jobType}
          className="w-full bg-blue-600 hover:bg-blue-700 disabled:bg-slate-300 disabled:text-slate-500 text-white font-medium py-2 px-4 rounded-lg transition-colors text-sm">
          {isLoading ? "분석 중..." : "역량 분석 요청"}
        </button>
      </div>
    </form>
  );
}

export default InputForm;