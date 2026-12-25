"""Downloads the face and mask models into models/ and verifies them."""

import hashlib
from pathlib import Path
from urllib.request import urlopen

SOURCE = (
    "https://raw.githubusercontent.com/balajisrinivas/Face-Mask-Detection/"
    "3ba9a99884732b94ccefb0ead390bb19163c98a8/"
)
FOLDER = Path(__file__).parent / "models"
# Local name: (path in the source repository, SHA-256)
FILES = {
    "mask_detector.h5": (
        "mask_detector.model",
        "8663ca6e022433bd0f32ab005b87eba46dfa143c31a2090c090f7ed2cb54ec47",
    ),
    "face_detector.prototxt": (
        "face_detector/deploy.prototxt",
        "f62621cac923d6f37bd669298c428bb7ee72233b5f8c3389bb893e35ebbcf795",
    ),
    "face_detector.caffemodel": (
        "face_detector/res10_300x300_ssd_iter_140000.caffemodel",
        "2a56a11a57a4a295956b0660b4a3d76bbdca2206c4961cea8efe7d95c7cb2f2d",
    ),
}


def matches(content, digest):
    return hashlib.sha256(content).hexdigest() == digest


def main():
    FOLDER.mkdir(exist_ok=True)
    for name, (path, digest) in FILES.items():
        target = FOLDER / name
        if target.exists() and matches(target.read_bytes(), digest):
            print(f"{name}: already downloaded")
            continue
        print(f"{name}: downloading")
        with urlopen(SOURCE + path, timeout=60) as response:
            content = response.read()
        if not matches(content, digest):
            raise SystemExit(f"{name}: the downloaded file does not match its checksum")
        target.write_bytes(content)
    print("Models are ready.")


if __name__ == "__main__":
    main()
