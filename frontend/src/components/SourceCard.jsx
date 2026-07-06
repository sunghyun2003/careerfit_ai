function SourceCard({ sources }) {
  if (!sources || sources.length === 0) return null;  // "no sources" 안내는 App 담당 (design-skill §3)

  return (
    <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
      <h2 className="text-lg font-semibold text-slate-700 mb-3">
        <span aria-hidden="true">📄 </span>참고한 공고 출처
      </h2>
      <div className="space-y-3">
        {sources.map((source, index) => (
          <div key={index} className="border-b border-slate-100 pb-3 last:border-0 last:pb-0">
            <div className="flex items-center justify-between gap-2">
              <p className="text-sm font-medium text-slate-700">{source.company} — {source.title}</p>
              {typeof source.distance === "number" && (
                <span className="text-xs text-slate-500 shrink-0">
                  {/* 관련도 = 코사인 유사도(1 - 거리/2)를 %로 표시 */}
                  관련도 {Math.max(0, Math.min(100, Math.round((1 - source.distance / 2) * 100)))}%
                </span>
              )}
            </div>
            {source.required_skills && (
              <p className="text-xs text-slate-500 mt-1">필수 스킬: {source.required_skills}</p>
            )}
            {source.matched_reason && (
              <p className="text-xs text-slate-500 mt-1">매칭 이유: {source.matched_reason}</p>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}

export default SourceCard;
