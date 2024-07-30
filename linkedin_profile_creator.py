import pandas as pd
import ast
import os

class LinkedInProfileCreator:
    def __init__(self, tsv_path, num_profiles=10):
        """
        initialize LinkedInProfileCreator

        :param tsv_path
        :param num_profiles
        """
        self.tsv_path = tsv_path
        self.num_profiles = num_profiles
        self.text_data_dict = {}
    
    def parse_literal(self, column_value):
       
        try:
            return ast.literal_eval(column_value)
        except (ValueError, SyntaxError):
            return column_value
    
    def json_to_text(self, json_dict, level=0):
        
        indent = '    ' * level
        text = ''
        for key, value in json_dict.items():
            if isinstance(value, dict):
                text += f"{indent}{key}:\n"
                text += self.json_to_text(value, level + 1)
            elif isinstance(value, list):
                text += f"{indent}{key}:\n"
                for item in value:
                    if isinstance(item, dict):
                        text += self.json_to_text(item, level + 1)
                    else:
                        text += f"{indent}    {item}\n"
            else:
                text += f"{indent}{key}: {value}\n"
        return text
    
    def create_profiles(self):
        
        data = pd.read_csv(self.tsv_path, sep='\t', nrows=self.num_profiles)
        
        for index, row in data.iterrows():
            row_dict = row.to_dict()
            for key, value in row_dict.items():
                if isinstance(value, str) and (value.startswith('{') or value.startswith('[')):
                    row_dict[key] = self.parse_literal(value)
            
            text_str = self.json_to_text(row_dict)
            
            self.text_data_dict[f'output{index+1}'] = text_str
        
        for i in range(1, self.num_profiles + 1):
            output_var = self.text_data_dict.get(f'output{i}', None)
            if output_var:
                file_name = f'profile_{i}.txt'
                with open(file_name, 'w', encoding='utf-8') as file:
                    file.write(output_var)
        print(f'{self.num_profiles} profiles have been created.')

if __name__ == "__main__":
    tsv_path = 'LinkedIn_Dataset.tsv'  
    profile_creator = LinkedInProfileCreator(tsv_path, num_profiles=10)
    profile_creator.create_profiles()
