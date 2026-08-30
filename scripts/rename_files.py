import os

root_dir = "raw"  # change if needed

for class_name in os.listdir(root_dir):
    class_path = os.path.join(root_dir, class_name)
    if not os.path.isdir(class_path):
        continue

    counter = 1
    for dirpath, dirnames, filenames in os.walk(class_path):
        for fname in sorted(filenames):
            ext = os.path.splitext(fname)[1].lower()
            old_path = os.path.join(dirpath, fname)
            new_name = f"{class_name.lower()}_{counter:03d}{ext}"
            new_path = os.path.join(class_path, new_name)
            os.rename(old_path, new_path)
            counter += 1

    print(f"{class_name}: renamed {counter - 1} files")