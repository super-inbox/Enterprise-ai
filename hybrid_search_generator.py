import weaviate
import pandas as pd
from datasets import Dataset
import os

class HybridSearchGenerator:
    def __init__(self, weaviate_url, api_key, openai_api_key, csv_file_path):
        
        self.client = weaviate.Client(
            url=weaviate_url,
            auth_client_secret=weaviate.auth.AuthApiKey(api_key=api_key),
            additional_headers={"X-OpenAI-Api-Key": openai_api_key}
        )

        self.dataset = pd.read_csv(csv_file_path)
        self.dataset = Dataset.from_pandas(self.dataset)

    def create_schema(self):
        
        self.client.schema.delete_all()
        
        article_schema = {
            "class": "Article",
            "description": "A collection of articles",
            "vectorizer": "text2vec-openai",
            "moduleConfig": {
                "text2vec-openai": {
                    "model": "ada",
                    "modelVersion": "002",
                    "type": "text"
                }
            },
            "properties": [{
                "name": "title",
                "description": "Title of the article",
                "dataType": ["string"]
            },
            {
                "name": "content",
                "description": "Contents of the article",
                "dataType": ["text"]
            },
            {
                "name": "url",
                "description": "URL to the article",
                "dataType": ["string"],
                "moduleConfig": { "text2vec-openai": { "skip": True } }
            }]
        }

        self.client.schema.create_class(article_schema)

    def import_data(self, batch_size=10):
        
        dataset_use = list(self.dataset)[:100] 

        self.client.batch.configure(
            batch_size=batch_size,
            dynamic=True,
            timeout_retries=3
        )

        print("Importing Articles")

        counter = 0
        with self.client.batch as batch:
            for article in dataset_use:
                if (counter % 10 == 0):
                    print(f"Import {counter} / {len(dataset_use)} ")

                properties = {
                    "title": article["Title"],
                    "content": article["Text"],
                    "url": article["Current_URL"]
                }
                
                batch.add_data_object(properties, "Article")
                counter += 1

        print("Importing Articles complete")       

    def hybrid_query(self, query, collection_name, alpha_val):
        """
        执行混合查询以获取与查询最相关的对象。

        :param query: 查询字符串
        :param collection_name: Weaviate 集合名称
        :param alpha_val: Alpha 值
        :return: 查询结果
        """
        nearText = {
            "concepts": [query],
            "distance": 0.7,
        }

        properties = [
            "title", "content", "url",
            "_additional { score }"
        ]

        result = (
            self.client.query
            .get(collection_name, properties)
            .with_hybrid(query=query, alpha=alpha_val)
            .with_limit(5)
            .do()
        )
        
        if "errors" in result:
            print("\033[91mYou probably have run out of OpenAI API calls for the current minute – the limit is set at 60 per minute.")
            raise Exception(result["errors"][0]['message'])
        
        return result["data"]["Get"][collection_name]

    def generate_personal_feeds(self, interests_list, output_file_path):
        """

        :param interests_list: 兴趣列表
        :param output_file_path: 输出文件路径
        """
        print("Personalized Feeds:\n")
        with open(output_file_path, 'w') as file:
            file.write("Personalized Feeds:\n\n")

            for interest in interests_list[:6]:
                query_result = self.hybrid_query(interest, "Article", 0.5)
                file.write(f"'{interest}' feed:\n")

                for i, article in enumerate(query_result):
                    file.write(f"({i+1}) {article['title']}:\n {article['content']}\n (Score: {article['_additional']['score']})\n")
                file.write("----------\n\n")
                print("----------")
                print("\n")

    def generate_newsletter(self, interests_list, output_file_path):
        """

        :param interests_list: 兴趣列表
        :param output_file_path: 输出文件路径
        """
        print("Newsletter:\n")
        with open(output_file_path, 'w') as file:
            file.write("Newsletter:\n\n")

            for interest in interests_list[6:12]:
                query_result = self.hybrid_query(interest, "Article", 0.5)
                file.write(f"'{interest}' Newsletter Recommendation:\n")

                for i, article in enumerate(query_result):
                    file.write(f"({i+1}) {article['title']}:\n {article['content']}\n")
                file.write("----------\n\n")
                print("----------")
                print("\n")


if __name__ == "__main__":
    weaviate_url = "https://superinbox-ai-ftz122g7.weaviate.network"
    api_key = "w6u1zyx2tVkXV5ls3goC6XmbTcYA6vFvioUi"
    openai_api_key = os.getenv("OPENAI_API_KEY")
    csv_file_path = '../../crawlData/TechClean_proc.csv'
    
    manager = HybridSearchGenerator(weaviate_url, api_key, openai_api_key, csv_file_path)
    
    # 创建 Schema
    manager.create_schema()
    
    # 导入数据
    manager.import_data()
    
    # 示例兴趣列表
    interests_list = [
        "Scientific recruitment", "Life sciences", "Biotechnology", "Molecular biology",
        "Talent management", "Human resources", "Artificial intelligence", "Machine learning",
        "Natural language processing", "Robotics", "Computer vision", "Data science"
    ]
    
    # 生成个性化推荐
    manager.generate_personal_feeds(interests_list, 'personalized_feeds.txt')
    
    # 生成新闻通讯
    manager.generate_newsletter(interests_list, 'newsletter_recommendation.txt')
