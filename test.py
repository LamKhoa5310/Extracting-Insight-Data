from src.llm_engine import get_response
from pathlib import Path
import pandas as pd
import os
import json
import re

def main():
    user_prompt_file_names = sorted([f for f in os.listdir("output") if f.endswith(".txt")])
    result = {
        "conversations": [],
        "flow_id": [],
        "flow_name": [],
        "stage_sequence": [],
        "evidence": [],
        "confidence": [],
    }
    i = 0
    for user_prompt_file_name in user_prompt_file_names:
        result["conversations"].append(user_prompt_file_name)
        p2 = Path(".") / "output" / user_prompt_file_name

        try:
            classification = get_response("", p2)

            # Extract first JSON-like object
            pattern = r'\{[^{}]*\}'
            match = re.search(pattern, classification)
            if match:
                try:
                    classification = json.loads(match.group(0))
                except json.JSONDecodeError:
                    classification = {}
            else:
                classification = {}
            print(classification)
            # Ensure we append something for every key
            for key in [k for k in result.keys() if k != "conversations"]:
                result[key].append(classification.get(key, None))

        except Exception as e:
            print(f"Error processing {user_prompt_file_name}: {e}")
            # Still append None for every key to keep lengths consistent
            for key in [k for k in result.keys() if k != "conversations"]:
                result[key].append(None)

        # Save progress so far
        result_df = pd.DataFrame(result)
        result_df.to_csv("conversation_stages.csv", index=False)

        i += 1
        print(f"{user_prompt_file_name} Done. {i}")       

    # Result Analysis
    print(f"The number of conversations processed is {len(user_prompt_file_names)}")
    # Export to CSV format
    # result_df = pd.DataFrame(result)
    # result_df.to_csv("rejections_insights.csv", index=False)


if __name__=="__main__":
    main()