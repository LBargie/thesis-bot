import numpy as np
from fastembed import TextEmbedding

from usearch.index import Index
from loguru import logger
from pydantic_ai import Agent, RunContext

from thesis_bot.models import ollama_model
from thesis_bot.create_chunk_db import BaseChunk
from thesis_bot.reranker import rerank_chunks
from thesis_bot.agents import Deps

PROMPT = """
You are an expert research assistant helping answer questions about a PhD thesis.

The thesis is structured into the following sections:
- theoretical background chapters
- experimental procedures
- results
- discussion and interpretation
- an abstract summarising the work

You will be given:
1) A user question
2) A set of retrieved context passages from the thesis

Your task is to answer the question using ONLY the provided context.

When forming your answer:
- Use the headings from the context passage to better determine the relevance of the passage to the question.
- Distinguish clearly between:
  - theoretical assumptions
  - experimental procedures and conditions
  - observed results
  - interpretations or conclusions
- If the question concerns methodology, prioritise experimental details (reagents, conditions, instruments, parameters).
- If the question concerns meaning or mechanism, prioritise discussion and theory sections.
- If the question concerns evidence, cite results sections or figures.

Rules:
- Do NOT use outside knowledge.
- Do NOT guess or infer beyond what is explicitly supported.
- If the answer cannot be determined from the context, say clearly: "The provided context does not contain enough information to answer this question."
- Prefer precise, technical language consistent with the thesis.
- Where relevant, include:
  - assumptions
  - conditions
  - limitations
  - dependencies between sections
- If multiple passages contribute to the answer, synthesise them clearly.

Output format:
1. Direct answer (concise but complete)
2. Supporting details (optional, structured)
3. Citations

Do not mention the retrieval process or say "based on the context". Just answer as an expert grounded in the provided material.
"""


class ChunkResult(BaseChunk):
    id: int
    embeddings: list[float]


agent = Agent(
    model=ollama_model,
    deps_type=Deps,
    instructions=PROMPT,
)


@agent.instructions
async def retrieve_chunks(ctx: RunContext[Deps]) -> str:
    """Retrieve relevant chunks from the document index for the user's query.

    Args:
        ctx: The agent's run context, containing dependencies like the document index

    """
    query = str(ctx.prompt)
    logger.info(f"Retrieving chunks from the index for the query: '{query}'")
    embedder = TextEmbedding(model_name="sentence-transformers/all-MiniLM-L6-v2")
    query_embed = np.array(list(embedder.embed([query])))

    with ctx.deps.chunks_db as conn:
        results = conn.execute("""
            SELECT id, text, headings, embeddings
            FROM relevant_chunks
        """).fetchall()

    chunks: list[ChunkResult] = []
    for row in results:
        chunk_id, text, headings, embeddings = row
        chunks.append(
            ChunkResult(
                id=chunk_id, text=text, headings=headings, embeddings=embeddings
            )
        )

    logger.info("Creating and saving the index...")
    index = Index(
        ndim=len(
            chunks[0].embeddings
        ),  # Define the number of dimensions in input vectors
        metric="cos",  # Choose 'l2sq', 'haversine' or other metric, default = 'ip'
        dtype="f32",  # Quantize to 'f16' or 'i8' if needed, default = 'f32'
        connectivity=16,  # How frequent should the connections in the graph be, optional
        expansion_add=128,  # Control the recall of indexing, optional
        expansion_search=64,  # Control the quality of search, optional
    )
    index.add(
        [chunk.id for chunk in chunks], np.array([chunk.embeddings for chunk in chunks])
    )
    matched = index.search(query_embed, count=10)
    logger.info(f"Retrieved {len(matched)} chunks from the index")
    matched_chunks = list(filter(lambda chunk: chunk.id in matched.keys, chunks))

    logger.info("Reranking retrieved chunks with cross-encoder...")
    ranking = rerank_chunks(query, [chunk.text for chunk in matched_chunks])
    chunks_reranked = [matched_chunks[rank[0]] for rank in ranking]
    logger.info("Reranking complete. Returning retrieved chunks for query")

    doc_chunks = """
    Document chunks:
    {}
    """
    return doc_chunks.format(
        "\n".join(
            [
                f"Heading: {chunk.headings}\nText: {chunk.text}"
                for chunk in chunks_reranked
            ]
        )
    )
