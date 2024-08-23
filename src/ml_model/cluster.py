import argparse
from sklearn.random_projection import GaussianRandomProjection
import os
import pandas as pd
import mlflow
from ast import literal_eval
import pandas.core.strings as pd_strings  # Import for string manipulation
from collections import defaultdict
import numpy as np

def join_vector_as_string(vector, separator=""):
  """Joins a vector of integers as a string using the provided separator.
  Args:
    vector: A list or numpy array of integers.
    separator: The string to use between elements (default is comma).
  Returns:
    A string containing the joined elements.
  """
  string_vector = [str(v) for v in vector]  # Convert elements to strings using list comprehension
  joined_string = separator.join(string_vector)
  return joined_string

def select_first_file(path):
    """Selects first file in folder, use under assumption there is only one file in folder
    Args:
        path (str): path to directory or file to choose
    Returns:
        str: full path of selected file
    """
    files = os.listdir(path)
    return os.path.join(path, files[0])

# Start Logging
mlflow.start_run()

# enable autologging
mlflow.sklearn.autolog()

def main():
    """Main function of the script."""

    # input and output arguments
    parser = argparse.ArgumentParser()
    parser.add_argument("--clean_data", type=str, help="path to clean data")
    parser.add_argument("--cluster_id", type=str, help="path to group cluster")
    parser.add_argument("--n_components", required=False, default=25, type=int)
    parser.add_argument("--random_state", required=False, default=42, type=int)
    args = parser.parse_args()

    df = pd.read_csv(os.path.join(args.clean_data, "clean_data.csv"))
    # df = df[["Title","Text","embedding"]]
    df["embedding"] = df.embedding.apply(literal_eval).apply(np.array)
    emb = np.stack(df["embedding"])

    transformer = GaussianRandomProjection(n_components=25, random_state=42)
    projected_embeddings = pd.DataFrame(transformer.fit_transform(emb))
    df_transformed = projected_embeddings.gt(0).astype(int)
    df_transformed['cluster_id'] = df_transformed.apply(lambda x: join_vector_as_string(x), axis=1)

    id = 0
    hash = {}
    label = []
    group = defaultdict(list)
    for k,i in enumerate(df_transformed['cluster_id']):
        if i in hash:
            label.append(hash[i])
            group[hash[i]].append(k)
        else:
            label.append(id)
            hash[i] = id
            group[hash[i]].append(k)
            id+=1
        
    df_transformed["label"] = label
    ans = np.array([tuple(group[i]) for i in range(id)], dtype=object)
    ans = pd.DataFrame(ans, columns=['cluster_id'],dtype=object)
    ans.to_csv(os.path.join(args.cluster_id, "cluster_id.csv"), index=False)

    # Stop Logging
    mlflow.end_run()


if __name__ == "__main__":
    main()

