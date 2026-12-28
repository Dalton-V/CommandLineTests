# Contributing

Use the SerialPrograms screenshot button for test and calibration images. Put test
images in the folder for the relevant detector and give them descriptive filenames.

## First contribution or new capture setup

Using the same setup as your test images, capture two full-frame screenshots of
the Switch user icon's **Edit Background** color picker. Take one at the top of
the palette (`-Up.png`) and one at the bottom (`-Down.png`). Add the pair to
[Switch1](CaptureCardCalibration/Switch1) or [Switch2](CaptureCardCalibration/Switch2).

| Switch 2 at the top of the palette                                                                                                       | Switch 2 at the bottom of the palette                                                                                                         |
| ---------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- |
| <img src="CaptureCardCalibration/Switch2/Dolphin-Win-HD60Pro-Up.png" width="320" alt="Edit Background color picker scrolled to the top"> | <img src="CaptureCardCalibration/Switch2/Dolphin-Win-HD60Pro-Down.png" width="320" alt="Edit Background color picker scrolled to the bottom"> |

Use the same filename stem for both screenshots. In your pull request, include
the capture card make and model, your operating system (OS), and the Switch model.
After the screenshots merge, GitHub Actions opens or updates a follow-up PR with
the proposed labels and transforms for maintainers to review. See the
[calibration guide](CaptureCardCalibration/README.md) for the review steps.

## Returning contributors with the same setup

Add each new image path and its existing capture profile label to
[`test_image_labels.json`](CaptureCardCalibration/test_image_labels.json), or identify
your setup in the pull request so maintainers can label the images. If you used
multiple setups, say which images came from each.

## Versioning

The **Version test fixtures** workflow previews the next tag on pull requests.
After a push to the main repository's `main` branch, it tags the latest commit.
The first run tags the current image set as `v1.0.0`. Each later release uses
the largest change since the last stable tag. Rerunning the workflow on a
commit that already has the latest tag leaves that tag in place.

| Change | Example starting from `v1.2.3` |
| --- | --- |
| **Major** — rename, remove or replace a fixture, change a calibration profile or transform, or add, change or remove a label for an existing image | `v2.0.0` |
| **Minor** — add fixtures, including labels for the new images | `v1.3.0` |
| **Patch** — update documentation, workflows or calibration scripts without changing test data | `v1.2.4` |

Include new images and their labels in the same PR. Labeling an image later
can enable extra distortion tests for code that already uses it. Use a label
with a known transform or `Unknown`.

Arduino-Source CI picks up compatible releases on its next run. For a major
release, coordinate a PR there to update the version wildcard and affected tests.
Keep published tags fixed. If tagging fails, rerun **Version test fixtures** on
`main` to release any changes since the last tag.
