import os
import scipy.io
import pandas as pd
import mne
import numpy as np
import re
from tqdm.auto import tqdm

# --- Paths ---
ROOT_PATH = '/Users/flukinity/Desktop/KMU/Lab/Project/Projects/2026_eeg_pd_hjorth/data/interim/raw'
CONSOLIDATED_SAVE_PATH = os.path.join(ROOT_PATH, 'processed/master_eeg_data.pkl')
DATA_SOURCE_DIR = ROOT_PATH

os.makedirs(os.path.dirname(CONSOLIDATED_SAVE_PATH), exist_ok=True)

def extract_raw_data(file_path):
    ext = os.path.splitext(file_path)[1].lower()
    try:
        if ext == '.mat':
            mat = scipy.io.loadmat(file_path)
            eeg_struct = mat['EEG'][0, 0]
            data = eeg_struct['data']
            if data.ndim == 3: data = data.reshape(data.shape[0], -1)
            
            try:
                chanlocs = eeg_struct['chanlocs'][0]
                cols = [str(cloc['labels'][0]) for cloc in chanlocs]
            except:
                cols = [f'CH_{i}' for i in range(data.shape[0])]
            
            df = pd.DataFrame(data.T, columns=cols)
            if 'srate' in eeg_struct.dtype.names:
                df.insert(0, 'time', np.arange(len(df)) / float(eeg_struct['srate'][0,0]))
            return df
            
        elif ext == '.vhdr':
            # MNE reads .vhdr, which points to .eeg and .vmrk
            raw = mne.io.read_raw_brainvision(file_path, preload=True, verbose=False)
            df = raw.to_data_frame()
            # Convert time from ms to seconds for consistency with MAT logic
            if 'time' in df.columns:
                df['time'] = df['time'] / 1000.0
            return df
    except Exception as e:
        print(f'Error reading {os.path.basename(file_path)}: {e}')
        return None

def get_metadata(filename):
    subject_id = filename.replace('.mat', '').replace('.vhdr', '').replace('_cleaned', '')
    num_match = re.search(r'(\d+)', filename)
    subject_num = int(num_match.group(1)) if num_match else None

    if subject_num and (801 <= subject_num <= 829):
        category = 'PD'
    elif 'PD' in filename.upper():
        category = 'PD'
    else:
        category = 'Control'

    session = 'Rest' if 'REST' in filename.upper() else 'Task'
    return subject_id, category, session

# Execution
all_dfs = []
files_to_process = [f for f in os.listdir(DATA_SOURCE_DIR) if f.endswith(('.mat', '.vhdr'))]

print(f'Consolidating {len(files_to_process)} EEG recordings...')
for f in tqdm(files_to_process):
    f_path = os.path.join(DATA_SOURCE_DIR, f)
    df = extract_raw_data(f_path)
    if df is not None:
        sub_id, label, session = get_metadata(f)
        df['subject_id'] = sub_id
        df['label'] = label
        df['session'] = session
        all_dfs.append(df)

if all_dfs:
    # Merge using outer join to preserve all unique channels across sites
    master_df = pd.concat(all_dfs, axis=0, ignore_index=True, join='outer')
    master_df.to_pickle(CONSOLIDATED_SAVE_PATH)
    print(f'\n✅ Success! Master data saved to: {CONSOLIDATED_SAVE_PATH}')
    print(f'Final Master Shape: {master_df.shape}')
    
    print('\n--- Subject Summary ---')
    summary = master_df.groupby(['subject_id', 'label', 'session']).size().reset_index(name='Sample_Count')
    display(summary)
else:
    print('No data files were processed successfully.')