import pandas as pd
import json
import os
import ast
import logging
import mlflow
import argparse

from langchain_community.document_loaders.csv_loader import CSVLoader
from langchain.chains.summarize import load_summarize_chain
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain import OpenAI
from weaviate.classes.query import HybridFusion
from weaviate.classes.query import MetadataQuery

os.environ['OPENAI_API_KEY'] = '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'

def parse_literal(column_value):
    try:
        return ast.literal_eval(column_value)
    except (ValueError, SyntaxError):
        return column_value

def main():
    
    parser = argparse.ArgumentParser()
    parser.add_argument("--profile", type=str, help="path to linkedin profile")
    parser.add_argument("--data_folder", type=str, help="path to data folder")
    args = parser.parse_args()   

    data = pd.read_csv(args.profile)
    loader = CSVLoader(args.profile,csv_args={
        'delimiter': '\t'})
    data = loader.load()

    llm = OpenAI(max_tokens=1500)

    chain = load_summarize_chain(llm, chain_type="refine", verbose=True)

        
    understanding_result = chain.invoke(data)["output_text"]
    
    # print(f'summary_{i}: {understanding_result}')
    
    interests = []
    topics=[]
    profiles = understanding_result
    for summary in understanding_result:
        prompt = (f"Given the following profile information, summarize five key personal interests as keywords (which may involves this person's ) and five potential topics the person might want to learn more about.\n"
                f"profile: ###\n {summary}\n ###\n"
                f"Desired format:\n"
                f"Interest Keywords:\n"
                f"1. \n 2. \n 3. \n 4. \n 5. \n"
                f"Topics:\n"
                f"1. \n 2. \n 3. \n 4. \n 5. \n"
                f"For example:"
                f"profile:###\n {summary}\n ###\n"
                f"Interest Keywords:\n"
                f"1. \n 2. \n 3. \n 4. \n 5. \n"
                f"Topics:\n"
                f"1. \n 2. \n 3. \n 4. \n 5. \n"
                )

        result = llm.invoke(prompt)

        result_list = result.split('\n')
        interests.append("#".join(result_list[2:7]))
        topics.append("#".join(result_list[8:13]))
    df = pd.DataFrame(interests, columns=['interest'], dtype='string')
    df["topics"] = topics
    df.to_csv(os.path.join(args.data_folder, "interest_and_topic.csv"), index=False)

if __name__ == "__main__":
    main()

