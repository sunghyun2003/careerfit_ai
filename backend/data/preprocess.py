# 데이터 전처리 파이프라인
# 실행: backend/ 폴더에서 python data/preprocess.py

import pandas as pd
import sqlite3
import json
import os
from datetime import datetime

# ─── 1. 파일 경로 설정 
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
JOBS_CSV = os.path.join(BASE_DIR, "jobs.csv")
DB_PATH = os.path.join(BASE_DIR, "careerfit.db")
RAG_JSON = os.path.join(BASE_DIR, "rag_documents.json")

# ─── 2. CSV 읽기 
def load_data(filepath: str) -> pd.DataFrame:
    """
    CSV 파일을 읽어 DataFrame으로 반환합니다.
    인코딩 오류가 발생하면 cp949로 재시도합니다.
    """
    try:
        df = pd.read_csv(filepath, encoding="utf-8")
        print(f"✅ 파일 읽기 성공 (UTF-8): {filepath}")
    except UnicodeDecodeError:
        df = pd.read_csv(filepath, encoding="cp949")
        print(f"✅ 파일 읽기 성공 (CP949): {filepath}")
    print(f"   행 수: {len(df)}, 열 수: {len(df.columns)}")
    print(f"   컬럼: {df.columns.tolist()}")
    return df

# ─── 3. 결측치 확인
def check_missing(df: pd.DataFrame) -> pd.DataFrame:
    """
    각 컬럼의 결측치(빈값) 수와 비율을 확인합니다.
    요리 비유: 재료 중 빠진 것이 있는지 확인하는 단계입니다.
    """
    print("\n=== 결측치 확인 ===")
    missing = df.isnull().sum()
    missing_pct = (df.isnull().sum() / len(df) * 100).round(1)
    result = pd.DataFrame({
        "결측치 수": missing,
        "결측치 비율(%)": missing_pct
    })

    print(result[result["결측치 수"] > 0])  # 결측치 있는 컬럼만 출력
    if missing.sum() == 0:
        print("   ✅ 결측치 없음")
    else:
        print(f"   ⚠️  총 {missing.sum()}개 결측치 발견")
    return df

# ─── 4. 결측치 처리
def handle_missing(df: pd.DataFrame) -> pd.DataFrame:
    """
    결측치를 처리합니다.
    텍스트 컬럼: 빈 문자열로 채웁니다
    핵심 컬럼이 비어있는 행은 제거합니다
    """
    print("\n=== 결측치 처리 ===")
    before = len(df)

    df = df.dropna(subset=["title", "required_skills"])

    text_cols = ["preferred_skills", "description", "company", "job_type"]
    for col in text_cols:
        if col in df.columns:
            df[col] = df[col].fillna("")
    after = len(df)
    print(f" 처리 전: {before}행 → 처리 후: {after}행")
    print(f" 제거된 행: {before - after}행")
    return df

# ─── 5. 중복 제거
def remove_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    """
    중복 행을 확인하고 제거합니다.
    company + title 조합이 같으면 중복으로 판단합니다.
    """
    print("\n=== 중복 확인 ===")
    before = len(df)
    # company + title 기준으로 중복 확인
    duplicated = df.duplicated(subset=["company", "title"], keep=False)
    if duplicated.sum() > 0:
        print(f"   ⚠️  중복 발견: {duplicated.sum()}행")
        print(df[duplicated][["company", "title"]])
    else:
        print("   ✅ 중복 없음")
    # 첫 번째 행만 남기고 중복 제거
    df = df.drop_duplicates(subset=["company", "title"], keep="first")
    after = len(df)
    print(f"   제거 후: {after}행 (제거: {before - after}행)")
    return df

# ─── 6. 스킬 키워드 표준화
SKILL_NORMALIZATION = {
    "python": "Python",
    "sql": "SQL",
    "ai": "AI",
    "ml": "머신러닝",
    "machine learning": "머신러닝",
    "deep learning": "딥러닝",
    "r": "R",         # 대소문자 주의
    "js": "JavaScript",
    "javascript": "JavaScript",
    "tableau": "Tableau",
    "powerbi": "Power BI",
    "power bi": "Power BI",
}

# ─── 7. 스킬 키워드 표준화 함수
def normalize_skills(skills_str: str) -> str:
    """
    스킬 키워드 문자열을 표준화합니다.
    입력: "python, sql, Machine Learning"
    출력: "Python, SQL, 머신러닝"
    """
    if not isinstance(skills_str, str) or not skills_str.strip():
        return ""
    skills = [s.strip() for s in skills_str.split(",")]
    normalized = []
    for skill in skills:
        # 소문자로 변환해서 사전에서 찾기
        lower = skill.lower()
        # 사전에 있으면 표준화된 이름으로, 없으면 원래 값 유지
        normalized.append(SKILL_NORMALIZATION.get(lower, skill))
    return ", ".join(normalized)

# ─── 7-1. 마감일 정규화 함수
def normalize_deadline(raw) -> str:
    """
    마감일을 'YYYY-MM-DD'로 정규화합니다.
    입력: "2026-09-15" / "26.09.10" / NaN
    출력: "2026-09-15" / "2026-09-10" / "unknown"
    """
    # str() 변환 전에 결측을 먼저 검사해야 NaN이 "nan" 문자열로 새지 않습니다
    if pd.isna(raw) or not str(raw).strip():
        return "unknown"
    raw = str(raw).strip()
    for fmt in ("%Y-%m-%d", "%y.%m.%d"):
        try:
            return datetime.strptime(raw, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    return "unknown"

# ─── 7-2. 회사 유형 분류
COMPANY_TYPE_KEYWORDS = {
    "스타트업": "startup",
    "공기업": "public",
    "공사": "public",
    "공단": "public",
}
# 이름만으로 판단할 수 없는 회사는 여기에 정확 일치로 개별 지정
COMPANY_TYPE_OVERRIDES = {
    # 예: "금융서비스B": "enterprise",
}

def classify_company_type(company: str) -> str:
    """
    회사명으로 유형을 분류합니다: startup | enterprise | public | unknown
    확인할 수 없으면 unknown (틀린 확정 라벨보다 정직한 미상)
    """
    if not company:
        return "unknown"
    if company in COMPANY_TYPE_OVERRIDES:
        return COMPANY_TYPE_OVERRIDES[company]
    for keyword, ctype in COMPANY_TYPE_KEYWORDS.items():
        if keyword in company:
            return ctype
    return "unknown"

# ─── 8. 스킬 키워드 표준화 함수
def standardize_skills(df: pd.DataFrame) -> pd.DataFrame:
    """
    required_skills, preferred_skills 컬럼 전체에 표준화를 적용합니다.
    """
    print("\n=== 스킬 키워드 표준화 ===")
    for col in ["required_skills", "preferred_skills"]:
        if col in df.columns:
            df[col] = df[col].apply(normalize_skills)
    print(" ✅ 표준화 완료")
    # 표준화 결과 샘플 출력
    print("\n [표준화 전후 비교 샘플]")
    print(df[["title", "required_skills"]].head(3).to_string())
    return df

# ─── 9. SQLite 저장
def save_to_sqlite(df: pd.DataFrame, db_path: str) -> None:
    """
    전처리된 DataFrame을 SQLite 데이터베이스에 저장합니다.
    요리 비유:
    손질이 끝난 재료를 냉장고(SQLite)에 정리해서 넣는 단계입니다.
    """
    print(f"\n=== SQLite 저장 ===")
    conn = sqlite3.connect(db_path)
    # DataFrame을 SQL 테이블로 저장
    # if_exists="replace": 테이블이 이미 있으면 덮어씁니다
    df.to_sql("jobs", conn, if_exists="replace", index=False)
    # 저장 확인
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM jobs")
    count = cursor.fetchone()[0]
    print(f"   ✅ 저장 완료: jobs 테이블에 {count}행 저장됨")
    print(f"   파일 위치: {db_path}")
    conn.close()

# ─── 10. SQLite 조회
def query_sqlite(db_path: str) -> None:
    """
    SQLite에서 데이터를 조회해 저장 결과를 확인합니다.
    """
    print(f"\n=== SQLite 조회 테스트 ===")
    conn = sqlite3.connect(db_path)
    # 1. 전체 행 수
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM jobs")
    print(f"   전체 공고 수: {cursor.fetchone()[0]}개")
    # 2. 직무 분류별 개수
    print("\n   [직무 분류별 공고 수]")
    cursor.execute("""
        SELECT job_type, COUNT(*) as count
        FROM jobs
        GROUP BY job_type
        ORDER BY count DESC
    """)
    for row in cursor.fetchall():
        print(f"   - {row[0]}: {row[1]}개")
    # 3. Python 필수 스킬 공고만 조회
    print("\n   [Python이 필요한 공고]")
    cursor.execute("""
        SELECT company, title, required_skills
        FROM jobs
        WHERE required_skills LIKE '%Python%'
        LIMIT 3
    """)
    for row in cursor.fetchall():
        print(f"   - {row[0]} | {row[1]}")
        print(f"     스킬: {row[2]}")
    conn.close()

# ─── 11. RAG 문서 변환
def convert_to_rag_documents(df: pd.DataFrame) -> list:
    """
    DataFrame의 각 행을 RAG 검색에 적합한 자연어 문서로 변환합니다.
    요리 비유:
    냉장고의 재료 목록을 셰프가 바로 읽을 수 있는 레시피 카드로 변환합니다.
    """
    print("\n=== RAG 문서 변환 ===")
    documents = []
    for _, row in df.iterrows():
        # 자연어 문서 텍스트 생성
        doc_text = (
            f"{row.get('company', '')}에서 {row.get('title', '')}를 채용합니다. "
            f"필수 스킬은 {row.get('required_skills', '정보 없음')}입니다. "
            f"우대 스킬: {row.get('preferred_skills', '없음')}. "
            f"업무 내용: {row.get('description', '정보 없음')}"
        )
        # metadata: 검색 결과를 필터링하거나 출처를 표시할 때 사용합니다
        # first_saved_date(최초 저장일)는 여기가 아니라 ChromaDB 적재 단계에서
        # 기존 값을 승계하는 방식으로 넣습니다 — preprocess는 재실행마다 날짜가 갱신되므로
        deadline = normalize_deadline(row.get("deadline"))
        company = str(row.get("company", ""))
        metadata = {
            "id": str(row.get("id", "")),
            "company": company,
            "title": str(row.get("title", "")),
            "job_type": str(row.get("job_type", "")),
            "deadline": deadline,
            "source": "jobs.csv",
            "deadline_month": deadline[:7] if deadline != "unknown" else "unknown",
            "company_type": classify_company_type(company),
        }
        documents.append({
            "text": doc_text,
            "metadata": metadata,
            "doc_id": f"job_{row.get('id', '')}"  # ChromaDB의 고유 ID
        })
    print(f"   ✅ {len(documents)}개 문서 변환 완료")
    print("\n   [첫 번째 문서 미리보기]")
    print(f"   ID: {documents[0]['doc_id']}")
    print(f"   텍스트: {documents[0]['text'][:100]}...")
    print(f"   메타데이터: {documents[0]['metadata']}")
    return documents

# ─── 12. RAG 문서 저장
def save_rag_documents(documents: list, json_path: str) -> None:
    """
    RAG 문서를 JSON 파일로 저장합니다.
    ChromaDB에 저장하기 전 중간 저장 역할을 합니다.
    """
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(documents, f, ensure_ascii=False, indent=2)
    print(f"\n   ✅ RAG 문서 JSON 저장: {json_path}")

# ─── 실행 테스트(메인 블럭)
if __name__ == "__main__":
    # 1. 읽기
    df_jobs = load_data(JOBS_CSV)
    # 2. 결측치 확인
    df_jobs = check_missing(df_jobs)
    # 3. 결측치 처리
    df_jobs = handle_missing(df_jobs)
    # 4. 중복 제거
    df_jobs = remove_duplicates(df_jobs)
    # 5. 스킬 키워드 표준화
    df_jobs = standardize_skills(df_jobs)
    # 6. SQLite 저장
    save_to_sqlite(df_jobs, DB_PATH)
    # 7. SQLite 조회
    query_sqlite(DB_PATH)
    # 8. RAG 문서 변환
    rag_documents = convert_to_rag_documents(df_jobs)
    # 9. RAG 문서 저장
    save_rag_documents(rag_documents, RAG_JSON)
    print(f"\n✅ 전처리 완료: 최종 {len(df_jobs)}행")