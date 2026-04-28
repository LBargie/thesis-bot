import asyncio
import duckdb
import json

from uuid import uuid4
from http import HTTPStatus
from typing import AsyncIterator
from fastapi import FastAPI, Request
from fastapi.responses import Response, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware

from pydantic import ValidationError
from pydantic_ai import AgentRunResult
from pydantic_ai.ui import SSE_CONTENT_TYPE
from pydantic_ai.ui.ag_ui import AGUIAdapter
from ag_ui.core import (
    RunAgentInput,
    RunStartedEvent,
    RunFinishedEvent,
    TextMessageEndEvent,
    TextMessageStartEvent,
    TextMessageContentEvent,
    EventType,
)
from ag_ui.encoder import EventEncoder

from thesis_bot.agents import Deps
from thesis_bot.agents.thesis import agent as thesis_agent
from thesis_bot.agents.headers import Headers, agent as headers_agent


deps = Deps(chunks_db=duckdb.connect("./chunks/chunks.db"), n_headers=5)
    
_encoder = EventEncoder(accept=SSE_CONTENT_TYPE)


def message_event(message: str, id: str) -> str:
    event = TextMessageContentEvent(
        type=EventType.TEXT_MESSAGE_CONTENT, message_id=id, delta=message
    )
    return _encoder.encode(event)


def get_query_from_body(body: bytes) -> str:
    payload = json.loads(body)
    messages = payload.get("messages")
    if not messages:
        raise ValueError("No messages found in the request body.")
    last_message = messages[-1]
    content = last_message.get("content")
    if not content:
        raise ValueError("No content found in the last message.")
    return content if not isinstance(content, list) else content[-1]


async def call_headers_agent(
    query: str, thread_id: str, run_id: str
) -> AsyncIterator[str | AgentRunResult[Headers]]:
    msg_id = str(uuid4())
    yield _encoder.encode(
        RunStartedEvent(
            thread_id=thread_id,
            run_id=run_id,
        )
    )
    yield _encoder.encode(
        TextMessageStartEvent(
            type=EventType.TEXT_MESSAGE_START, message_id=msg_id
        )
    )
    yield message_event(
        "Okay, let me check which sections of the thesis are most relevant to your question...\n", msg_id
    )
    agent_task = asyncio.create_task(headers_agent.run(query, deps=deps))

    while not agent_task.done():
        yield message_event("\nStill checking...\n", msg_id)
        await asyncio.sleep(60)

    yield message_event("\nDone checking for relevant sections!\n", msg_id)
    yield _encoder.encode(TextMessageEndEvent(type=EventType.TEXT_MESSAGE_END, message_id=msg_id))
    yield _encoder.encode(RunFinishedEvent(thread_id=thread_id, run_id=run_id))

    yield await agent_task


async def call_thesis_agent(input: RunAgentInput) -> AsyncIterator[str]:
    adapter = AGUIAdapter(agent=thesis_agent, run_input=input, accept=SSE_CONTENT_TYPE)
    event_stream = adapter.run_stream(deps=deps)
    return adapter.encode_stream(event_stream)


app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/")
async def run_agent(request: Request) -> Response:
    raw_body = await request.body()
    try:
        run_input = AGUIAdapter.build_run_input(body=raw_body)
    except ValidationError as e:
        return Response(
            content=json.dumps(e.json()),
            media_type="application/json",
            status_code=HTTPStatus.UNPROCESSABLE_ENTITY,
        )

    async def stream():
        headers_out = None
        async for response in call_headers_agent(
            get_query_from_body(raw_body), run_input.thread_id, run_input.run_id
        ):
            if isinstance(response, AgentRunResult):
                headers_out = response.output.headings
            else:
                yield response

        if not headers_out:
            return

        placeholders = ",".join(["?" for _ in headers_out])
        deps.chunks_db.execute(
            f"CREATE OR REPLACE TABLE relevant_chunks AS SELECT * FROM chunks WHERE headings IN ({placeholders})",
            headers_out,
        )
        async for event in await call_thesis_agent(run_input):
            yield event

    return StreamingResponse(stream(), media_type=SSE_CONTENT_TYPE)
