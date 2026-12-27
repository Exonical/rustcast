#!/usr/bin/env python3
"""Generate an RPM %changelog entry from an upstream source tarball."""

import argparse
import datetime
import re
import tarfile
from pathlib import Path


MAINTAINER = "Flux Maintainers <maintainers@exonical.dev>"
MAX_ITEMS = 25


def rpm_date(dt: datetime.date) -> str:
    # RPM requires English abbreviated weekday and month names.
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    months = [
        "Jan", "Feb", "Mar", "Apr", "May", "Jun",
        "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
    ]
    return f"{days[dt.weekday()]} {months[dt.month - 1]} {dt.day:02d} {dt.year}"


def sanitize(line: str) -> str:
    line = " ".join(line.strip().split())
    return line.replace("%", "%%")


def tarball_date(tf: tarfile.TarFile) -> datetime.date:
    mtimes = [m.mtime for m in tf.getmembers() if m.mtime > 0]
    ts = max(mtimes) if mtimes else 0
    return datetime.datetime.fromtimestamp(ts, tz=datetime.timezone.utc).date()


def parse_mesa(tf: tarfile.TarFile, version: str) -> tuple[datetime.date, list[str]]:
    relnote = f"mesa-{version}/docs/relnotes/{version}.rst"
    date = tarball_date(tf)
    items: list[str] = []
    try:
        member = tf.getmember(relnote)
    except KeyError:
        return date, [f"Upstream Mesa {version} release"]

    text = tf.extractfile(member).read().decode("utf-8", errors="replace")
    m = re.search(r"Release Notes\s*/\s*(\d{4}-\d{2}-\d{2})", text)
    if m:
        date = datetime.date.fromisoformat(m.group(1))

    section = None
    for raw in text.splitlines():
        line = raw.strip()
        if line in ("New features", "Bug fixes"):
            section = line
            continue
        if line.startswith(("Changes", "SHA checksums")):
            section = None
            continue
        if section and line.startswith("- "):
            entry = sanitize(line[2:])
            if entry and entry.lower() != "none":
                items.append(f"{section}: {entry}")
                if len(items) >= MAX_ITEMS:
                    break

    if not items:
        items.append(f"Upstream Mesa {version} release")
    return date, items


def parse_ffmpeg(tf: tarfile.TarFile, version: str) -> tuple[datetime.date, list[str]]:
    date = tarball_date(tf)
    items: list[str] = []
    try:
        member = tf.getmember(f"ffmpeg-{version}/Changelog")
    except KeyError:
        return date, [f"Upstream FFmpeg {version} release"]

    text = tf.extractfile(member).read().decode("utf-8", errors="replace")
    in_section = False
    header = f"version {version}:"
    for raw in text.splitlines():
        if raw.startswith("version "):
            if raw.strip() == header:
                in_section = True
                continue
            if in_section:
                break
        if in_section and raw.strip():
            entry = sanitize(raw.lstrip(" -"))
            if entry and not entry.startswith("update for "):
                items.append(entry)
                if len(items) >= MAX_ITEMS:
                    break

    if not items:
        items.append(f"Upstream FFmpeg {version} release")
    return date, items


def parse_libdrm(tf: tarfile.TarFile, version: str) -> tuple[datetime.date, list[str]]:
    date = tarball_date(tf)
    return date, [f"Upstream libdrm {version} release for Mesa 26.x on EL10"]


def parse_x264(tf: tarfile.TarFile, version: str, commit: str | None) -> tuple[datetime.date, list[str]]:
    date = tarball_date(tf)
    api = None
    for m in tf.getmembers():
        if m.name.endswith("/x264.h"):
            content = tf.extractfile(m).read().decode("utf-8", errors="replace")
            match = re.search(r"#define\s+X264_BUILD\s+(\d+)", content)
            if match:
                api = match.group(1)
            break
    desc = f"Upstream x264 stable snapshot {version}"
    if commit:
        desc += f" (commit {commit[:12]})"
    if api:
        desc += f", API {api}"
    return date, [desc]


def parse_x265(tf: tarfile.TarFile, version: str) -> tuple[datetime.date, list[str]]:
    date = tarball_date(tf)
    items: list[str] = []
    relnote = f"x265_{version}/doc/reST/releasenotes.rst"
    try:
        member = tf.getmember(relnote)
    except KeyError:
        return date, [f"Upstream x265 {version} release"]

    text = tf.extractfile(member).read().decode("utf-8", errors="replace")
    in_version = False
    header = f"Version {version}"
    for raw in text.splitlines():
        line = raw.strip()
        if line == header:
            in_version = True
            continue
        if in_version and line.startswith("Version ") and line != header:
            break
        if not in_version:
            continue
        m_date = re.match(r"Release date\s*-\s*(\d+)(?:st|nd|rd|th)?\s+([A-Za-z]+),?\s+(\d{4})", line)
        if m_date:
            try:
                date = datetime.datetime.strptime(
                    f"{m_date.group(1)} {m_date.group(2)} {m_date.group(3)}", "%d %B %Y"
                ).date()
            except ValueError:
                pass
            continue
        if set(line) <= set("-=~^+"):
            continue
        m_item = re.match(r"^(?:\d+\.|-\s)\s*(.+)$", line)
        if m_item:
            entry = sanitize(m_item.group(1))
            if entry:
                items.append(entry)
                if len(items) >= MAX_ITEMS:
                    break

    if not items:
        items.append(f"Upstream x265 {version} release")
    return date, items


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--kind", required=True, choices=["mesa", "ffmpeg", "libdrm", "x264", "x265"])
    parser.add_argument("--tarball", required=True, type=Path)
    parser.add_argument("--version", required=True)
    parser.add_argument("--release", default="1")
    parser.add_argument("--commit", default=None)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    with tarfile.open(args.tarball, "r:*") as tf:
        if args.kind == "mesa":
            date, items = parse_mesa(tf, args.version)
        elif args.kind == "ffmpeg":
            date, items = parse_ffmpeg(tf, args.version)
        elif args.kind == "libdrm":
            date, items = parse_libdrm(tf, args.version)
        elif args.kind == "x265":
            date, items = parse_x265(tf, args.version)
        else:
            date, items = parse_x264(tf, args.version, args.commit)

    lines = [f"* {rpm_date(date)} {MAINTAINER} - {args.version}-{args.release}"]
    for item in items:
        lines.append(f"- {item}")
    args.output.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
