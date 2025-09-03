from src.llm_engine import get_response
from pathlib import Path
import pandas as pd
import os
from tqdm import tqdm

def main():
    system_prompt_file_names = sorted([f for f in os.listdir("prompts") if f.endswith(".txt")])
    user_prompt_file_names = sorted([f for f in os.listdir("output") if f.endswith(".txt")])
    result = {
        "Conversations": [],
        "TLS_Stage_1": [],
        "TLS_Stage_2": [],
        "TLS_Stage_3": [],
        "TLS_Stage_4": [],
        "TLS_Stage_5": [],
        "TLS_Stage_6": [],
        "TLS_Stage_7": [],
        "TLS_Stage_8": [],
        "TLS_Stage_9": [],
        "TLS_Stage_10": []
    }
    for user_prompt_file_name in user_prompt_file_names:
        result["Conversations"].append(user_prompt_file_name)
        for system_prompt_file_name in system_prompt_file_names:
            p1 = Path(".") / "prompts" / system_prompt_file_name
            p2 = Path(".") / "output" / user_prompt_file_name
            print(system_prompt_file_name)
            classifcation = get_response(p1, p2)
            print(classifcation)
            result[system_prompt_file_name.removesuffix(".txt")].append(classifcation)       

    # Result Analysis
    print(f"The number of conversations processed is {len(user_prompt_file_names)}")
    # Export to CSV format
    result_df = pd.DataFrame(result)
    result_df.to_csv("conversation_stages.csv", index=False)


if __name__=="__main__":
    main()