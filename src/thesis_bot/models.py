from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.ollama import OllamaProvider


EMBED_MODEL_ID = "sentence-transformers/all-MiniLM-L6-v2"

ollama_model = OpenAIChatModel(
    model_name="qwen3:4b",
    provider=OllamaProvider(base_url="http://localhost:11434/v1"),
)
