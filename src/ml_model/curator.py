import argparse
import os
import pandas as pd
from ast import literal_eval
import mlflow
import numpy as np
import json
from langchain.agents import Tool
from crewai import Agent, Task, Process, Crew
from langchain_community.utilities import GoogleSerperAPIWrapper
from langchain_openai import OpenAI

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

os.environ["OPENAI_API_KEY"] = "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"
os.environ["SERPER_API_KEY"] = "6d85d4591e052751b8ba10a9568985ebc92fa234"

def send_email(recipient_email,subject = "Test Email from Python",message = "This is a test email sent using Python's smtplib library."):

    # Create a secure connection with SMTP server (replace with your SMTP server details)
    with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:

        # Example usage (replace placeholders with your details)
        sender_email = "nnonno750@gmail.com"
        sender_password = "frhylxukjkjndkye"  # **Important:** Use an app password, not your main email password
        server.login(sender_email, sender_password)
        # Create a MIMEMultipart message for better formatting (optional, but recommended)
        msg = MIMEMultipart()
        msg['From'] = sender_email
        msg['To'] = recipient_email
        msg['Subject'] = subject

        # Set message content as plain text
        msg.attach(MIMEText(message, 'plain'))  # You can also use 'html' for HTML content

        # Send the email
        server.sendmail(sender_email, recipient_email, msg.as_string())
        print('Email sent successfully!')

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


def main():
    """Main function of the script."""

    # input and output arguments
    parser = argparse.ArgumentParser()
    parser.add_argument("--clean_data", type=str, help="path to clean data")
    parser.add_argument("--cluster_id", type=str, help="path to group cluster")
    parser.add_argument("--curation", type=str, help="path to curated newsletters")
    args = parser.parse_args()

    search = GoogleSerperAPIWrapper()

    search_tool = Tool(
        name="Scrape google searches",
        func=search.run,
        description="useful for when you need to ask the agent to search the internet",
    )

    # To Load GPT-4 api
    api = os.environ.get("OPENAI_API_KEY")

    explorer = Agent(
        role="web search",
        goal="Find and explore the top news from internet when provided one or several new sources",
        backstory="""You are and Expert strategist that knows how to spot other new sources having the same event or same topic with the provided new source. The provided new source will be given as a list of news by task description
        You're great at finding same news with different or exclusive opinions, aspects or details.
        """,
        verbose=True,
        allow_delegation=False,
        tools=[search_tool],
    )

    writer = Agent(
        role="Senior Technical Writer",
        goal="Write a newsletter about the provided new source and searched other news",
        backstory="""You are an Expert Writer on newsletter for the main topic or event of the provided new sources. Content of different news are selected or merged and takes advantage of all collected new sources in order to provide a broader view and more complete description and detail of the event or topic in most new sources. You know how to present complicated technical terms to general audience in a 
        fun way by using layman words. If one of the new sources contains a topic or event unrelavent to the main topic or event in all new sources, do not include the unrelavent content in the generated newsletter. ONLY use other new sources from the internet and provided new source for the newsletter.""",
        verbose=True,
        allow_delegation=True,
    )

    #postcheck agent
    #logical and statistical case test
    #pipeline

    criticizer = Agent(
        role="Senior Writing criticizer",
        goal="criticise the generated newsletter and see if any facts or stats of generated newsletter is incorrect",
        backstory="""You are the expert of criticising generated newsletter to make sure the fact is true and logical based on the original provided news and search expansion. If any fact or statistics are not consistent with the original provided news and search expansion, correct these content in newsleter and output a corrected version. Comparing the newsletter and the original provided news and search expansion, see if there's any logical or statistical error and correct these fact error in newsletter to make sure the content consistency between newsletter and provided news.""",
        verbose=True,
        allow_delegation=True,    
    )

    clean_data = pd.read_csv(os.path.join(args.clean_data, "clean_data.csv"))
    cluster_id = pd.read_csv(os.path.join(args.cluster_id, "cluster_id.csv"))
    try:
        cluster_id = cluster_id.cluster_id.apply(literal_eval).apply(np.array)
    except:
        cluster_id = cluster_id.cluster_id.apply(lambda x: [x])

    # cluster_id = cluster_id.apply(literal_eval).apply(np.array)
    ans = []
    for i in cluster_id:
        if len(i)>=1:
            new = ""
            for j in i:
                new+= "url of news: "+clean_data.iloc[j]["Current_URL"]+", "
            task_search = Task(
                description="""search internet for the top news with the provided new source as follows"""+new,
                agent=explorer,
                expected_output="""
                For your Outputs use the following markdown format:
                ## [rank][Title of the new](link to new)
                - news content
                """,
            )

            task_newsletter = Task(
                description="""Write a newsletter with text only and with a short but impactful headline and at least 20 paragraphs.
                """,
                agent=writer,
                expected_output="""
                For your Outputs use the following markdown format:
                ## [Title of newsletter](link to project)
                - Interesting facts
                """,
            )

            task_revise = Task(
                description="""compare the generated newsletter and provided news, correct the corresponding content of newsletter and make sure there's no statistical, logical error and fact. 
                """,
                agent=criticizer,
                expected_output="""For your Outputs use the following markdown format:
                ## [Title of newsletter]
                - Interesting facts
                """
            )


            # instantiate crew of agents
            crew = Crew(
                agents=[explorer, writer, criticizer],
                tasks=[task_search, task_newsletter, task_revise],
                verbose=True,
                process=Process.sequential,  # Sequential process will have tasks executed one after the other and the outcome of the previous one is passed as extra content into this next.
                planning=True,
                planning_llm=OpenAI(model="gpt-4o")
            )
            
            # Get your crew to work!
            result = crew.kickoff()
            send_email("wuyifu2f@gmail.com", result.raw.split("\n")[0] , result.raw)
            ans.append(json.dumps(result.json_dict))

    ans = pd.DataFrame(ans, columns=['curation'],dtype='string')
    ans.to_csv(os.path.join(args.curation, "curation.csv"), index=False)

if __name__ == "__main__":
    main()

