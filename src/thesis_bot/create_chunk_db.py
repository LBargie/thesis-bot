from docling_core.transforms.chunker.hybrid_chunker import HybridChunker
from docling_core.transforms.chunker.tokenizer.base import BaseTokenizer
from docling_core.transforms.chunker.tokenizer.huggingface import HuggingFaceTokenizer
from docling_core.types.doc.document import DoclingDocument
from transformers import AutoTokenizer

from fastembed import TextEmbedding
from usearch.index import Index
import numpy as np
from pydantic import ConfigDict, BaseModel, Field
from loguru import logger
import duckdb

from thesis_bot.models import EMBED_MODEL_ID

MAX_TOKENS = 500


class BaseChunk(BaseModel):
    text: str = Field(description="The text content of the chunk")
    headings: str = Field(description="The headings associated with the chunk")


class Chunk(BaseChunk):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    embeddings: np.ndarray = Field(description="The embedding vector for the chunk")


def load_index(path: str) -> Index:
    index = Index()
    index.load(path)
    return index


def create_chunk_db() -> duckdb.DuckDBPyConnection:
    conn = duckdb.connect("./chunks/chunks.db")
    conn.execute("""
                 CREATE SEQUENCE id_seq START 1;
                 CREATE TABLE chunks (
                    id INTEGER PRIMARY KEY DEFAULT nextval('id_seq'),
                    text TEXT,
                    headings TEXT,
                    embeddings FLOAT[]
            )""")
    return conn


def main():
    logger.info("Loading document from thesis.json...")
    doc = DoclingDocument.load_from_json("thesis.json")

    tokenizer: BaseTokenizer = HuggingFaceTokenizer(
        tokenizer=AutoTokenizer.from_pretrained(EMBED_MODEL_ID),
        max_tokens=MAX_TOKENS,
    )
    chunker = HybridChunker(tokenizer=tokenizer)

    chunk_iter = chunker.chunk(dl_doc=doc)

    raw_chunks = list(chunk_iter)

    embedder = TextEmbedding(model_name=EMBED_MODEL_ID)

    # Remove any chunks that have headers like "Abbreviations", "References", "Contents"
    headers = [
        "Abbreviations",
        "References",
        "Contents",
        "Acknowledgements",
        "Appendix",
    ]
    chunks = []
    for chunk in raw_chunks:
        header = chunk.meta.model_dump()["headings"][0]
        if header not in headers:
            raw_embeds: np.ndarray = next(iter(embedder.embed(chunk.text)))
            embeds = raw_embeds.astype(np.float32)
            chunks.append(Chunk(text=chunk.text, headings=header, embeddings=embeds))

    conn = create_chunk_db()
    logger.info(f"Inserting {len(chunks)} chunks into the database...")
    conn.executemany(
        """
        INSERT INTO chunks (text, headings, embeddings) VALUES (?, ?, ?)
    """,
        [
            (chunk.text, chunk.headings, chunk.embeddings.astype(np.float32))
            for chunk in chunks
        ],
    )


if __name__ == "__main__":
    main()
