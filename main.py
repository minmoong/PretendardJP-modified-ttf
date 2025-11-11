import os
import re
from concurrent.futures import ProcessPoolExecutor
from fontTools.ttx import main as ttx_main

BASE_DIR = "./font/PretendardJP-1.3.9/public/static/alternative"
BUILD_DIR = "./build"
SEARCH_PATTERN = "PretendardJP-"
OLD_VALUE = '<ulCodePageRange1 value="00100000 00000010 00000001 10011111"/>'
NEW_VALUE = '<ulCodePageRange1 value="11100000 00111010 00000001 10011111"/>'


def convert_ttf_to_ttx(ttf_path):
    print(f"[+] Decompiling: {os.path.basename(ttf_path)}")
    ttx_main(["-f", "-q", ttf_path])  # -f: overwrite, -q: quiet


def modify_ttx_file(ttx_path):
    with open(ttx_path, "r", encoding="utf-8") as f:
        content = f.read()

    new_content, count = re.subn(
        re.escape(OLD_VALUE), NEW_VALUE, content
    )

    if count == 0:
        print(
            f"[!] No matching <ulCodePageRange1> found in {os.path.basename(ttx_path)}")
    else:
        print(
            f"[+] Modified <ulCodePageRange1> in {os.path.basename(ttx_path)}")

    with open(ttx_path, "w", encoding="utf-8") as f:
        f.write(new_content)


def convert_ttx_to_ttf(ttx_path, output_ttf_path):
    print(f"[+] Compiling to: {output_ttf_path}")
    # -f: overwrite, -q: quiet, -o: output
    ttx_main(["-f", "-q", "-o", output_ttf_path, ttx_path])


def process_font(file):
    ttf_path = os.path.join(BASE_DIR, file)
    ttx_path = os.path.splitext(ttf_path)[0] + ".ttx"
    ouput_ttf_path = os.path.join(BUILD_DIR, file)

    convert_ttf_to_ttx(ttf_path)
    modify_ttx_file(ttx_path)
    convert_ttx_to_ttf(ttx_path, ouput_ttf_path)

    if os.path.exists(ttx_path):
        os.remove(ttx_path)
        print(f"[+] Deleted temporary {os.path.basename(ttx_path)}")

    print(f"[+] Done processing {file}")


def main():
    os.makedirs(BUILD_DIR, exist_ok=True)

    fonts = [
        f for f in os.listdir(BASE_DIR)
        if f.startswith(SEARCH_PATTERN) and f.endswith(".ttf")
    ]

    print(f"[+] Found {len(fonts)} font files to process.")

    with ProcessPoolExecutor() as executor:
        executor.map(process_font, fonts)


if __name__ == "__main__":
    main()
