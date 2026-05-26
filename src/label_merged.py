import os
import shutil
import re

# --- [설정] ---
SOURCE_DIRECTORY = '/Users/flukinity/Desktop/KMU/Lab/Project/Projects/2026_eeg_pd_hjorth/data/interim/merge'
# 변경: TARGET_DIRECTORY 대신 BASE_TARGET_DIRECTORY를 사용하여 test_label과 train_label 경로 설정
BASE_TARGET_DIRECTORY = '/Users/flukinity/Desktop/KMU/Lab/Project/Projects/2026_eeg_pd_hjorth/data/interim'
TEST_TARGET_DIRECTORY = os.path.join(BASE_TARGET_DIRECTORY, 'test_label')
TRAIN_TARGET_DIRECTORY = os.path.join(BASE_TARGET_DIRECTORY, 'train_label')
# --------------

def process_files():
    """
    소스 디렉토리의 파일을 직접 스캔하여 필터링 및 이름 변경을 수행합니다.
    'REST'가 포함된 파일은 test_label 폴더에, 나머지는 train_label 폴더에 저장합니다.
    """
    # test_label 폴더 생성
    if not os.path.exists(TEST_TARGET_DIRECTORY):
        os.makedirs(TEST_TARGET_DIRECTORY)
        print(f"'{TEST_TARGET_DIRECTORY}' 폴더를 생성했습니다.")
    
    # train_label 폴더 생성
    if not os.path.exists(TRAIN_TARGET_DIRECTORY):
        os.makedirs(TRAIN_TARGET_DIRECTORY)
        print(f"'{TRAIN_TARGET_DIRECTORY}' 폴더를 생성했습니다.")

    if not os.path.exists(SOURCE_DIRECTORY):
        print(f"오류: '{SOURCE_DIRECTORY}' 폴더를 찾을 수 없습니다.")
        return

    # 1. 파일 목록 가져오기
    all_files = sorted(os.listdir(SOURCE_DIRECTORY))

    # 2. 우선순위 정렬: '_cleaned' 포함 파일을 우선 배치하여 앞 순번 부여
    # ('_cleaned'가 포함되지 않은 경우 True(1)가 되어 정렬 시 뒤로 밀림)
    all_files.sort(key=lambda x: ('_cleaned' not in x, x))

    pd_count_train = 0
    control_count_train = 0
    pd_count_test = 0
    control_count_test = 0
    success_count = 0

    print(f"--- 파일 처리 시작 ({SOURCE_DIRECTORY} -> {TRAIN_TARGET_DIRECTORY}, {TEST_TARGET_DIRECTORY}) ---")

    for filename in all_files:
        if not filename.endswith('.parquet'): continue

        # 제외 조건: 2_PD 포함 파일 또는 REST1_cleaned 포함 파일
        if re.search(r'2_PD', filename): continue
        if 'REST1_cleaned' in filename: continue

        category = None

        # 분류 로직
        num_match = re.match(r'^(\d+)', filename)
        if num_match and 'REST_cleaned' in filename:
            file_num = int(num_match.group(1))
            category = "PD" if 801 <= file_num <= 829 else "Control"
        elif filename.upper().startswith("PD"):
            category = "PD"
        elif filename.upper().startswith("CONTROL"):
            category = "Control"
        else:
            continue # 카테고리를 결정할 수 없으면 파일 건너뛰기

        target_dir = ""
        # 'REST' 포함 여부에 따라 대상 디렉토리 결정
        if 'REST' in filename:
            target_dir = TEST_TARGET_DIRECTORY
            if category == "PD":
                pd_count_test += 1
                idx = pd_count_test
            else: # Control
                control_count_test += 1
                idx = control_count_test
        else:
            target_dir = TRAIN_TARGET_DIRECTORY
            if category == "PD":
                pd_count_train += 1
                idx = pd_count_train
            else: # Control
                control_count_train += 1
                idx = control_count_train

        new_filename = f"{category}_{idx:02d}.parquet"
        src_path = os.path.join(SOURCE_DIRECTORY, filename)
        dest_path = os.path.join(target_dir, new_filename)

        try:
            shutil.copy2(src_path, dest_path)
            success_count += 1
        except Exception as e:
            print(f"오류 발생 ({filename}): {e}")

    print(f"\n작업 완료!")
    print(f"- 학습용 PD 파일: {pd_count_train}개")
    print(f"- 학습용 Control 파일: {control_count_train}개")
    print(f"- 테스트용 PD 파일: {pd_count_test}개")
    print(f"- 테스트용 Control 파일: {control_count_test}개")
    print(f"- 실제 복사 성공: {success_count}개")

if __name__ == "__main__":
    process_files()