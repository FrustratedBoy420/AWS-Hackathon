"""Forward one running loopback cookbook to a trusted Android device over ADB."""

import argparse
import http.client
import shutil
import subprocess
import sys
from pathlib import Path


def ready() -> bool:
    connection = http.client.HTTPConnection("127.0.0.1", 8765, timeout=5)
    try:
        connection.request("GET", "/readyz")
        response = connection.getresponse()
        return response.status == 204 and response.getheader("X-Frame-Options") == "DENY"
    except (OSError, http.client.HTTPException):
        return False
    finally:
        connection.close()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--serial", help="Use this device if multiple phones are connected.")
    parser.add_argument("--install", type=Path, help="Install a signed Miraaz APK on this device.")
    args = parser.parse_args()
    adb = shutil.which("adb")
    if not adb:
        parser.error("Install Android SDK Platform-Tools and add its directory to PATH.")
    if args.install and not args.install.is_file():
        parser.error("Supply a signed APK file.")
    if not ready():
        parser.error("Start Miraaz first. Wait for http://127.0.0.1:8765/readyz to return 204.")
    command = [adb] + (["-s", args.serial] if args.serial else [])

    def run(*flags: str) -> None:
        subprocess.run([*command, *flags], check=True, timeout=120)  # noqa: S603

    forwarded = False
    try:
        run("get-state")
        if args.install:
            run("install", "-r", str(args.install.resolve()))
        run("reverse", "--no-rebind", "tcp:8765", "tcp:8765")
        forwarded = True
        print("Open Miraaz on your phone and tap Connect to laptop via USB.")
        print("This trusted phone can now access your cookbook. Keep this window open.")
        input("Finish recording and save, then press Enter to disconnect. ")
    except (KeyboardInterrupt, EOFError):
        print("Closing connector.")
    except (OSError, subprocess.SubprocessError):
        print("Check USB authorization, device selection and port availability.", file=sys.stderr)
        return 1
    finally:
        if forwarded:
            try:
                run("reverse", "--remove", "tcp:8765")
            except (OSError, subprocess.SubprocessError, KeyboardInterrupt):
                print("Could not confirm removal. Unplug the USB cable.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
