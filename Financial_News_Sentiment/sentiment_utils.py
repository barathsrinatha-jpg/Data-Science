"""Functions used by the notebook, the Streamlit app and the paragraph script.

1. data loading          load_data
2. preprocessing         clean_text, tokenize, build_vocab, encode_texts
3. the baseline model    SentimentRNN (Simple RNN, LSTM or GRU)
4. inference             predict_rnn, predict_bert, load_rnn, predict_paragraph
"""
import re

import numpy as np
import torch
import torch.nn as nn
from datasets import load_dataset

LABELS = ["Bearish", "Bullish", "Neutral"]   # label 0, 1 and 2 of the dataset
MAX_LEN = 40                                  # the longest tweet has 32 words


# ----------------------------------------------------------- 1. data loading
def load_data():
    """Return the official train and validation splits as two tables."""
    dataset = load_dataset("zeroshot/twitter-financial-news-sentiment")
    return dataset["train"].to_pandas(), dataset["validation"].to_pandas()


# ----------------------------------------------------------- 2. preprocessing
def clean_text(text):
    """Remove urls, @mentions and extra spaces.

    Tickers ($aapl) and numbers are kept.
    """
    text = text.lower()
    text = re.sub(r"http\S+", " ", text)      # urls
    text = re.sub(r"@\w+", " ", text)         # mentions
    text = re.sub(r"\s+", " ", text)          # extra spaces
    return text.strip()


def tokenize(text):
    """Split a text into words. Tickers like $aapl stay as one word."""
    return re.findall(r"\$?\w+|[%!?]", text)


def build_vocab(texts, min_freq=2):
    """Give a number to every word that appears at least min_freq times.

    Use the TRAIN texts only, so nothing leaks from the validation data.
    0 is used for padding and 1 for unknown words.
    """
    counts = {}
    for text in texts:
        for word in tokenize(clean_text(text)):
            counts[word] = counts.get(word, 0) + 1
    vocab = {"<pad>": 0, "<unk>": 1}
    for word, count in counts.items():
        if count >= min_freq:
            vocab[word] = len(vocab)
    return vocab


def encode_texts(texts, vocab):
    """Turn texts into a tensor of word numbers, all of the same length.

    Short texts are filled with zeros at the START, so the last position is
    always the last word of the tweet.
    """
    rows = []
    for text in texts:
        words = tokenize(clean_text(text))
        ids = [vocab.get(word, 1) for word in words][:MAX_LEN]
        rows.append([0] * (MAX_LEN - len(ids)) + ids)
    return torch.tensor(rows)


# ----------------------------------------------------------- 3. baseline model
class SentimentRNN(nn.Module):
    """Embedding -> RNN / LSTM / GRU -> dropout -> 3 output scores."""

    def __init__(self, vocab_size, layer="lstm", embed_dim=100,
                 hidden_size=128):
        super().__init__()
        # word number -> vector
        self.embedding = nn.Embedding(vocab_size, embed_dim, padding_idx=0)
        layers = {"rnn": nn.RNN, "lstm": nn.LSTM, "gru": nn.GRU}
        # reads the words one by one
        self.rnn = layers[layer](embed_dim, hidden_size, batch_first=True)
        self.dropout = nn.Dropout(0.4)              # against overfitting
        self.output = nn.Linear(hidden_size, 3)     # 3 classes

    def forward(self, x):
        vectors = self.embedding(x)
        all_steps, _ = self.rnn(vectors)
        # the summary after reading the last word
        last_step = all_steps[:, -1, :]
        return self.output(self.dropout(last_step))


# ----------------------------------------------------------- 4. inference
def predict_rnn(model, vocab, texts):
    """Probabilities of Bearish, Bullish and Neutral for every text."""
    device = next(model.parameters()).device
    model.eval()
    with torch.no_grad():
        logits = model(encode_texts(texts, vocab).to(device))
    return torch.softmax(logits, dim=1).cpu().numpy()


def predict_bert(model, tokenizer, texts):
    """The same as predict_rnn, for a fine-tuned BERT / FinBERT model."""
    device = next(model.parameters()).device
    model.eval()
    probabilities = []
    for start in range(0, len(texts), 64):          # 64 texts at a time
        batch = [clean_text(t) for t in texts[start:start + 64]]
        inputs = tokenizer(batch, padding=True, truncation=True,
                           max_length=64, return_tensors="pt").to(device)
        with torch.no_grad():
            logits = model(**inputs).logits
        probabilities.append(torch.softmax(logits, dim=1).cpu().numpy())
    return np.concatenate(probabilities)


def load_rnn(path="models/best_rnn.pt"):
    """Load the saved baseline model. Returns (model, vocab)."""
    saved = torch.load(path, map_location="cpu", weights_only=False)
    model = SentimentRNN(len(saved["vocab"]), saved["layer"])
    model.load_state_dict(saved["weights"])
    return model, saved["vocab"]


def predict_paragraph(predict, paragraph):
    """Sentiment of a whole paragraph.

    The paragraph is split into sentences, every sentence is predicted and the
    probabilities are averaged. `predict` is a function:
    list of texts -> probabilities.
    Returns (sentences, probabilities per sentence, average probabilities).
    """
    parts = re.split(r"(?<=[.!?])\s+|\n+", paragraph)
    sentences = [s.strip() for s in parts if s.strip()]
    probabilities = predict(sentences)
    return sentences, probabilities, probabilities.mean(axis=0)
