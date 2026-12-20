import json
from pathlib import Path

from rag.pipeline import RAGPipeline


BASE_DIR = Path(__file__).resolve().parent.parent
QUESTIONS_PATH = BASE_DIR / "golden_questions.txt"
RESULTS_PATH = BASE_DIR / "logs" / "evaluation.jsonl"


def main():
    pipeline = RAGPipeline()

    questions = QUESTIONS_PATH.read_text(
        encoding="utf-8"
    ).splitlines()

    results = []

    for line in questions:
        if not line.strip():
            continue

        question, expected, keywords = line.split("|")
        keywords = keywords.lower().split(",")

        try:
            answer = pipeline.ask(question)
            normalized = answer.lower()

            answered = (
                bool(answer.strip())
                and "я не знаю" not in normalized
            )

            completeness = sum(
                keyword.strip() in normalized
                for keyword in keywords
            ) / len(keywords)

            if expected == "known":
                correct = answered and completeness == 1
            else:
                correct = "я не знаю" in normalized

            error = None

        except Exception as exc:
            answer = ""
            answered = False
            completeness = 0
            correct = False
            error = str(exc)

        result = {
            "question": question,
            "expected": expected,
            "answer": answer,
            "answered": answered,
            "completeness": completeness,
            "correct": correct,
            "error": error
        }

        results.append(result)

        status = "PASS" if correct else "FAIL"

        print(f"[{status}] {question}")
        print(f"Answer: {answer}\n")

    with RESULTS_PATH.open("w", encoding="utf-8") as file:
        for result in results:
            file.write(
                json.dumps(result, ensure_ascii=False) + "\n"
            )

    total = len(results)
    passed = sum(result["correct"] for result in results)

    print("--- Evaluation results ---")
    print(f"Total: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {total - passed}")
    print(f"Accuracy: {passed / total:.2%}")
    print(f"Results: {RESULTS_PATH}")


if __name__ == "__main__":
    main()