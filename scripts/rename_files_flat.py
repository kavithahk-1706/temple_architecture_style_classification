import os

root_dir = "raw"

for class_name in os.listdir(root_dir):
    class_path = os.path.join(root_dir, class_name)
    if not os.path.isdir(class_path):
        continue

    files = sorted(f for f in os.listdir(class_path)
                    if os.path.isfile(os.path.join(class_path, f)))

    # pass 1: rename to temp names to avoid collisions
    temp_names = []
    for i, fname in enumerate(files):
        ext = os.path.splitext(fname)[1].lower()
        temp_name = f"tmp_{i:04d}{ext}"
        os.rename(os.path.join(class_path, fname), os.path.join(class_path, temp_name))
        temp_names.append(temp_name)

    # pass 2: rename temp names to final sequential names
    for i, temp_name in enumerate(temp_names, start=1):
        ext = os.path.splitext(temp_name)[1].lower()
        final_name = f"{class_name.lower()}_{i:03d}{ext}"
        os.rename(os.path.join(class_path, temp_name), os.path.join(class_path, final_name))

    print(f"{class_name}: renumbered {len(temp_names)} files")