from typing import List


def _load_pipeline():
    # Try text generation models that work well for simplification
    from transformers import pipeline
    model_candidates = [
        ("text2text-generation", "google/flan-t5-base"),  # Smaller, faster model
        ("text2text-generation", "t5-base"),
        ("text-generation", "microsoft/DialoGPT-medium"),  # Fallback to text generation
    ]
    last_error = None
    for task, model in model_candidates:
        try:
            return pipeline(task=task, model=model, max_length=512)
        except Exception as e:
            last_error = e
    raise RuntimeError(f"Failed to load any simplification model. Last error: {last_error}")


_PIPELINE = None


def get_pipeline():
    global _PIPELINE
    if _PIPELINE is None:
        _PIPELINE = _load_pipeline()
    return _PIPELINE


def simplify_clause(text: str, max_new_tokens: int = 128) -> str:
    pipe = get_pipeline()
    prompt = f"Simplify this legal text for a layperson: {text}"
    try:
        outputs = pipe(prompt, max_new_tokens=max_new_tokens, do_sample=False, temperature=0.1)
        if isinstance(outputs, list) and len(outputs) > 0:
            result = outputs[0].get("generated_text", "")
            # Clean up the output
            if result.startswith(prompt):
                result = result[len(prompt):].strip()
            return result or text
        return str(outputs) if outputs else text
    except Exception as e:
        # Minimal fallback: return the original text
        return text


def batch_simplify(clauses: List[str]) -> List[str]:
    return [simplify_clause(c) for c in clauses]
