# ChromaDB 적재 파이프라인
# 실행: backend/ 폴더에서 python data/load_chroma.py
# 순서: preprocess.py를 먼저 실행해 rag_documents.json을 만든 뒤 실행합니다

import json
import os
from datetime import datetime, timezone, timedelta

import chromadb

# ─── 1. 경로 설정
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RAG_JSON = os.path.join(BASE_DIR, "rag_documents.json")
CHROMA_DIR = os.path.join(os.path.dirname(BASE_DIR), "chroma_db")  # backend/chroma_db (.gitignore 등록됨)
COLLECTION_NAME = "jobs"

# 최초 저장일은 KST 기준으로 기록합니다.
# 서버가 UTC로 돌아도 날짜가 하루 어긋나지 않도록 고정 오프셋을 사용합니다
# (KST는 서머타임이 없어 +9 고정으로 충분하고, Windows에서 ZoneInfo의 tzdata 의존도 피할 수 있습니다)
KST = timezone(timedelta(hours=9))


# ─── 2. RAG 문서 읽기
def load_documents(json_path: str) -> list:
    """
    preprocess.py가 만든 rag_documents.json을 읽어 반환합니다.
    요리 비유: 셰프에게 전달할 레시피 카드 묶음을 꺼내는 단계입니다.
    """
    if not os.path.exists(json_path):
        raise FileNotFoundError(
            f"{json_path} 가 없습니다. 먼저 python data/preprocess.py 를 실행하세요."
        )
    with open(json_path, encoding="utf-8") as f:
        documents = json.load(f)
    print(f"✅ RAG 문서 읽기: {len(documents)}건 ({json_path})")
    return documents


# ─── 3. ChromaDB 컬렉션 연결
def get_collection():
    """
    로컬 ChromaDB에 연결하고 jobs 컬렉션을 가져옵니다(없으면 생성).
    PersistentClient는 CHROMA_DIR에 파일로 저장하므로 재시작해도 데이터가 유지됩니다.
    """
    client = chromadb.PersistentClient(path=CHROMA_DIR)
    collection = client.get_or_create_collection(COLLECTION_NAME)
    print(f"✅ ChromaDB 연결: '{COLLECTION_NAME}' 컬렉션 (기존 문서 {collection.count()}건)")
    return collection


# ─── 4. 최초 저장일(first_ingested_at) 결정 — read-before-write
def resolve_first_ingested_at(collection, documents: list) -> None:
    """
    각 문서의 first_ingested_at을 결정합니다.
    - 이미 저장된 문서: 기존 값을 그대로 승계 (최초 저장일 보존)
    - 처음 보는 문서: 오늘 날짜(KST)

    upsert는 metadata를 통째로 교체하기 때문에, 반드시 upsert 전에
    기존 문서를 먼저 조회해야 합니다. 순서가 바뀌면 최초 저장일이 유실됩니다.
    """
    doc_ids = [d["doc_id"] for d in documents]
    existing = collection.get(ids=doc_ids, include=["metadatas"])
    first_seen = {
        id_: meta.get("first_ingested_at")
        for id_, meta in zip(existing["ids"], existing["metadatas"])
    }

    today = datetime.now(KST).date().isoformat()
    carried, new = 0, 0
    for d in documents:
        prev = first_seen.get(d["doc_id"])
        if prev:  # 비어있지 않은 기존 값만 승계
            d["metadata"]["first_ingested_at"] = prev
            carried += 1
        else:
            d["metadata"]["first_ingested_at"] = today
            new += 1
    print(f"✅ 최초 저장일 결정: 기존 값 승계 {carried}건 / 신규(오늘 {today}) {new}건")


# ─── 5. upsert 적재
def upsert_documents(collection, documents: list) -> None:
    """
    문서를 ChromaDB에 적재합니다. add가 아닌 upsert를 쓰는 이유:
    재수집 시 같은 doc_id의 공고는 갱신되고, 새 공고만 추가되어야 하기 때문입니다.
    text의 임베딩 벡터는 이 단계에서 자동 생성됩니다(첫 실행 시 모델 다운로드).
    """
    collection.upsert(
        ids=[d["doc_id"] for d in documents],
        documents=[d["text"] for d in documents],
        metadatas=[d["metadata"] for d in documents],
    )
    print(f"✅ upsert 완료: 컬렉션 문서 수 {collection.count()}건")


# ─── 6. 적재 확인 (metadata 필터 + 유사도 검색 테스트)
def verify(collection) -> None:
    """
    적재 결과를 확인합니다.
    설계 요구사항이었던 '9월 마감 스타트업 공고' 필터를 실제로 실행해봅니다.
    """
    print("\n=== 적재 확인 ===")

    # 1. metadata 필터 단독 테스트 (where는 최상위 키 1개 제약 → 복합 조건은 $and)
    result = collection.get(
        where={"$and": [
            {"deadline_month": {"$eq": "2026-09"}},
            {"company_type": {"$eq": "startup"}},
        ]},
        include=["metadatas"],
    )
    print(f"   [9월 마감 스타트업] {len(result['ids'])}건")
    for meta in result["metadatas"]:
        print(f"   - {meta['company']} | {meta['title']} | 마감 {meta['deadline']} | 최초 저장 {meta['first_ingested_at']}")

    # 2. 유사도 검색 + 필터 결합 테스트 (3일차 검색 기능이 사용할 형태)
    query_result = collection.query(
        query_texts=["데이터 분석 신입 공고"],
        where={"company_type": {"$eq": "startup"}},
        n_results=2,
    )
    print(f"   [유사도 검색: '데이터 분석 신입 공고' + 스타트업 필터] {len(query_result['ids'][0])}건")
    for meta in query_result["metadatas"][0]:
        print(f"   - {meta['company']} | {meta['title']}")


# ─── 실행 (메인 블럭)
if __name__ == "__main__":
    # 1. 레시피 카드 읽기
    rag_documents = load_documents(RAG_JSON)
    # 2. ChromaDB 연결
    jobs_collection = get_collection()
    # 3. 최초 저장일 결정 (반드시 upsert보다 먼저!)
    resolve_first_ingested_at(jobs_collection, rag_documents)
    # 4. 적재
    upsert_documents(jobs_collection, rag_documents)
    # 5. 확인
    verify(jobs_collection)
    print("\n✅ ChromaDB 적재 완료")
