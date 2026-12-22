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


TEST_DIR = os.path.dirname(__file__)


@pytest.mark.skipif(
    os.getenv("RUN_LLM_INTEGRATION") != "1",
    reason="set RUN_LLM_INTEGRATION=1 to live-check HF inference provider mappings",
)
def test_default_metadata_llm_model_has_a_live_inference_provider():
    import sys

    ingestion_dir = os.path.abspath(os.path.join(TEST_DIR, ".."))
    if ingestion_dir not in sys.path:
        sys.path.insert(0, ingestion_dir)
    import config

    live = _live_providers(config.METADATA_LLM_MODEL)
    assert live, f"{config.METADATA_LLM_MODEL} has no live HF inference provider"
    # the router call pins "model:provider" unless the provider is empty/auto
    provider = (config.METADATA_LLM_PROVIDER or "").strip().lower()
    if provider and provider != "auto":
        assert provider in live, (
            f"{config.METADATA_LLM_MODEL} is not live on provider {provider!r} (live: {live})"
        )
