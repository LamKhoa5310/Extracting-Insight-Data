import os
import sys
#from openai import OpenAI
from pathlib import Path

def load_conversation_data(batch_name="batch1"):
    path_to_folder = Path(".") / "raw_data" / batch_name
    conversations = []
    for file_path in sorted(os.listdir(path_to_folder)):
        conversation = []
        with open(path_to_folder / file_path, "r", encoding="utf-8") as f:
            for line in f:
                parts = line.strip().split(",", 2)
                if len(parts) == 3:
                    start, end, content = parts
                    conversation.append(content)
        conversations.append(conversation)
    return conversations



