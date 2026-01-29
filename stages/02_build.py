import pandas as pd
import os
import glob
import sys
import requests
import urllib.parse
from concurrent.futures import ThreadPoolExecutor

def get_smiles_from_pubchem(name):
    if pd.isna(name) or name == "":
        return None
    
    # Basic cleaning
    clean_name = name
    if '(' in clean_name:
        # Try to extract the main part? Or just try as is.
        # Many entries are like "(BRAND) GENERIC".
        # Let's strip parenthesis if they wrap the whole thing or start
        pass
    
    encoded_name = urllib.parse.quote(clean_name)
    url = f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{encoded_name}/property/CanonicalSMILES/JSON"
    headers = {
        'User-Agent': 'BioBricks/1.0 (insilica@example.com)' 
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code == 200:
            data = response.json()
            return data['PropertyTable']['Properties'][0]['CanonicalSMILES']
        else:
            return None
    except Exception as e:
        return None

def build_brick():
    download_dir = "download"
    brick_dir = "brick"
    
    if not os.path.exists(brick_dir):
        os.makedirs(brick_dir)
    
    # Find the downloaded file
    files = [f for f in os.listdir(download_dir) if not f.startswith('.')]
    if not files:
        raise Exception("No downloaded files found")
    
    input_file = os.path.join(download_dir, files[0])
    
    if input_file.endswith('.csv'):
        df = pd.read_csv(input_file)
    elif input_file.endswith('.xlsx') or input_file.endswith('.xls'):
        df = pd.read_excel(input_file)
    else:
        try:
            df = pd.read_csv(input_file)
        except:
            raise Exception(f"Unsupported file format: {input_file}")
            
    # Clean column names
    df.columns = [c.lower().strip().replace(' ', '_').replace('-', '_') for c in df.columns]
    
    if 'unnamed:_0' in df.columns:
        df = df.drop(columns=['unnamed:_0'])
        
    print("Columns found:", df.columns.tolist())
    
    # Test one manual fetch
    test_drug = "Aspirin"
    print(f"Testing connectivity with {test_drug}...")
    test_smiles = get_smiles_from_pubchem(test_drug)
    print(f"Test result: {test_smiles}")
    
    if not test_smiles:
         print("Warning: Connectivity test failed. Skipping SMILES fetch.")
    else:
        if 'smiles' not in df.columns and 'generic_name' in df.columns:
            print("Fetching SMILES for drugs...")
            names = df['generic_name'].unique()
            
            # Simple cleaning for lookup
            # Many names are like "DRUG NAME".
            
            with ThreadPoolExecutor(max_workers=2) as executor:
                results = list(executor.map(get_smiles_from_pubchem, names))
                
            name_to_smiles = dict(zip(names, results))
            df['smiles'] = df['generic_name'].map(name_to_smiles)
            
            found_count = df['smiles'].notna().sum()
            print(f"Found SMILES for {found_count} out of {len(df)} records")

    for col in df.columns:
        if df[col].dtype == 'object':
            df[col] = df[col].astype(str)
            
    output_path = os.path.join(brick_dir, "data.parquet")
    df.to_parquet(output_path, index=False)
    print(f"Written {len(df)} records to {output_path}")

if __name__ == "__main__":
    build_brick()
