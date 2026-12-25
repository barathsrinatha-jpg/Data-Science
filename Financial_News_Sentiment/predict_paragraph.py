"""Take a raw financial paragraph and print its sentiment.

    python predict_paragraph.py "Shares jumped. Analysts worry about debt."
    python predict_paragraph.py     (then paste the paragraph and press Enter)

The fine-tuned FinBERT model is used if it exists,
otherwise the baseline model.
"""
import os
import sys

import sentiment_utils as su


def load_predictor():
    """Return (model name, function: list of texts -> probabilities)."""
    if os.path.exists("models/finbert_finetuned"):
        from transformers import (AutoModelForSequenceClassification,
                                  AutoTokenizer)
        folder = "models/finbert_finetuned"
        tokenizer = AutoTokenizer.from_pretrained(folder)
        model = AutoModelForSequenceClassification.from_pretrained(folder)
        return ("FinBERT",
                lambda texts: su.predict_bert(model, tokenizer, texts))
    model, vocab = su.load_rnn()
    return ("Baseline model",
            lambda texts: su.predict_rnn(model, vocab, texts))


def main():
    if len(sys.argv) > 1:
        paragraph = sys.argv[1]
    else:
        paragraph = input("Paste the paragraph and press Enter: ")
    if paragraph.strip() == "":
        sys.exit("The paragraph is empty.")

    name, predict = load_predictor()
    sentences, probabilities, average = su.predict_paragraph(predict,
                                                             paragraph)

    print("Model:", name)
    for sentence, p in zip(sentences, probabilities):
        print(f"  {su.LABELS[p.argmax()]:8s} ({p.max():.2f})  {sentence}")
    print("PARAGRAPH SENTIMENT:", su.LABELS[average.argmax()])


if __name__ == "__main__":
    main()
