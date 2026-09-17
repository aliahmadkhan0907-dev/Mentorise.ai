from unittest.mock import MagicMock, patch

from google import genai

from utils.chunking import chunk_text


EMBEDDING_DIMENSIONS = 768


def _make_fake_embed_response(dimensions: int = EMBEDDING_DIMENSIONS):
    """Build a fake google.genai embed_content() response shaped like the
    real SDK's response object, so no test ever needs to reach the network.
    """

    fake_embedding = MagicMock()
    fake_embedding.values = [round(0.01 * i, 4) for i in range(dimensions)]

    fake_result = MagicMock()
    fake_result.embeddings = [fake_embedding]

    return fake_result


@patch("google.genai.Client")
def test_embed_content_returns_expected_dimensions(mock_client_cls, monkeypatch):
    """embed_content() should return a vector with the requested
    dimensionality and the values we asked for.

    google.genai.Client is replaced with a mock, so this test never
    contacts the real Gemini API and never consumes quota.
    """

    monkeypatch.setenv("GEMINI_API_KEY", "test-key-not-real")

    mock_client_instance = MagicMock()
    mock_client_instance.models.embed_content.return_value = (
        _make_fake_embed_response()
    )
    mock_client_cls.return_value = mock_client_instance

    client = genai.Client(api_key="test-key-not-real")

    result = client.models.embed_content(
        model="gemini-embedding-001",
        contents=(
            "Newton's second law explains how force, mass, and "
            "acceleration are related."
        ),
        config={"output_dimensionality": EMBEDDING_DIMENSIONS},
    )

    embedding = result.embeddings[0].values

    assert len(embedding) == EMBEDDING_DIMENSIONS
    assert embedding[:5] == [0.0, 0.01, 0.02, 0.03, 0.04]

    mock_client_instance.models.embed_content.assert_called_once_with(
        model="gemini-embedding-001",
        contents=(
            "Newton's second law explains how force, mass, and "
            "acceleration are related."
        ),
        config={"output_dimensionality": EMBEDDING_DIMENSIONS},
    )


def test_chunk_text_produces_usable_chunks():
    """chunk_text() is pure local logic (no external API), so it's tested
    directly against real sample text.
    """

    sample_text = """
    Newton's first law states that an object remains at rest or in uniform
    motion unless acted upon by an external force.

    Newton's second law describes the relationship between force, mass,
    and acceleration.

    Newton's third law states that for every action there is an equal and
    opposite reaction.
    """

    chunks = chunk_text(
        sample_text,
        chunk_size=300,
        overlap_sentences=1,
    )

    assert isinstance(chunks, list)
    assert len(chunks) >= 1
    assert all(isinstance(chunk, str) and chunk.strip() for chunk in chunks)