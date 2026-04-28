from loguru import logger
from pydantic import BaseModel, Field
from pydantic_ai import Agent, RunContext, PromptedOutput
from thesis_bot.agents import Deps
from thesis_bot.models import ollama_model


PROMPT = """
You are assisting with retrieving relevant sections from a PhD thesis.

A user has asked a question about the thesis. Your task is to identify which section headings are most likely to contain the information needed to answer the question.

Here are descriptions of the chapters to help answer the question:
- Chapter 1: Introduction:
The introduction provides an overview of the main research topics, key concepts, and motivation for the work. It may contain some background information but is generally more high-level.
Sub-chapters are formatted like 1.x, 1.x.x, 1.x.x.x etc.
- Chapter 2: Aims:
This section outlines the specific research questions and objectives of the thesis. It may be brief and is often closely linked to the introduction.
- Chapters 3-6: Results and Discussion:
These chapters contain the core experimental work, results, and interpretation. They are often divided into sub-sections based on different experiments, themes, or topics. 
Sub-sections for chapters 3-6 are formatted like 3.x, 4.x, 5.x etc.
- Chapter 7: Conclusion:
The conclusion summarises the main findings and their implications. It may also discuss limitations and future directions.
- Chapter 8: Experimental:
This section contains detailed descriptions of the experimental procedures, materials, and methods used in the research. 
Sub-sections for chapter 8 are formatted like 8.x, 8.x.x etc.

Guidelines:
- Prefer headings that directly match the concepts in the question.
- Prefer specific subsections over broad chapters when appropriate.
- If the question concerns experimental details, prioritise experimental or methodology sections.
- If the question concerns interpretation or meaning, prioritise results or discussion sections.
- Return the headings in order of relevance, with the most relevant heading first.

"""


class Headers(BaseModel):
    headings: list[str] = Field(
        description="A list of section headings from the thesis that are most relevant to the user's question."
    )


agent = Agent(
    model=ollama_model,
    deps_type=Deps,
    output_type=PromptedOutput(Headers),
    instructions=PROMPT,
)


@agent.instructions
async def load_headers(ctx: RunContext[Deps]) -> str:
    logger.info("Loading headers from chunk database...")
    result = ctx.deps.chunks_db.execute(
        "SELECT DISTINCT(headings) FROM chunks"
    ).fetchall()

    logger.info("Loaded {} unique headings.".format(len(result)))

    headers = """

    Select no more than {} of the most relevant headings from the list below.

    headings:
    {}
    """

    return headers.format(ctx.deps.n_headers, "\n".join([row[0] for row in result]))
