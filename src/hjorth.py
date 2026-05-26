import os
import pandas as pd
import numpy as np

def calculate_hjorth(data):
    # Activity: Variance of the signal
    activity = np.var(data)

    # Mobility: Standard deviation of the first derivative / Standard deviation of signal
    d1 = np.diff(data)
    mobility = np.sqrt(np.var(d1) / (activity + 1e-9))

    # Complexity: Mobility of the first derivative / Mobility of signal
    d2 = np.diff(d1)
    mobility_d1 = np.sqrt(np.var(d2) / (np.var(d1) + 1e-9))
    complexity = mobility_d1 / (mobility + 1e-9)

    return activity, mobility, complexity

if __name__ == '__main__':
    # ==========================================================
    # [경로 설정]
    # ==========================================================
    input_dir = 'Projects/2026_eeg_pd_hjorth/data/interim/preprocessed'  # 전처리가 완료된 데이터 폴더
    features_dir = 'Projects/2026_eeg_pd_hjorth/data/processed/hjorth'        # 최종 추출된 특징(csv)이 저장될 폴더
    # ==========================================================

    os.makedirs(features_dir, exist_ok=True)

    all_files = [f for f in os.listdir(input_dir) if f.endswith('.parquet')]
    all_features = []

    if not all_files:
        print(f'No preprocessed files found in {input_dir}')
    else:
        print(f'Extracting features from {len(all_files)} files...')
        for file_name in all_files:
            try:
                df = pd.read_parquet(os.path.join(input_dir, file_name))
                file_features = {'file_name': file_name, 'label': 'PD' if file_name.startswith('PD') else 'Control'}

                for col in df.columns:
                    act, mob, com = calculate_hjorth(df[col].values)
                    file_features[f'{col}_activity'] = act
                    file_features[f'{col}_mobility'] = mob
                    file_features[f'{col}_complexity'] = com

                all_features.append(file_features)
            except Exception as e:
                print(f'Error processing {file_name}: {e}')

        # Convert to DataFrame and save directly to the features directory
        hjorth_df = pd.DataFrame(all_features)
        output_path = os.path.join(features_dir, 'hjorth_features.csv')
        hjorth_df.to_csv(output_path, index=False)

        print(f'\nExtraction complete. Features saved at: {output_path}')