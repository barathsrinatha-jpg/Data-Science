"""Create the 2 page comparison report (Comparison_Report.pdf).

Run the notebook first, then:  python make_report.py
"""
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.lib.utils import ImageReader
from reportlab.platypus import (Image, PageBreak, Paragraph, SimpleDocTemplate,
                                Spacer, Table)

# saved by the notebook
results = pd.read_csv("reports/model_comparison.csv", index_col=0)
styles = getSampleStyleSheet()


def heading(text):
    return Paragraph(text, styles["Heading2"])


def text(words):
    return Paragraph(words, styles["BodyText"])


def picture(path, width_cm):
    """An image with the given width, keeping its shape."""
    width, height = ImageReader(path).getSize()
    return Image(path, width=width_cm * cm,
                 height=width_cm * cm * height / width)


def results_table():
    # P = precision, R = recall of every class
    classes = ["Bearish", "Bullish", "Neutral"]
    header = [c + " " + m for c in classes for m in ["P", "R"]]
    rows = [["Model", "Accuracy", "Macro F1"] + header]
    columns = ["accuracy", "macro_f1"]
    columns += [c + " " + m for c in classes for m in ["precision", "recall"]]
    for name, r in results.iterrows():
        rows.append([name] + [f"{r[c]:.3f}" for c in columns])
    return Table(rows, style=[
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ("FONTSIZE", (0, 0), (-1, -1), 7.5)])


# the best baseline model (without FinBERT) and the numbers used in the text
baseline = results.drop(index="FinBERT")
best = baseline["macro_f1"].idxmax()
best_f1 = results.loc[best, "macro_f1"]
bert_f1 = results.loc["FinBERT", "macro_f1"]
lstm_f1 = results.loc["LSTM", "macro_f1"]
rnn_f1 = results.loc["Simple RNN", "macro_f1"]
best_accuracy = results.loc[best, "accuracy"]
bert_accuracy = results.loc["FinBERT", "accuracy"]
gain = bert_f1 - best_f1

story = [
    Paragraph("Financial News Sentiment: RNN models vs FinBERT",
              styles["Title"]),
    heading("1. Task and data"),
    text("Finance tweets are classified as Bearish, Bullish or Neutral. "
         "Dataset: zeroshot/twitter-financial-news-sentiment, "
         "9,543 train and 2,388 validation tweets. Neutral is about 65% of "
         "the data, so macro F1 is the main metric. "
         "The tweets were cleaned (urls, mentions and extra spaces removed, "
         "tickers kept) and the vocabulary was built from "
         "the train tweets only. The baselines (Embedding + Simple RNN / "
         "LSTM / GRU) and FinBERT (ProsusAI/finbert, fine-tuned) "
         "use class weights and early stopping."),
    heading("2. Results on the validation data"),
    results_table(),
    Spacer(1, 8),
    picture("charts/model_comparison.png", 11),
    picture("charts/class_precision_recall.png", 17),
    heading("3. Which RNN variant works best and why"),
    text(f"The {best} is the best baseline (macro F1 {best_f1:.3f}), with "
         f"the LSTM very close ({lstm_f1:.3f}) and the Simple RNN weakest "
         f"({rnn_f1:.3f}). "
         "The gates of the LSTM and GRU keep important information longer, "
         "while a Simple RNN forgets the earlier words."),
    heading("4. How much BERT improves performance"),
    text(f"FinBERT raises macro F1 from {best_f1:.3f} to {bert_f1:.3f} "
         f"(+{gain:.3f}, about {100 * gain / best_f1:.0f}% better) and "
         f"accuracy from {best_accuracy:.3f} to {bert_accuracy:.3f}. "
         "The biggest gain is for the rare Bearish and Bullish tweets, "
         "because FinBERT already knows financial language from its "
         "pre-training."),
    PageBreak(),
    heading("5. Error analysis"),
    picture("charts/rnn_confusion_matrices.png", 17),
    picture("charts/finbert_confusion_matrix.png", 8),
    text("Most FinBERT mistakes involve the Neutral class (Neutral called "
         "Bearish or Bullish, or the other way round); Bearish and Bullish "
         "are rarely swapped. Neutral mixes 'no opinion' and 'news without "
         "a clear direction', and some labels look doubtful."),
    heading("6. Streamlit app"),
    text("A text box for a tweet or headline, a choice of the baseline model "
         "or FinBERT, the predicted sentiment with the probabilities and a "
         "bar chart, and the class distribution of the validation data."),
    picture("charts/streamlit_app.jpg", 5.5),
    text("Limits: only train and validation splits are given, so the scores "
         "may be slightly optimistic; every model was trained once."),
]

SimpleDocTemplate("Comparison_Report.pdf", topMargin=1.3 * cm,
                  bottomMargin=1.2 * cm).build(story)
print("Saved Comparison_Report.pdf")
