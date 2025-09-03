import pandas as pd
import os
from pathlib import Path



def main():
    df = pd.read_csv("conversation_stages.csv", encoding="utf-8")
    print(df.head())
    p = Path(".") / "output"

    for index, row in df.iterrows():
        path_to_file = p / row["conversations"]
        with open(path_to_file, "r") as f:
            f = f.read()
        p1 = Path(".") / "phan_luong" 
        
        flow_id = row["flow_id"]
        os.makedirs(Path(".") / "phan_luong" / f"folder_{flow_id}", exist_ok=True)

        with open(p1 /f"folder_{flow_id}" / row["conversations"] , "w") as write_file:
            write_file.write(f)
        print(f"Done processing {index}")

if __name__=="__main__":
    main()