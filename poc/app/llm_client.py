"""
LLM Client abstraction layer (ADR-002, Fix #13).
-------------------------------------------------
Thin wrapper around OpenAI today; swappable via config for future providers.

Usage:
    from llm_client import LLMClient
    llm = LLMClient(oai_client)       # reuse existing OpenAI client
    text = llm.chat(messages, model=config.CHAT_MODEL_FAST)
    vecs = llm.embed(["query text"])
"""

import sys
from openai import OpenAI
import config


class LLMClient:
    """
    Provider-agnostic LLM wrapper.
    All LLM calls in the POC should go through this class so that
    swapping backends (e.g. Azure OpenAI, LiteLLM, local Ollama) only
    requires changes here, not across every module.
    """

    def __init__(self, oai: OpenAI | None = None):
        self._oai = oai or OpenAI(api_key=config.OPENAI_API_KEY)

    # ------------------------------------------------------------------
    # Chat completions
    # ------------------------------------------------------------------

    def chat(
        self,
        messages: list[dict],
        model: str | None = None,
        temperature: float = 0,
        max_tokens: int = 1024,
        response_format: dict | None = None,
    ) -> str:
        """
        Returns the assistant message content as a plain string.
        Logs a warning if the response was truncated (finish_reason=length).
        """
        kwargs: dict = dict(
            model=model or config.CHAT_MODEL_FAST,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        if response_format:
            kwargs["response_format"] = response_format

        resp = self._oai.chat.completions.create(**kwargs)
        choice = resp.choices[0]

        if choice.finish_reason == "length":
            print(
                f"[llm] WARNING: response truncated (finish_reason=length, model={kwargs['model']})",
                file=sys.stderr,
            )

        return choice.message.content or ""

    # ------------------------------------------------------------------
    # Embeddings
    # ------------------------------------------------------------------

    def embed(self, texts: list[str], model: str | None = None) -> list[list[float]]:
        """Embed a batch of texts, returns list of float vectors."""
        resp = self._oai.embeddings.create(
            model=model or config.EMBEDDING_MODEL,
            input=texts,
        )
        return [item.embedding for item in resp.data]
