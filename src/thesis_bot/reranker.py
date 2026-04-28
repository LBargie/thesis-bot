from fastembed.rerank.cross_encoder import TextCrossEncoder


RERANK_MODEL = 'jinaai/jina-reranker-v2-base-multilingual'

def rerank_chunks(query: str, chunks: list[str]) -> list[tuple[int, float]]:
    reranker = TextCrossEncoder(model_name=RERANK_MODEL)

    new_scores = list(
        reranker.rerank(query, chunks)
    )  # returns scores between query and each document

    ranking = [(i, score) for i, score in enumerate(new_scores)]  # saving document indices
    ranking.sort(key=lambda x: x[1], reverse=True)  # sorting them in order of relevance defined by reranker
    return ranking