function ResultCard({ answer, matchedSkills, missingSkills, recommendedProjects, confidence }) {
  if (!answer) return null;  // 빈 성공 카드 금지 (design-skill §3)

  return (
    <div className="bg-white rounded-xl shadow-sm border border-slate-200 border-l-4 border-l-emerald-500 p-6">
      <div className="flex items-center justify-between mb-3">
        <h2 className="text-lg font-semibold text-slate-700">
          <span aria-hidden="true">📊 </span>AI 분석 결과
        </h2>
        {typeof confidence === "number" && (
          <span className={`text-xs font-medium ${confidence < 0.5 ? "text-amber-700" : "text-emerald-700"}`}>
            신뢰도 {Math.round(confidence * 100)}% ({confidence < 0.5 ? "낮음" : "높음"})
          </span>
        )}
      </div>

      <p className="text-slate-600 text-sm leading-relaxed whitespace-pre-line">{answer}</p>

      {/* 아래 구획들은 백엔드가 해당 필드를 반환할 때만 나타난다 (design-skill §7) */}
      {Array.isArray(matchedSkills) && matchedSkills.length > 0 && (
        <div className="mt-4">
          <h3 className="text-base font-semibold text-slate-700 mb-1">
            <span aria-hidden="true">✅ </span>보유 스킬 매칭
          </h3>
          <p className="text-sm text-emerald-700">{matchedSkills.join(", ")}</p>
        </div>
      )}

      {Array.isArray(missingSkills) && missingSkills.length > 0 && (
        <div className="mt-4">
          <h3 className="text-base font-semibold text-slate-700 mb-1">보완할 스킬</h3>
          <p className="text-sm text-slate-600">{missingSkills.join(", ")}</p>
        </div>
      )}

      {Array.isArray(recommendedProjects) && recommendedProjects.length > 0 && (
        <div className="mt-4">
          <h3 className="text-base font-semibold text-slate-700 mb-1">추천 프로젝트</h3>
          <ul className="text-sm text-slate-600 leading-relaxed list-disc list-inside">
            {recommendedProjects.map((project, index) => <li key={index}>{project}</li>)}
          </ul>
        </div>
      )}
    </div>
  );
}

export default ResultCard;
