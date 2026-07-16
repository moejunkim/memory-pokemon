#!/usr/bin/env python3
"""Pokemon image lookup and local cache for the desktop widget."""
import os
import tempfile
import time
import urllib.error
import urllib.request

POKEDEX_IMAGE_BASE = "https://data1.pokemonkorea.co.kr/newdata/pokedex/mid"
MIN_POKEMON_NO = 1
MAX_POKEMON_NO = 100
USER_AGENT = "Mozilla/5.0 (compatible; MemoryPokemon/1.0)"
PNG_HEADER = b"\x89PNG\r\n\x1a\n"


def pokemon_no_from_percent(percent):
    try:
        number = int(round(float(percent)))
    except (TypeError, ValueError):
        number = MIN_POKEMON_NO
    return max(MIN_POKEMON_NO, min(MAX_POKEMON_NO, number))


def pokemon_image_url(number):
    return f"{POKEDEX_IMAGE_BASE}/{number:04d}01.png"


def pokemon_image_urls(number):
    primary = pokemon_image_url(number)
    return [primary, primary.replace("https://", "http://", 1)]


def pokemon_label(number):
    return f"No.{number:04d}"


def cache_dir(app_dir):
    return os.path.join(app_dir, "pokemon_cache")


def cached_image_path(app_dir, number):
    return os.path.join(cache_dir(app_dir), f"pokemon_{number:04d}.png")


def get_pokemon_image_path(app_dir, number, timeout=3.0):
    path = cached_image_path(app_dir, number)
    if _is_png(path):
        return path

    os.makedirs(os.path.dirname(path), exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=f"pokemon_{number:04d}_", suffix=".png",
                              dir=os.path.dirname(path))
    os.close(fd)
    try:
        data = _download_png(pokemon_image_urls(number), timeout)
        with open(tmp, "wb") as f:
            f.write(data)
        os.replace(tmp, path)
    except (OSError, urllib.error.URLError, ValueError):
        try:
            os.remove(tmp)
        except OSError:
            pass
    return path if _is_png(path) else None


def _download_png(urls, timeout):
    last_error = None
    for attempt in range(6):
        for url in urls:
            for downloader in (_download_with_requests, _download_with_urllib):
                try:
                    data = downloader(url, timeout)
                    if data.startswith(PNG_HEADER):
                        return data
                    raise ValueError("downloaded file is not a PNG")
                except Exception as exc:
                    last_error = exc
        if attempt < 5:
            time.sleep(0.2)
    if isinstance(last_error, urllib.error.URLError):
        raise last_error
    raise ValueError(str(last_error) if last_error else "download failed")


def _download_with_requests(url, timeout):
    try:
        import requests
    except ImportError as exc:
        raise ValueError("requests is not installed") from exc
    response = requests.get(url, timeout=timeout, headers={"User-Agent": USER_AGENT}, allow_redirects=True)
    response.raise_for_status()
    return response.content


def _download_with_urllib(url, timeout):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return response.read()


def _is_png(path):
    try:
        with open(path, "rb") as f:
            return f.read(len(PNG_HEADER)) == PNG_HEADER
    except OSError:
        return False
