import requests
import os
import json

def download_data():
    record_id = "14042913"
    api_url = f"https://zenodo.org/api/records/{record_id}"
    download_dir = "download"
    
    if not os.path.exists(download_dir):
        os.makedirs(download_dir)
    
    print(f"Fetching metadata from {api_url}")
    response = requests.get(api_url)
    response.raise_for_status()
    data = response.json()
    
    files = data.get('files', [])
    if not files:
        raise Exception("No files found in Zenodo record")
        
    # Prefer csv or xlsx
    target_file = None
    for f in files:
        if f['key'].endswith('.csv') or f['key'].endswith('.xlsx'):
            target_file = f
            break
    
    if not target_file:
        target_file = files[0]
        
    file_url = target_file['links']['self']
    filename = target_file['key']
    output_path = os.path.join(download_dir, filename)
    
    print(f"Downloading {filename} from {file_url}")
    
    with requests.get(file_url, stream=True) as r:
        r.raise_for_status()
        with open(output_path, 'wb') as f:
            for chunk in r.iter_content(chunk_size=8192):
                f.write(chunk)
                
    print(f"Downloaded to {output_path}")

if __name__ == "__main__":
    download_data()
