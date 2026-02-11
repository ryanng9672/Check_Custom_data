import pandas as pd
import re

df = pd.read_csv('Switch_Circuit Breaker_09_02_26.csv')
df_filtered = df[~df['Alias'].str.contains('VS', na=False)].copy()
df_filtered = df_filtered.reset_index(drop=True) 

def check_and_fix_circuit(row):
    name_prefix = str(row['Name'])[:6].strip() if pd.notna(row['Name']) else ''
    circuit = str(row['Circuit']).strip() if pd.notna(row['Circuit']) else ''
    if name_prefix != circuit:
        return name_prefix
    else:
        return circuit
df_filtered['FIX_Circuit'] = df_filtered.apply(check_and_fix_circuit, axis=1)


def extract_name_content(name):
    if pd.notna(name):
        name_str = str(name)
        if len(name_str) < 67:
            extracted = name_str[26:]
        else:
            extracted = name_str[26:67]
        cleaned = extracted.strip()
        return cleaned
    return ''


def remove_pnl_pattern(text):
    if pd.notna(text):
        text = str(text)
        text = re.sub(r'\(PNL\s*[\dA-Z]+\)', '', text, flags=re.IGNORECASE)
        text = re.sub(r'\bPNL\s*[\dA-Z]+\b', '', text, flags=re.IGNORECASE)
        text = re.sub(r'\s+', ' ', text).strip()
        return text
    return ''


def remove_specific_patterns(text):
    if pd.notna(text):
        text = str(text)
        text = re.sub(r'\(\s*P\d+\s*\)', '', text, flags=re.IGNORECASE)
        text = re.sub(r'\bC\d+\s*', '', text)
        text = re.sub(r'\s+', ' ', text).strip()
        return text
    return ''

def normalize_text(text):
    if pd.notna(text):
        text = str(text)
        text = text.replace('#', '')
        text = re.sub(r'\(\s*\)', '', text)
        text = re.sub(r'\s+', '', text)
        return text
    return ''


def compare_name_with_clp(row):
    name_content = extract_name_content(row['Name'])
    circuit_clp = str(row['Circuit CLP']).strip() if pd.notna(row['Circuit CLP']) else ''
    name_cleaned = remove_pnl_pattern(name_content)
    clp_cleaned = remove_pnl_pattern(circuit_clp)
    name_cleaned = remove_specific_patterns(name_cleaned)
    clp_cleaned = remove_specific_patterns(clp_cleaned)
    name_normalized = normalize_text(name_cleaned)
    clp_normalized = normalize_text(clp_cleaned)
    is_match = name_normalized.upper() == clp_normalized.upper()
    return {
        'Name_Extracted': name_content,
        'Name_Cleaned': name_normalized,
        'CLP_Cleaned': clp_normalized,
        'Match': is_match
    }
comparison_results = df_filtered.apply(compare_name_with_clp, axis=1, result_type='expand')

df_result = pd.concat([df_filtered, comparison_results], axis=1)

df_problems = df_result[df_result['Match'] == False].copy()

df_problems_selected = df_problems[['Alias', 'Name', 'Circuit', 'FIX_Circuit', 'Circuit CLP', 
                                     'Container', 'Name_Extracted', 'Name_Cleaned', 'CLP_Cleaned', 'Match']]
df_problems_selected.to_csv('Check_Custom_data.csv', index=False, encoding='utf-8-sig')
 