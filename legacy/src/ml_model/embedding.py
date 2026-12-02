import os
import tiktoken
import textwrap as tr
from typing import List, Optional
import matplotlib.pyplot as plt
import plotly.express as px
from scipy import spatial
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE
from sklearn.metrics import average_precision_score, precision_recall_curve
from openai import OpenAI
import numpy as np
import pandas as pd
import logging
import mlflow
import argparse

os.environ["OPENAI_API_KEY"] = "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"
os.environ["SERPER_API_KEY"] = "6d85d4591e052751b8ba10a9568985ebc92fa234"

client = OpenAI(max_retries=5)

def get_embedding(text: str, model="text-embedding-3-small", **kwargs) -> List[float]:
    # replace newlines, which can negatively affect performance.
    text = text.replace("\n", " ")

    response = client.embeddings.create(input=[text], model=model, **kwargs)

    return response.data[0].embedding

def main():
    """Main function of the script."""

    # input and output arguments
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=str, help="path to input data")
    parser.add_argument("--max_tokens", type=int, default=8191)
    parser.add_argument("--n_top", type=int, default=1000, help="number of selected news to be processed")
    parser.add_argument("--clean_data", type=str, help="path to clean data")
    args = parser.parse_args()

    # Start Logging
    mlflow.start_run()

    print(" ".join(f"{k}={v}" for k, v in vars(args).items()))

    print("input data:", args.data)

    # v1 = "initial"

    # get a handle of the data asset and print the URI
    df = pd.read_csv(args.data)
    df.head(5)
    embedding_model = "text-embedding-3-small"
    embedding_encoding = "cl100k_base"
    max_tokens = args.max_tokens  #8191  # the maximum for text-embedding-3-small is 8191
    n_top = args.n_top  #1000
    #Truncate the individual articale
    df["Text"] = df["Text"].str.slice(0,max_tokens).to_frame()
    #remove the duplicate news by filtering the 
    df = df.drop_duplicates(subset=["Text"],ignore_index=False)
    #select the top n news from corpus
    df = df.tail(n_top)
    #tokenize the news
    encoding = tiktoken.get_encoding(embedding_encoding)
    df["content"] = (
        "Title: " + df.Title.str.strip() + "; Content: " + df.Text.str.strip()
    )
    df["n_tokens"] = df.content.apply(lambda x: len(encoding.encode(x)))
    
    df["embedding"] = df.content.apply(lambda x: get_embedding(x, model=embedding_model))
    os.makedirs(os.path.dirname(args.clean_data), exist_ok=True)
    df.to_csv(os.path.join(args.clean_data, "clean_data.csv"), index=False)

    # Stop Logging
    mlflow.end_run()

if __name__ == "__main__":
    main()

