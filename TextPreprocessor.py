import spacy
from sklearn.base import BaseEstimator, TransformerMixin
import numpy as np

nlp = spacy.load("ru_core_news_md")

def preproces(text):
    doc = nlp(text)
    tokens = []

    for ent in doc.ents:
        if ent.label_ == "LOC":
            text = text.replace(ent.text, "CITY")
        elif ent.label_ == "PER":
            text = text.replace(ent.text, "NAME")

    doc = nlp(text)

    for token in doc:
        if not token.is_stop and not token.is_punct:
            tokens.append(token.lemma_)

    return " ".join(tokens)

class TextPreprocessor(BaseEstimator, TransformerMixin):
    def __init__(self, nlp):
        self.nlp = nlp

    def fit(self, X, y=None):
        return self

    def transform(self, X):
        features =  []
        for text in X:
            clean_text = preproces(text)
            vec = self.nlp(clean_text).vector
            features.append(vec)
        return np.array(features)