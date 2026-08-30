import os
import time
import requests

temples_list = {
    "nagara": [
        "Kandariya Mahadev Temple Khajuraho",
        "Sun Temple Konark",
        "Lingaraj Temple Bhubaneswar",
        "Jagannath Temple Puri",
        "Mukteshwar Temple Bhubaneswar",
        "Sun Temple Modhera Gujarat",
        "Kashi Vishwanath Temple Varanasi",
        "Birla Mandir New Delhi",
        "Birla Mandir Hyderabad",
        "Dashavatar Temple Deogarh"
    ],
    "dravida": [
        "Brihadeeshwara Temple Thanjavur",
        "Shore Temple Mahabalipuram",
        "Meenakshi Amman Temple Madurai",
        "Kailasanatha Temple Kanchipuram",
        "Gangaikondacholapuram Temple Tamil Nadu",
        "Airavatesvara Temple Kumbakonam",
        "Virupaksha Temple Hampi",
        "Ranganathaswamy Temple Srirangam",
        "Annamalaiyar Temple Tiruvannamalai",
        "Sri Venkateshwara Temple Tirumala"
    ],
    "vesara": [
        "Chennakeshava Temple Belur",
        "Hoysaleshwara Temple Halebidu",
        "Keshava Temple Somnathpur",
        "Mahadeva Temple Itagi",
        "Kasivisvesvara Temple Lakkundi",
        "Amrutheshwara Temple Amruthapura",
        "Doddabasappa Temple Dambal",
        "Parvathi Brahmeshwara Temple Kudli"
    ]
}

WIKIMEDIA_API = "https://commons.wikimedia.org/w/api.php"
OUTPUT_DIR = "raw"
IMAGES_PER_TEMPLE = 60

HEADERS = {
    "User-Agent": "TempleArchitectureClassifier/1.0 (kavithahaimakidambi0613@gmail.com)"
}


def get_slug(temple_name):
    return temple_name.lower().replace(" ", "-")


def check_valid_api_response(url, params):
    try:
        response = requests.get(
            url,
            headers=HEADERS,
            params=params,
            timeout=15
        )

        response.raise_for_status()

        return response.json()

    except requests.exceptions.Timeout:
        print("  request timed out")

    except requests.exceptions.RequestException as e:
        print(f"  network error: {e}")

    except ValueError:
        print("  Wikimedia returned invalid JSON")

    return None


def search_wikimedia(query, max_results=80):

    params = {
        "action": "query",
        "list": "search",
        "srsearch": query,
        "srnamespace": 6,
        "srlimit": max_results,
        "format": "json"
    }

    data = check_valid_api_response(
        WIKIMEDIA_API,
        params
    )

    if not data:
        return []

    results = data.get("query", {}).get("search", [])

    return [
        result["title"]
        for result in results
        if "title" in result
    ]


def get_img_urls(filenames):

    urls = []

    for i in range(0, len(filenames), 50):

        batch = filenames[i:i + 50]

        params = {
            "action": "query",
            "titles": "|".join(batch),
            "prop": "imageinfo",
            "iiprop": "url|mime",
            "format": "json"
        }

        data = check_valid_api_response(
            WIKIMEDIA_API,
            params
        )

        if not data:
            continue

        pages = data.get("query", {}).get("pages", {})

        for page in pages.values():

            imageinfo = page.get("imageinfo")

            if not imageinfo:
                continue

            info = imageinfo[0]

            mime = info.get("mime", "")

            if mime in ("image/jpeg", "image/png"):
                urls.append(info["url"])

    return urls


def download_images(urls, save_dir, slug, max_downloads):

    os.makedirs(save_dir, exist_ok=True)

    downloaded = 0

    for url in urls:

        if downloaded >= max_downloads:
            break

        lower_url = url.lower()

        if "jpeg" in lower_url or "jpg" in lower_url:
            ext = "jpg"
        elif "png" in lower_url:
            ext = "png"
        else:
            continue

        filename = f"{slug}_{downloaded + 1:03d}.{ext}"
        filepath = os.path.join(save_dir, filename)

        try:

            response = requests.get(
                url,
                headers=HEADERS,
                timeout=20
            )

            response.raise_for_status()

            with open(filepath, "wb") as f:
                f.write(response.content)

            downloaded += 1

            print(f"  saved: {filename}")

        except requests.exceptions.Timeout:
            print(f"  timeout: {url}")

        except requests.exceptions.RequestException as e:
            print(f"  failed: {e}")

        time.sleep(0.3)

    return downloaded


def collect_for_temple(temple_name, style):

    slug = get_slug(temple_name)

    save_dir = os.path.join(
        OUTPUT_DIR,
        style,
        slug
    )

    print(f"\nsearching: {temple_name}")

    # Don't make architectural keywords mandatory.
    filenames = search_wikimedia(
        temple_name,
        max_results=IMAGES_PER_TEMPLE + 30
    )

    if not filenames:

        print(
            f"  no Wikimedia results for {temple_name}"
        )

        return 0

    print(f"  found {len(filenames)} Wikimedia files")

    urls = get_img_urls(filenames)

    print(f"  found {len(urls)} usable images")

    count = download_images(
        urls,
        save_dir,
        slug,
        IMAGES_PER_TEMPLE
    )

    print(f"{count} images saved to {save_dir}")

    return count


# main

for style, temples in temples_list.items():

    print("\n" + "=" * 50)
    print(f"{style.upper()} temples")
    print("=" * 50)

    for temple in temples:

        collect_for_temple(
            temple,
            style
        )

        time.sleep(1)