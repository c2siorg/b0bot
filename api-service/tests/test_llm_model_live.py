import os

import pytest


def _live_providers(model_id):
    from huggingface_hub import model_info

    info = model_info(model_id, expand=["inferenceProviderMapping"], token=False)
    mapping = info.inference_provider_mapping or []
    # list of InferenceProviderMapping in huggingface_hub 1.x; tolerate a dict too
    if isinstance(mapping, dict):
        return [p for p, m in mapping.items() if getattr(m, "status", None) == "live"]
    return [m.provider for m in mapping if m.status == "live"]


@pytest.mark.skipif(
    os.getenv("RUN_LLM_INTEGRATION") != "1",
    reason="set RUN_LLM_INTEGRATION=1 to live-check HF inference provider mappings",
)
def test_default_llm_models_have_a_live_inference_provider():
    from services import chat_llm, summarizer

    for model_id in {chat_llm.COHERE_MODEL, summarizer.COHERE_MODEL}:
        assert _live_providers(model_id), f"{model_id} has no live HF inference provider"
