#### Thesis Bot

I wanted to experiment with my PhD thesis and create a chatbot-like interface for interacting with it via an AI agent.

I also wanted to see if I could get this working locally on my modest 8 GB MacBook Air. To the end, this was built using [Ollama](https://ollama.com). I'm using [qwen3](https://ollama.com/library/qwen3).

There are two main agents:

1. The headers agent:
This agent takes the query and determines which headers best fit the query. The returned headers are then used to pre-filter the database for the next agent to improve RAG of the thesis chunks.

2. The thesis agent:
This agent takes the query, retrieves the best chunks of the thesis from the database and returns the reponse.

For certain queries, I found that without narrowing down the headers, the thesis agent tended to retrieve chunks that didn't quite answer the question correctly. 

## Set-Up
This project is powered by [Pixi](https://pixi.prefix.dev/latest/) - a Python package manager.

Anyone could modify the code to their own thesis if they wish. To prepare your thesis:

1. Run the `parse_doc.py` script to parse your thesis into a Docling document.
2. Run the `create_chunk_db.py` script to convert the Docling document into a database of chunks. The database contains, for each row, an ID, header, text and an embedding.

To run the app:

```
pixi run start-ollama

pixi run start-api

pixi run start-app
```

