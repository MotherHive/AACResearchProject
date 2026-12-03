"""Compare base and trained encoders by top-six keyword hit rate.

Run: python evaluate.py
"""

import json
from pathlib import Path

from sentence_transformers import SentenceTransformer
import torch


FOLDER = Path(__file__).resolve().parent
DATA = FOLDER / "data" / "finished"


def load_examples(path):
    examples = []
    with path.open(encoding="utf-8") as file:
        for line in file:
            examples.append(json.loads(line))
    return examples


def count_hits(examples, scores, topics):
    # Responsible for tallying the number of top 1, 2, 3 matches with the target topics
    hits = {1: 0, 2: 0, 3: 0}
    attempts = {1: 0, 2: 0, 3: 0}

    for example, similarities in zip(examples, scores, strict=True):
        for target in set(example["positive_topics"]):
            for character_count in range(1, 4):
                if len(target) < character_count:
                    continue
                prefix = target[:character_count]

                matching_indices = [
                    index for index, topic in enumerate(topics)
                    if topic.startswith(prefix)
                ]

                ranked_indices = sorted(
                    matching_indices,
                    key=lambda index: similarities[index],
                    reverse=True,
                )
                suggestions = [topics[index] for index in ranked_indices[:6]]

                attempts[character_count] += 1
                if target in suggestions:
                    hits[character_count] += 1

    return hits, attempts


def main():
    examples = load_examples(DATA / "validation_examples.jsonl")
    #{
    #   "context": "I would like to purchase some meat .\n"
    #       "What kind of meat would you like to get today ?",
    #   "positive_topics": ["pound", "ground", "beef"]
    #}

    contexts = [example["context"] for example in examples]


    # topics[2235] == "beef", topics[7788] == "ground", topics[12832] == "pound".
    with (DATA / "topics.json").open(encoding="utf-8") as file:
        topics = json.load(file)

    torch.set_num_threads(4)

    base_model = SentenceTransformer(
        str(FOLDER / "base_model"),
        device="cuda",
        local_files_only=True,
        model_kwargs={"dtype": torch.float32},
    )
    trained_model = SentenceTransformer(
        str(FOLDER / "primary_topics_model"),
        device="cuda",
        local_files_only=True,
        model_kwargs={"dtype": torch.float32},
    )

    for model in [base_model, trained_model]:
        name = "Base" if model is base_model else "Trained"

        model.max_seq_length = 384
        model.tokenizer.truncation_side = "right"

        # Convert to a readable form by the model
        topic_vectors = model.encode(topics, batch_size=128, normalize_embeddings=True, show_progress_bar=True)
        context_vectors = model.encode(contexts, batch_size=16, normalize_embeddings=True, show_progress_bar=True,)

        scores = context_vectors @ topic_vectors.T
        hits, attempts = count_hits(examples, scores, topics) # Pass the scores and examples for counting sucesses

        print(name)
        for character_count in range(1, 4):
            if attempts[character_count] > 0:
                percentage = hits[character_count] / attempts[character_count] * 100
                print(f"{character_count} characters: {percentage:.2f}%")
            else:
                print(f"{character_count} characters: N/A")

if __name__ == "__main__":
    main()
