# Financial News Sentiment Prediction using Deep Learning and BERT

This project classifies finance related tweets as **Bearish**, **Bullish** or **Neutral**.
I trained three baseline models from scratch (Simple RNN, LSTM, GRU), fine-tuned FinBERT on the same data,
compared them, and built a Streamlit dashboard and a script that gives the sentiment of a financial paragraph.

Dataset: [zeroshot/twitter-financial-news-sentiment](https://huggingface.co/datasets/zeroshot/twitter-financial-news-sentiment),
official `train` (9,543 tweets) and `validation` (2,388 tweets) splits only. Labels: 0 Bearish, 1 Bullish, 2 Neutral.

## Files

| File | What it is |
|---|---|
| `Financial_News_Sentiment.ipynb` | Data, preprocessing, training (RNN, LSTM, GRU, FinBERT), evaluation, error analysis |
| `sentiment_utils.py` | Functions for data loading, preprocessing, the baseline model and inference |
| `app.py` | Streamlit dashboard |
| `predict_paragraph.py` | Script: raw paragraph in, sentiment out |
| `make_report.py` | Builds the PDF report |
| `Comparison_Report.pdf` | 2 page comparison report |
| `models/best_rnn.pt` | Saved best baseline model (GRU) |
| `models/finbert_finetuned/` | Fine-tuned FinBERT (about 420 MB, **not on GitHub**, created by the notebook) |
| `reports/`, `charts/`, `data/` | Results table, charts and the dataset as CSV |

## Setup

```bash
pip install -r requirements.txt
```
A GPU is not required, but it makes the FinBERT training much faster (the whole notebook takes about 8 minutes on an RTX 4050).

## How to run the complete pipeline

```bash
jupyter notebook Financial_News_Sentiment.ipynb     # Kernel > Restart and Run All
python make_report.py
streamlit run app.py
python predict_paragraph.py "Shares jumped 8% after record sales. Analysts are worried about the debt."
```
The baseline model is included, so the app and the script also work without running the notebook.
Without the FinBERT folder they use the baseline model.

## Steps

1. **Data:** basic statistics and class distribution (Neutral 65%, Bullish 20%, Bearish 15%).
2. **Preprocessing:** urls, @mentions and extra spaces removed, tickers and financial words kept; tokenized; vocabulary from the train tweets only (no data leakage).
3. **Baselines:** Embedding (100) -> Simple RNN / LSTM / GRU (128) -> Dropout -> Linear(3), class weights, Adam, early stopping.
4. **FinBERT:** `ProsusAI/finbert` fine-tuned (learning rate 2e-5, up to 4 epochs, early stopping).
5. **Evaluation:** accuracy, macro F1, precision and recall per class, confusion matrices, error analysis.

## Results (validation data)

| Model | Accuracy | Macro F1 |
|---|---|---|
| Simple RNN | 0.785 | 0.694 |
| LSTM | 0.806 | 0.731 |
| GRU | 0.815 | 0.737 |
| FinBERT | 0.872 | 0.836 |

* The GRU is the best baseline, the LSTM is very close and the Simple RNN is the weakest.
* FinBERT raises the macro F1 by about 0.10 (14%), mostly on the rare Bearish and Bullish tweets.
* Most mistakes involve the Neutral class.

## Notes
* The project file mentions 11,932 tweets (9,938 + 2,486); the real dataset has 9,543 + 2,388 = 11,931, which are used here.
* There is no separate test set, so early stopping and the final scores use the same validation data.
* The paragraph sentiment is the average over its sentences, so one strong negative sentence can be outweighed; the script prints every sentence too.
