from ddgs import DDGS
import requests
import os
import time
from urllib.parse import urlparse

IMAGES_PER_TEMPLE = {
    "dravida": 7,   # need 13, buffer for ~2x filtering
    "nagara": 4,    # need 7
      # need 25, needs the most buffer since it's been trailing all along
}

OUTPUT_DIR = "staging_review"

RESULTS_PER_QUERY = 100


temples_to_crawl = {

   
    "dravida": [
        "Brihadeeshwara Temple Thanjavur",
        "Ranganathaswamy Temple Srirangam",
        "Lakshmi Narasimha Swamy Temple Mangalagiri"
    ],

    "nagara": [
        "Kandariya Mahadev Temple Khajuraho",
        "Sun Temple Konark",
        "Lingaraj Temple Bhubaneswar"
    ]
}



style_keywords = {


    "dravida":
        "gopuram exterior architecture temple monument",

    "nagara":
        "shikhara exterior architecture temple monument"
}


blocked_domains = {

    # Stock photography
    "shutterstock.com",
    "istockphoto.com",
    "gettyimages.com",
    "alamy.com",
    "dreamstime.com",
    "depositphotos.com",
    "adobe.com",
    "stock.adobe.com",
    "123rf.com",
    "freepik.com",
    "vecteezy.com",
    "canstockphoto.com",
    "bigstockphoto.com",

    # Other common commercial image sources
    "alamyimages.com",
    "agefotostock.com",
    "imagebroker.com"
    
}


def is_blocked_domain(url):

    try:
        domain = urlparse(url).netloc.lower()

        for blocked in blocked_domains:

            if blocked in domain:
                return True

    except Exception:
        return True

    return False



def get_extension(url):

    url_lower = url.lower()

    if ".png" in url_lower:
        return "png"

    if ".webp" in url_lower:
        return "webp"

    return "jpg"



def crawl_temple(
    temple_name,
    style,
    save_dir,
    max_images=60
):

    os.makedirs(save_dir, exist_ok=True)

    keyword = style_keywords[style]

    # Multiple queries give us more variety.
    queries = [

        # Main search
        f"{temple_name} {keyword}",

        # Bias toward Wikimedia
        f"{temple_name} {keyword} Wikimedia Commons",

        # Bias toward encyclopedic / heritage sources
        f"{temple_name} {keyword} Wikipedia heritage",

        # Architectural terminology
        f"{temple_name} {style} architecture exterior",

    ]

    downloaded = 0

    seen_urls = set()

    print("\n")
    print("=" * 70)
    print(f"TEMPLE: {temple_name}")
    print(f"STYLE : {style}")
    print("=" * 70)




    for query in queries:

        if downloaded >= max_images:
            break

        print("\n")
        print(f"SEARCHING:")
        print(query)
        print("-" * 70)


        try:

            results = DDGS().images(
                query,
                max_results=RESULTS_PER_QUERY
            )

        except Exception as e:

            print(f"SEARCH FAILED: {e}")
            continue


        for result in results:

            if downloaded >= max_images:
                break


            url = result.get("image")

            if not url:
                print("  skipped: no image URL")
                continue


       

            if url in seen_urls:
                print("  skipped: duplicate URL")
                continue

            seen_urls.add(url)



            if is_blocked_domain(url):

                domain = urlparse(url).netloc

                print(
                    f"  skipped stock source: {domain}"
                )

                continue




            slug = (
                temple_name
                .lower()
                .replace(" ", "_")
                .replace("/", "_")
            )

            ext = get_extension(url)

            filepath = os.path.join(
                save_dir,
                f"{slug}_{downloaded + 1:03d}.{ext}"
            )



            print(
                f"  downloading "
                f"[{downloaded + 1}/{max_images}]"
            )

            try:

                response = requests.get(
                    url,
                    timeout=10,
                    headers={
                        "User-Agent":
                            "Mozilla/5.0 "
                            "(Windows NT 10.0; Win64; x64) "
                            "AppleWebKit/537.36 "
                            "Chrome/131.0 Safari/537.36"
                    }
                )


        

                if response.status_code != 200:

                    print(
                        f"    failed: "
                        f"HTTP {response.status_code}"
                    )

                    continue


           
                content_type = response.headers.get(
                    "Content-Type",
                    ""
                ).lower()


                if not content_type.startswith("image/"):

                    print(
                        f"    skipped: "
                        f"not an image "
                        f"({content_type})"
                    )

                    continue


       

                with open(filepath, "wb") as f:

                    f.write(response.content)


                downloaded += 1

                print(
                    f"    SAVED: {filepath}"
                )


            except Exception as e:

                print(
                    f"    download failed: {e}"
                )


            time.sleep(0.3)



    print("\n")
    print("-" * 70)
    print(f"FINISHED: {temple_name}")
    print(
        f"Downloaded: {downloaded}/{max_images}"
    )

    if downloaded < max_images:

        print(
            f"WARNING: only got "
            f"{downloaded} usable images"
        )

    print("-" * 70)


print("\n")
print("=" * 70)
print("TEMPLE ARCHITECTURE DATASET CRAWLER")
print("=" * 70)

print(
    f"Target: {IMAGES_PER_TEMPLE} images per temple"
)

print(
    f"Output: {OUTPUT_DIR}"
)

print("=" * 70)


for style, temples in temples_to_crawl.items():

    print("\n\n")
    print("#" * 70)
    print(f"STYLE: {style.upper()}")
    print("#" * 70)


    for temple in temples:

        save_dir = os.path.join(
            OUTPUT_DIR,
            style,
            temple.lower()
                .replace(" ", "_")
                .replace("/", "_")
        )


        crawl_temple(
            temple_name=temple,
            style=style,
            save_dir=save_dir,
            max_images=IMAGES_PER_TEMPLE[style]
        )




print("\n")
print("=" * 70)
print("ALL TEMPLES FINISHED")
print("=" * 70)