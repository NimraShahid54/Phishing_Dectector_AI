import pandas as pd

def standardize(df, file_name):
    # Detect URL column
    url_col = None
    for col in df.columns:
        if "url" in col.lower():
            url_col = col
            break

    if url_col is None:
        raise ValueError(f"No URL column found in {file_name}: {df.columns}")

    # Detect LABEL column
    label_col = None
    for col in df.columns:
        if col.lower() in ["label", "result", "class", "type", "status"]:
            label_col = col
            break

    if label_col is None:
        raise ValueError(f"No LABEL column found in {file_name}: {df.columns}")

    df = df[[url_col, label_col]]
    df.columns = ["url", "label"]

    return df


# Load CSV files
df1 = pd.read_csv("dataset/Dataset.csv")
df2 = pd.read_csv("dataset/Phishing URLs.csv")
df3 = pd.read_csv("dataset/PhiUSIIL_Phishing_URL_Dataset.csv")
df4 = pd.read_csv("dataset/URL dataset.csv")

# Standardize
df1 = standardize(df1, "Dataset.csv")
df2 = standardize(df2, "Phishing URLs.csv")
df3 = standardize(df3, "PhiUSIIL_Phishing_URL_Dataset.csv")
df4 = standardize(df4, "URL dataset.csv")

# Merge all
final_df = pd.concat([df1, df2, df3, df4], ignore_index=True)

# Normalize labels
final_df["label"] = final_df["label"].astype(str).str.lower()

final_df["label"] = final_df["label"].replace({
    "phishing": 1,
    "malicious": 1,
    "spam": 1,
    "1": 1,
    "legitimate": 0,
    "benign": 0,
    "safe": 0,
    "0": 0
})

# Drop invalid rows
final_df.dropna(inplace=True)
final_df = final_df[final_df["label"].isin([0, 1])]

# Remove duplicates
final_df.drop_duplicates(subset="url", inplace=True)

# Save final dataset
final_df.to_csv("dataset/final_phishing_urls.csv", index=False)

print("✅ Dataset merged successfully!")
print("\nLabel distribution:")
print(final_df["label"].value_counts())
