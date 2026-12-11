# Streamlit dashboard: Financial News Sentiment
# Run the notebook first (it saves the models), then:  streamlit run app.py

import os

import pandas as pd
import streamlit as st

import sentiment_utils as su


@st.cache_resource      # load the model only once
def load_model(name):
    """Return a function that gives the probabilities for a list of texts."""
    if name == "FinBERT":
        from transformers import AutoModelForSequenceClassification, AutoTokenizer
        tokenizer = AutoTokenizer.from_pretrained("models/finbert_finetuned")
        model = AutoModelForSequenceClassification.from_pretrained("models/finbert_finetuned")
        return lambda texts: su.predict_bert(model, tokenizer, texts)
    model, vocab = su.load_rnn()
    return lambda texts: su.predict_rnn(model, vocab, texts)


st.title("Financial News Sentiment")
st.write("Type a finance tweet or headline to see if it is **Bearish**, **Bullish** or **Neutral**.")

# the FinBERT folder is not on GitHub (too big), so it is offered only when it exists
choices = ["Baseline model"]
if os.path.exists("models/finbert_finetuned"):
    choices.append("FinBERT")
model_name = st.radio("Model", choices, horizontal=True)
predict = load_model(model_name)

text = st.text_area("Tweet or headline", "$TSLA - Morgan Stanley raises price target on Tesla")

if st.button("Predict sentiment"):
    if text.strip() == "":
        st.warning("Please type some text first.")
    else:
        probabilities = predict([text])[0]
        st.subheader("Predicted sentiment: " + su.LABELS[probabilities.argmax()])
        for label, probability in zip(su.LABELS, probabilities):
            st.write(label + ": " + str(round(float(probability) * 100, 1)) + "%")
        st.write("Probability of every class")
        st.bar_chart(pd.DataFrame({"Probability": probabilities}, index=su.LABELS))

st.write("Class distribution of the validation data (number of tweets)")
validation = pd.read_csv("data/validation.csv")
counts = validation["label"].value_counts().sort_index()
st.bar_chart(pd.DataFrame({"Tweets": counts.values}, index=su.LABELS))
