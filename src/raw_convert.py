import os
import scipy.io
import pandas as pd
import mne
import numpy as np

# --- 사용자 설정 (로컬 환경에 맞춰 수정하세요) ---
INPUT_DIR = '/Users/flukinity/Desktop/KMU/Lab/Project/Projects/2026_eeg_pd_hjorth/data/interim/raw/'           # 데이터 파일(.mat, .vhdr)이 있는 경로
OUTPUT_DIR = '/Users/flukinity/Desktop/KMU/Lab/Project/Projects/2026_eeg_pd_hjorth/data/interim/merge/'  # 변환된 파일을 저장할 경로
SCALE_FACTOR = 1        # Mat 파일의 ADC 값을 uV 단위 등으로 변환할 고정 계수
# ------------------------------------------

COMMON_CHANNELS = [
    'time', 'Fp1', 'Fz', 'F3', 'F7', 'FT9', 'FC5', 'FC1', 'C3', 'T7', 'TP9', 
    'CP5', 'CP1', 'P3', 'P7', 'O1', 'Oz', 'O2', 'P4', 'P8', 'TP10', 'CP6', 
    'CP2', 'C4', 'T8', 'FT10', 'FC6', 'FC2', 'F4', 'F8', 'Fp2', 'AF7', 'AF3', 
    'AFz', 'AF4', 'AF8', 'F5', 'F1', 'F2', 'F6', 'FT7', 'FC3', 'FCz', 'FC4', 
    'FT8', 'C5', 'C1', 'C2', 'C6', 'TP7', 'CP3', 'CPz', 'CP4', 'TP8', 'P5', 
    'P1', 'P2', 'P6', 'PO7', 'PO3', 'POz', 'PO4', 'PO8', 'CB1', 'CB2'
]

def extract_eeglab_data(mat_data):
    try:
        eeg_struct = mat_data['EEG'][0, 0]
        data = eeg_struct['data']
        if not isinstance(data, np.ndarray): return None
        if data.ndim == 3: data = data.reshape(data.shape[0], -1)

        chan_names = []
        try:
            chanlocs = eeg_struct['chanlocs'][0]
            for cloc in chanlocs:
                # 구조체에서 채널 이름 추출
                label = cloc['labels']
                name = str(label if not isinstance(label, np.ndarray) else label[0])
                if name == 'Pz': name = 'CPz'  # 채널명 통일
                chan_names.append(name)
        except:
            chan_names = [f'CH_{i}' for i in range(data.shape[0])]

        df = pd.DataFrame(data.T, columns=chan_names)

        # 샘플링 레이트를 이용한 시간축 생성
        try:
            srate = float(eeg_struct['srate'])
            df.insert(0, 'time', np.arange(len(df)) / srate)
        except: pass

        # 1. 컬럼 필터링 (공통 채널만 유지)
        existing_common = [c for c in COMMON_CHANNELS if c in df.columns]
        df = df[existing_common]

        # 2. 물리 단위 스케일 조정 (고정 계수 적용)
        for col in df.columns:
            if col != 'time':
                df[col] = df[col] * SCALE_FACTOR

        return df
    except Exception as e:
        print(f"EEGLAB extraction error: {e}")
        return None

def convert_mat_to_parquet(mat_file_path, output_dir):
    try:
        mat_data = scipy.io.loadmat(mat_file_path)
        file_name_base = os.path.basename(mat_file_path).replace('.mat', '')
        df = extract_eeglab_data(mat_data)
        if df is not None:
            output_path = os.path.join(output_dir, f"{file_name_base}_cleaned.parquet")
            df.to_parquet(output_path)
            print(f"[Success] Mat Converted: {file_name_base} -> {os.path.basename(output_path)}")
    except Exception as e:
        print(f"[Error] Processing Mat {mat_file_path}: {e}")

def convert_brainvision_to_parquet(vhdr_file_path, output_dir):
    try:
        raw = mne.io.read_raw_brainvision(vhdr_file_path, preload=True, verbose=False)
        df = raw.to_data_frame()
        
        # BrainVision에서도 공통 채널만 필터링
        existing_common = [c for c in COMMON_CHANNELS if c in df.columns]
        df = df[existing_common]
        
        file_name_base = os.path.basename(vhdr_file_path).replace('.vhdr', '')
        output_path = os.path.join(output_dir, f"{file_name_base}.parquet")
        df.to_parquet(output_path)
        print(f"[Success] BrainVision Converted: {file_name_base} -> {os.path.basename(output_path)}")
    except Exception as e:
        print(f"[Error] Processing BrainVision {vhdr_file_path}: {e}")

if __name__ == '__main__':
    if not os.path.exists(OUTPUT_DIR): 
        os.makedirs(OUTPUT_DIR)
        print(f"Created directory: {OUTPUT_DIR}")
        
    print("Starting conversion process...\n")
    for f in os.listdir(INPUT_DIR):
        f_path = os.path.join(INPUT_DIR, f)
        if f.endswith('.mat'): 
            convert_mat_to_parquet(f_path, OUTPUT_DIR)
        elif f.endswith('.vhdr'): 
            convert_brainvision_to_parquet(f_path, OUTPUT_DIR)
            
    print(f"\nAll tasks completed. Results saved in: {OUTPUT_DIR}")
    print(f"Applied scale factor for Mat files: {SCALE_FACTOR}")