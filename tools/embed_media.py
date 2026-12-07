#!/usr/bin/env python3
"""Embed the optional zenit-media skills (HyperFrames, Apache-2.0) into a staged Zenit plugin folder.

Used by tools/package.sh (Claude ZIP) and tools/build_chatgpt.sh (ChatGPT ZIP) so a single ZIP carries everything.
Files are copied byte-for-byte (no term conversion) together with their licence, checksum list and notices.
Usage: python3 tools/embed_media.py <staged plugin dir>
Exit: 0 ok, 1 name collision or missing source, 2 usage error.
"""
import os
import shutil
import sys

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEDIA = os.path.join(KOK, "plugins", "zenit-media")
ATLA_AD = {".DS_Store", "__pycache__", ".pytest_cache", "tests", "exams"}


def atla(_dizin, adlar):
    return [a for a in adlar if a in ATLA_AD or a.endswith((".pyc", "_test.py"))]


def main(argv):
    if len(argv) != 2 or not os.path.isdir(argv[1]):
        print("kullanım: embed_media.py <hazırlanmış eklenti klasörü>")
        return 2
    hedef = argv[1]
    kaynak_beceri = os.path.join(MEDIA, "skills")
    if not os.path.isdir(kaynak_beceri):
        print("HATA: zenit-media becerileri yok: " + kaynak_beceri)
        return 1
    os.makedirs(os.path.join(hedef, "skills"), exist_ok=True)
    adlar = sorted(os.listdir(kaynak_beceri))
    for ad in adlar:
        if ad.startswith("."):
            continue
        h = os.path.join(hedef, "skills", ad)
        if os.path.exists(h):
            print("HATA: beceri adı çakışıyor: skills/" + ad)
            return 1
        shutil.copytree(os.path.join(kaynak_beceri, ad), h, ignore=atla)
    lis = os.path.join(MEDIA, "licenses")
    if os.path.isdir(lis):
        os.makedirs(os.path.join(hedef, "licenses"), exist_ok=True)
        for ad in os.listdir(lis):
            h = os.path.join(hedef, "licenses", ad)
            if os.path.exists(h):
                print("HATA: lisans dosyası çakışıyor: licenses/" + ad)
                return 1
            shutil.copy2(os.path.join(lis, ad), h)
        imza = os.path.join(hedef, "licenses", "hyperframes.sha256")
        if os.path.isfile(imza):
            satirlar = open(imza, encoding="utf-8").read().splitlines()
            kalan = [s for s in satirlar if s.strip() and os.path.isfile(os.path.join(hedef, s.split(None, 1)[1].strip()))]
            open(imza, "w", encoding="utf-8", newline="\n").write("\n".join(kalan) + "\n")
    notlar = os.path.join(MEDIA, "THIRD_PARTY_NOTICES.md")
    if os.path.isfile(notlar):
        h = os.path.join(hedef, "THIRD_PARTY_NOTICES.md")
        ek = open(notlar, encoding="utf-8").read()
        if os.path.isfile(h):
            ek = open(h, encoding="utf-8").read().rstrip("\n") + "\n\n" + ek
        open(h, "w", encoding="utf-8", newline="\n").write(ek)
    print("zenit-media gömüldü: %d beceri (%s)" % (len(adlar), ", ".join(adlar)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
