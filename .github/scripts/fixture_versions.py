"""Preview the next fixture release, or publish it with --publish."""

import argparse
import json
import re
import subprocess


CALIBRATION = "CaptureCardCalibration/"
LABELS = CALIBRATION + "test_image_labels.json"
TRANSFORMS = CALIBRATION + "color_profile_to_transform.json"
STABLE_TAG = re.compile(r"v[1-9][0-9]*(?:\.(?:0|[1-9][0-9]*)){2}")


def git(*args):
    return subprocess.check_output(["git", *args]).decode("utf-8")


def version_bump(previous, labels):
    # A rename must count as a removal even when the image bytes are identical.
    changes = git("diff", "--no-renames", "--name-status", "-z", previous, "HEAD").split("\0")
    added = set()
    for status, path in zip(changes[::2], changes[1::2]):
        if path == LABELS or path.startswith(".github/") or path.endswith((".md", ".gitignore")):
            continue
        if path.startswith(CALIBRATION) and path.endswith((".py", "/requirements.txt")):
            continue
        if status != "A" or (path.startswith(CALIBRATION) and path.endswith(".json")):
            return "major"
        added.add(path)

    # A label can enable distortion tests even for a previously unlabeled image.
    old_labels = json.loads(git("show", f"{previous}:{LABELS}"))
    if old_labels.items() - labels.items():
        return "major"
    new_labels = labels.keys() - old_labels.keys()
    if new_labels - added:
        return "major"
    return "minor" if added else "patch"


def next_tag():
    """Return the tag for HEAD, or None if it is already released."""
    labels = json.loads(git("show", f"HEAD:{LABELS}"))
    transforms = json.loads(git("show", f"HEAD:{TRANSFORMS}"))
    # SerialPrograms loads the entire label map, including images it doesn't use yet.
    for path, label in labels.items():
        if label != "Unknown" and label not in transforms:
            raise ValueError(f"{path} has no transform for label {label!r}")

    tags = git("tag", "--sort=-version:refname", "--list", "v*").splitlines()
    previous = next((tag for tag in tags if STABLE_TAG.fullmatch(tag)), None)
    if previous is None:
        return "v1.0.0"
    if git("rev-parse", f"{previous}^{{commit}}") == git("rev-parse", "HEAD"):
        return None

    # Compare the full change since the last release, including any skipped pushes.
    git("merge-base", "--is-ancestor", previous, "HEAD")
    major, minor, patch = map(int, previous[1:].split("."))
    bump = version_bump(previous, labels)
    if bump == "major":
        return f"v{major + 1}.0.0"
    if bump == "minor":
        return f"v{major}.{minor + 1}.0"
    return f"v{major}.{minor}.{patch + 1}"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--publish", action="store_true", help="Push the new tag to origin")
    args = parser.parse_args()
    tag = next_tag()
    if tag is None:
        print("HEAD is already released.")
    else:
        print(f"{tag} at HEAD")
        if args.publish:
            git("push", "origin", f"HEAD:refs/tags/{tag}")
