import json

endpoints = [
    ("cardiotoxicity", "Cardiotoxicity", "Heart toxicity"),
    ("dermatologicaltoxicity", "Dermatological Toxicity", "Skin toxicity"),
    ("hematologicaltoxicity", "Hematological Toxicity", "Blood toxicity"),
    ("infertility", "Infertility", "Reproductive toxicity/Infertility"),
    ("livertoxicity", "Liver Toxicity", "Hepatotoxicity"),
    ("ototoxicity", "Ototoxicity", "Ear/Hearing toxicity"),
    ("pulmonarytoxicity", "Pulmonary Toxicity", "Lung/Respiratory toxicity"),
    ("renaltoxicity", "Renal Toxicity", "Kidney/Nephrotoxicity")
]

columns = [
    {
        "name": "generic_name",
        "titles": "Generic Name",
        "dc:description": "Generic name of the FDA-approved drug",
        "datatype": "string"
    }
]

for key, title, desc in endpoints:
    columns.append({
        "name": f"{key}_reasoning",
        "titles": f"{title} Reasoning",
        "dc:description": f"Explanation/Reasoning for {desc} classification extracted from label",
        "datatype": "string"
    })
    columns.append({
        "name": f"{key}_ternary_rating",
        "titles": f"{title} Ternary Rating",
        "dc:description": f"Ternary rating for {desc} (e.g., High, Medium, Low/None)",
        "datatype": "string"
    })
    columns.append({
        "name": f"{key}_binary_rating",
        "titles": f"{title} Binary Rating",
        "dc:description": f"Binary rating for {desc} (1=Toxic, 0=Non-toxic)",
        "datatype": "string" # It was object/int in dataframe but we cast to string in build
    })

datapackage = {
  "@context": "http://www.w3.org/ns/csvw",
  "tables": [{
    "url": "brick/data.parquet",
    "tableSchema": {
      "columns": columns,
      "primaryKey": "generic_name",
      "aboutUrl": "{generic_name}"
    }
  }],
  "dc:conformsTo": "http://www.w3.org/ns/csvw"
}

import os
with open(".bb/datapackage.json", "w") as f:
    json.dump(datapackage, f, indent=2)
