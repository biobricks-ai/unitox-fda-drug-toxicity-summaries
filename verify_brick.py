import pandas as pd
import json
import os

def verify():
    print("Verifying brick...")
    
    # Check Parquet
    if not os.path.exists("brick/data.parquet"):
        print("ERROR: brick/data.parquet missing")
        sys.exit(1)
        
    df = pd.read_parquet("brick/data.parquet")
    print(f"Parquet loaded. Rows: {len(df)}")
    
    # Check JSON-LD
    for f in [".bb/brick.jsonld", ".bb/provenance.jsonld", ".bb/datapackage.json"]:
        if not os.path.exists(f):
             print(f"ERROR: {f} missing")
             sys.exit(1)
        with open(f) as fp:
            try:
                json.load(fp)
                print(f"{f} is valid JSON")
            except:
                print(f"ERROR: {f} is invalid JSON")
                sys.exit(1)
                
    print("Verification passed")

if __name__ == "__main__":
    verify()
