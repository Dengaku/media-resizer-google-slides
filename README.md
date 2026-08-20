# Media Resizer for Google Slides

I built this simple desktop app to quickly turn images, MP4s, and heavy GIFs into lightweight animated GIFs that fit easily into Google Slides presentations without hitting the 50mb current size limit.

## What it does

* **Batch Processing:** Drag and drop images, videos, or GIFs into dedicated queues.
* **Windows Context Menu:** Right-click files in Windows File Explorer and select "Convert to GIF" to launch directly into the app.
* **Video to GIF:** Extracts frames using OpenCV and converts them via ImageMagick using Floyd-Steinberg dithering.
* **Size Estimates:** Shows live file-size estimates based on quality and frame rate settings.

## Tech Stack

* Python (CustomTkinter, TkinterDnD2)
* OpenCV & Pillow
* ImageMagick (CLI backend)
* PyInstaller & Inno Setup

## Installation

1. Download `MediaResizer_Setup_v1.0.exe` from the Releases tab.
2. Run the installer to set up the app and enable the right-click context menu options.
3. Use it by launching the desktop app or right-clicking supported media files (`.jpg`, `.png`, `.mp4`, `.gif`) in File Explorer.

## License

CC BY 4.0 — Rafael Merino
