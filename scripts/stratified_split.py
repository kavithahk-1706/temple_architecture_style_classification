import os
import shutil
from sklearn.model_selection import train_test_split

raw_dir = "raw"
output_dirs = {"train": "train", "val": "val", "test": "test"}

# split ratios — adjust if you want different proportions
train_ratio = 0.70
val_ratio = 0.20
test_ratio = 0.10 # should sum to 1.0 with the above

for class_name in os.listdir(raw_dir):
    class_path = os.path.join(raw_dir, class_name)
    if not os.path.isdir(class_path):
        continue

    files = sorted(f for f in os.listdir(class_path)
                    if os.path.isfile(os.path.join(class_path, f)))

    # first split: train vs (val+test)
    train_files, temp_files = train_test_split(
        files, train_size=train_ratio, random_state=42
    )

    # second split: val vs test, out of the leftover chunk
    relative_val_size = val_ratio / (val_ratio + test_ratio)
    val_files, test_files = train_test_split(
        temp_files, train_size=relative_val_size, random_state=42
    )

    split_map = {"train": train_files, "val": val_files, "test": test_files}

    for split_name, split_files in split_map.items():
        dest_dir = os.path.join(output_dirs[split_name], class_name)
        os.makedirs(dest_dir, exist_ok=True)
        for fname in split_files:
            src = os.path.join(class_path, fname)
            dst = os.path.join(dest_dir, fname)
            shutil.copy2(src, dst)

    print(f"{class_name}: train={len(train_files)}, val={len(val_files)}, test={len(test_files)}")