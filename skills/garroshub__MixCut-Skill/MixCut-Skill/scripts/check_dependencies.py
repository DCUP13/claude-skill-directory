import sys
import importlib.util
from pathlib import Path


def check_dependencies():
    """
    Check if required dependencies are installed.
    """
    required_packages = [
        "yt_dlp",
        # Add other requirements here
    ]

    missing = []
    for package in required_packages:
        if importlib.util.find_spec(package) is None:
            missing.append(package)

    if missing:
        print("❌ Missing required dependencies:")
        for pkg in missing:
            print(f"   - {pkg}")
        print("\nPlease install them using pip:")
        print(f"pip install {' '.join(missing)}")
        return False

    # Check for ffmpeg
    import shutil

    if not shutil.which("ffmpeg"):
        print("❌ FFmpeg not found. Please install FFmpeg and add it to your PATH.")
        return False

    return True


if __name__ == "__main__":
    if not check_dependencies():
        sys.exit(1)
    print("✅ All dependencies satisfied.")
