#!/usr/bin/env python3
"""
Always-on local web server for the Prayer Clock TV app.

Serves the folder above this one (C:\\Users\\usama\\code\\hisense-clock, which
holds index.html and audio/) over plain HTTP on this PC's LAN IP, port 8099.
This is what the TV's installed "Prayer Clock" tile loads every time it's
opened -- so this script needs to be running whenever you want that tile to
work. See ..\\setup_autostart.ps1 to have it start automatically at login.

Run directly for a one-off test:
    python app_server.py
"""
import http.server
import os
import socket
import socketserver
import sys

PORT = 8099
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args):
        # Keep this quiet when run hidden via Task Scheduler; still useful
        # when run directly in a console for troubleshooting.
        # Under pythonw (no console, as the scheduled task runs it) stdout is
        # None -- writing to it would kill every request, so skip logging.
        if sys.stdout is None:
            return
        sys.stdout.write("[app] %s - %s\n" % (self.address_string(), fmt % args))
        sys.stdout.flush()


class ThreadingHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def lan_ip_guess():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except Exception:
        return "127.0.0.1"
    finally:
        s.close()


def main():
    os.chdir(ROOT)
    try:
        httpd = ThreadingHTTPServer(("0.0.0.0", PORT), QuietHandler)
    except OSError as e:
        print(f"[app] could not bind 0.0.0.0:{PORT}: {e}")
        print("[app] is another copy of this script already running?")
        sys.exit(1)

    print(f"[app] serving {ROOT}")
    print(f"[app] TV tile should point at: http://{lan_ip_guess()}:{PORT}/")
    httpd.serve_forever()


if __name__ == "__main__":
    main()
