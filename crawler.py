import json
import os
import re
import time
from pathlib import Path

import requests
from bs4 import BeautifulSoup


IMAGES_DIR = Path("images")
IMAGES_DIR.mkdir(exist_ok=True)

SESSION = requests.Session()
SESSION.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9,zh-CN;q=0.8",
})


def _sanitize_filename(name: str) -> str:
    """替换非法字符，避免文件写入失败。"""
    cleaned = re.sub(r'[\\/:*?"<>|]', '_', name).strip()
    return cleaned or "image"


def download_image(name: str, url: str, folder: Path = IMAGES_DIR) -> None:
    """下载单张图片到本地。"""
    try:
        response = SESSION.get(url, stream=True, timeout=20)
        response.raise_for_status()
        filename = folder / f"{_sanitize_filename(name)}.jpg"
        with open(filename, "wb") as f:
            for chunk in response.iter_content(2048):
                f.write(chunk)
        print(f"成功下载: {name}")
    except Exception as e:
        print(f"下载失败 {name}: {e}")


def fetch_image_urls(query: str, limit: int = 3) -> list[str]:
    """使用 Bing 图片搜索抓取图片链接。"""
    search_url = "https://www.bing.com/images/search"
    params = {
        "q": query,
        "form": "HDRSC2",
        "first": "1",
        "tsc": "ImageBasicHover",
    }
    response = SESSION.get(search_url, params=params, timeout=20)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    image_urls: list[str] = []

    for anchor in soup.select("a.iusc"):
        meta_raw = anchor.get("m")
        if not meta_raw:
            continue
        try:
            meta = json.loads(meta_raw)
        except json.JSONDecodeError:
            continue
        murl = meta.get("murl")
        if murl:
            image_urls.append(murl)
        if len(image_urls) >= limit:
            break

    if len(image_urls) < limit:
        # 补充备用来源，避免 DOM 变动导致没有链接
        for img in soup.select("img.mimg"):
            src = img.get("data-src") or img.get("src")
            if src and src.startswith("http"):
                image_urls.append(src)
            if len(image_urls) >= limit:
                break

    return image_urls[:limit]


def search_and_download(name: str, max_images: int = 3) -> None:
    """搜索指定名字的图片并下载。"""
    query = f"{name} person photo"
    try:
        print(f"正在搜索 {name} 的图片...")
        image_urls = fetch_image_urls(query, max_images)
    except Exception as e:
        print(f"搜索失败 {name}: {e}")
        return

    if not image_urls:
        print(f"未找到 {name} 的图片结果")
        return

    for idx, url in enumerate(image_urls, start=1):
        display_name = f"{name}_{idx}"
        download_image(display_name, url)
        time.sleep(1)  # 避免触发风控


def main() -> None:
    names_file = Path("names.jsonl")
    if not names_file.exists():
        print("names.jsonl 文件不存在")
        return

    with names_file.open("r", encoding="utf-8") as f:
        for line in f:
            data = json.loads(line)
            name = data.get("name")
            if name:
                search_and_download(name)
                time.sleep(2)  # 礼貌爬取


if __name__ == "__main__":
    main()
