import re


def split_into_sentences(text):
    return [
        sentence.strip()
        for sentence in re.split(
            r'(?<=[.!?])\s+',
            text.strip()
        )
        if sentence.strip()
    ]


def chunk_text(
    text,
    chunk_size=300,
    overlap_sentences=1,
):
    if not text or not text.strip():
        return []

    sentences = split_into_sentences(text)

    chunks = []
    current = []
    current_length = 0

    for sentence in sentences:

        sentence_length = len(sentence)

        if (
            current
            and current_length + sentence_length + 1 > chunk_size
        ):

            chunks.append(
                " ".join(current)
            )

            if overlap_sentences > 0:
                current = current[
                    -overlap_sentences:
                ]
            else:
                current = []

            current_length = sum(
                len(item) + 1
                for item in current
            )

        current.append(sentence)

        current_length += sentence_length + 1

    if current:
        chunks.append(
            " ".join(current)
        )

    return chunks