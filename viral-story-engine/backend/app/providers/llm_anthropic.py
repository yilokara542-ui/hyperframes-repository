"""Claude über das offizielle Anthropic-SDK mit strukturierter Ausgabe."""
import logging

import anthropic
from pydantic import BaseModel, ValidationError

from ..config import get_settings
from ..errors import NotConfigured, ProviderError
from ..story.framework import SYSTEM
from .base import LLMProvider, LLMResult

log = logging.getLogger(__name__)
EFFORT = {"script": "high", "revise": "high"}  # sonst medium


class AnthropicLLM(LLMProvider):
    name = "anthropic"

    def __init__(self) -> None:
        s = get_settings()
        if not s.anthropic_api_key:
            raise NotConfigured("Claude ist noch nicht verbunden.", "Trage ANTHROPIC_API_KEY in die Datei .env ein und starte die Anwendung neu.")
        self.client = anthropic.Anthropic(api_key=s.anthropic_api_key, timeout=600)
        self.model = s.claude_model

    def generate(self, task: str, prompt: str, schema: type[BaseModel], context: dict) -> LLMResult:
        tokens_in = tokens_out = 0
        for attempt in range(2):  # eine Wiederholung, falls die Ausgabe nicht zum Schema passt
            msg = self._call(task, prompt, schema)
            u = msg.usage
            tokens_in += u.input_tokens + (u.cache_creation_input_tokens or 0) + (u.cache_read_input_tokens or 0)
            tokens_out += u.output_tokens
            if msg.stop_reason == "refusal":
                raise ProviderError("Claude hat diesen Inhalt abgelehnt.", "Formuliere die Idee weniger drastisch und versuche es erneut.")
            text = next((b.text for b in reversed(msg.content) if b.type == "text"), "")
            if msg.stop_reason == "end_turn" and text:
                try:
                    return LLMResult(schema.model_validate_json(text), tokens_in, tokens_out)
                except ValidationError as e:
                    log.warning("Claude-Ausgabe passt nicht zum Schema (%s, Versuch %d): %s", task, attempt + 1, e.error_count())
            else:
                log.warning("Claude ohne brauchbare Ausgabe (%s): %s", task, msg.stop_reason)
        raise ProviderError("Claude hat keine brauchbare Antwort geliefert.", "Bitte noch einmal versuchen.")

    def _call(self, task: str, prompt: str, schema: type[BaseModel]):
        try:
            with self.client.beta.messages.stream(
                model=self.model, max_tokens=32000, system=SYSTEM, messages=[{"role": "user", "content": prompt}],
                output_config={"effort": EFFORT.get(task, "medium"), "format": {"type": "json_schema", "schema": anthropic.transform_schema(schema)}},
                betas=["server-side-fallback-2026-07-01"], fallbacks="default",
            ) as stream:
                return stream.get_final_message()
        except anthropic.AuthenticationError as e:
            raise ProviderError("Der Claude-Schlüssel ist ungültig.", "Prüfe ANTHROPIC_API_KEY in der Datei .env.") from e
        except anthropic.PermissionDeniedError as e:
            raise ProviderError("Der Claude-Schlüssel hat keinen Zugriff auf dieses Modell.", f"Modell: {self.model}. Anderes Modell über CLAUDE_MODEL einstellen.") from e
        except anthropic.NotFoundError as e:
            raise ProviderError(f"Das Claude-Modell „{self.model}“ gibt es nicht.", "Prüfe CLAUDE_MODEL in der Datei .env.") from e
        except anthropic.RateLimitError as e:
            raise ProviderError("Claude ist gerade ausgelastet oder dein Limit ist erreicht.", "Warte eine Minute und versuche es erneut.") from e
        except anthropic.BadRequestError as e:
            raise ProviderError("Claude hat die Anfrage abgelehnt.", str(e.message)[:300]) from e
        except anthropic.APIStatusError as e:
            raise ProviderError("Claude meldet eine Störung.", f"Status {e.status_code}. Bitte später erneut versuchen.") from e
        except anthropic.APIConnectionError as e:
            raise ProviderError("Claude ist nicht erreichbar.", "Prüfe die Internetverbindung.") from e
