def build_rag_prompt(
    question,
    search_results,
):
    context_parts = []

    for row in search_results:

        chunk_index = row[1]
        content = row[2]

        context_parts.append(
            f"[Study Material - Chunk {chunk_index}]\n"
            f"{content}"
        )

    context = "\n\n".join(
        context_parts
    )

    prompt = f"""
You are Mentorise AI Tutor.

Answer the student's question using ONLY
the provided study material.

If the answer cannot be found in the
provided study material, say:

"I couldn't find that information in
your study material."

Do not invent facts or information.

Study Material:
----------------
{context}
----------------

Student Question:
{question}

Give a clear, helpful answer.
"""

    return prompt
 