import os

from dotenv import load_dotenv
from google import genai


load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise RuntimeError(
        "GEMINI_API_KEY was not found in your .env file."
    )


client = genai.Client(
    api_key=api_key
)


result = client.models.embed_content(
    model="gemini-embedding-001",
    contents="Newton's second law explains how force, mass, and acceleration are related.",
    config={
        "output_dimensionality": 768,
    },
)


embedding = result.embeddings[0].values

print("Embedding generated successfully.")
print("Dimensions:", len(embedding))
print("First 5 values:", embedding[:5])

from utils.chunking import chunk_text


sample_text = """
Newton's first law states that an object remains at rest or in uniform motion
unless acted upon by an external force.

Newton's second law describes the relationship between force, mass, and
acceleration.

Newton's third law states that for every action there is an equal and opposite
reaction.
"""


chunks = chunk_text(
    sample_text,
    chunk_size=300,
    overlap_sentences=1,
)


print("\nChunks generated:", len(chunks))

for index, chunk in enumerate(chunks):
    print(f"\n--- Chunk {index} ---")
    print(chunk)