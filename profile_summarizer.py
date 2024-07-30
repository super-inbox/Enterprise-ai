from langchain.llms import OpenAI

class ProfileSummarizer:
    def __init__(self, model_name="gpt-3.5-turbo-instruct", max_tokens=1024):
        
        self.llm = OpenAI(model_name=model_name, max_tokens=max_tokens)
    
    def load_profile(self, file_path):
        
        with open(file_path, 'r', encoding='utf-8') as file:
            profile = file.read()
        return profile
    
    def summarize_profile(self, profile):
        
        prompt = (f"Given the following profile information, summarize five key interest areas as keywords "
                  "and five potential topics the person might want to learn more about: {profile}")
        
        interests = self.llm(prompt)
        return interests
    
    def process_profile(self, file_path):
        
        profile = self.load_profile(file_path)
        summary = self.summarize_profile(profile)
        print(summary)

# Sample
if __name__ == "__main__":
    file_path = 'profile_1.txt'  
    summarizer = ProfileSummarizer()
    summarizer.process_profile(file_path)
