import pandas as pd
import re

def clean_rsa_phone(phone_val):
    # Convert to string and strip spaces
    phone_str = str(phone_val).strip()

    # 1. Removes all non-numeric characters such as (spaces, dashes, brackets, plus signs)
    cleaned = re.sub(r'\D', '', phone_str)

    # If the row was empty or invalid return None
    if not cleaned:
        return None, None

    # 2. Standardize prefixes
    # Case A: Starts with international prefix 27 (e.g., 27821234567)
    elif cleaned.startswith('27') and len(cleaned) == 11:
        domestic = '0' + cleaned[2:]
        international = '+' + cleaned

    # Case B: Starts with local leading zero (e.g., 0821234567)
    elif cleaned.startswith('0') and len(cleaned) ==10:
        domestic = cleaned
        international = '+27' + cleaned[1:]

    # Case C: Valid length but missing any prefix (e.g., 711234567)
    elif len(cleaned) == 9:
        domestic = '0' + cleaned
        international = '+27' + cleaned

    # Case D: Doesn't match expected lengths (currupt data)
    else:
        return "Invalid Lenght/Format", "Invalid Lenght/Format"

    return domestic, international


# ---- Apply the Function to the dataset ---- 

# Load the messy customer data
df = pd.read_csv('customers.csv')

# Apply the cleaning function and split the results into two new columns
cleaned_data = df['phone_raw'].apply(lambda x: pd.Series(clean_rsa_phone(x)))
df['phone_domestic'] = cleaned_data[0]
df['phone_international'] = cleaned_data[1]

# Save the newly cleaned dataset
df.to_csv('customers_cleaned.csv', index=False)

# Preview the results to confirm it worked
print(df[['phone_raw', 'phone_domestic', 'phone_international']].head(10))
