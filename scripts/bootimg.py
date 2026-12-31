#!/usr/bin/env python3
"""Unpack / repack Android boot image v2 (as used by LK3RD on Samsung c2s).

Usage:
  bootimg.py unpack <boot.img> <outdir>
  bootimg.py pack <outdir> <boot.img>

<outdir> layout on unpack: header.json, kernel, ramdisk, dtb
On pack, reads header.json plus kernel/ramdisk/dtb files present in <outdir>.
"""
import json
import os
import struct
import sys

PAGE = 2048
MAGIC = b"ANDROID!"


def pad(n, page=PAGE):
    return (n + page - 1) // page * page


def unpack(img_path, outdir):
    d = open(img_path, "rb").read()
    (ksize, kaddr, rsize, raddr, ssize, saddr, tags, page, hver, osver) = struct.unpack_from("<10I", d, 8)
    if d[:8] != MAGIC:
        raise SystemExit("not an Android boot image")
    name = d[48:64].rstrip(b"\0")
    cmdline = d[64:576].split(b"\0")[0]
    extra = d[608:1632].split(b"\0")[0]
    rec_dtbo_sz, rec_dtbo_off, hdr_size = struct.unpack_from("<IQI", d, 1632)
    dtb_size, dtb_addr = struct.unpack_from("<IQ", d, 1648) if hver >= 2 else (0, 0)
    off = page
    kern = d[off:off + ksize]; off += pad(ksize)
    rd = d[off:off + rsize]; off += pad(rsize)
    sec = d[off:off + ssize]; off += pad(ssize)
    off += pad(rec_dtbo_sz)
    dtb = d[off:off + dtb_size]
    os.makedirs(outdir, exist_ok=True)
    open(os.path.join(outdir, "id"), "wb").write(d[576:608])
    open(os.path.join(outdir, "kernel"), "wb").write(kern)
    open(os.path.join(outdir, "ramdisk"), "wb").write(rd)
    if dtb:
        open(os.path.join(outdir, "dtb"), "wb").write(dtb)
    meta = dict(kernel_addr=kaddr, ramdisk_addr=raddr, second_addr=saddr, tags_addr=tags,
                page_size=page, header_version=hver, os_version=osver,
                name=name.decode(), cmdline=cmdline.decode(), extra_cmdline=extra.decode(),
                dtb_addr=dtb_addr, rec_dtbo_size=rec_dtbo_sz, rec_dtbo_offset=rec_dtbo_off,
                header_size=hdr_size)
    json.dump(meta, open(os.path.join(outdir, "header.json"), "w"), indent=1)
    print(f"unpacked: kernel={ksize} ramdisk={rsize} dtb={dtb_size} hdr_v{hver}")


def pack(indir, img_path):
    meta = json.load(open(os.path.join(indir, "header.json")))
    kern = open(os.path.join(indir, "kernel"), "rb").read()
    rd = open(os.path.join(indir, "ramdisk"), "rb").read()
    dtb_path = os.path.join(indir, "dtb")
    dtb = open(dtb_path, "rb").read() if os.path.exists(dtb_path) else b""
    page = meta.get("page_size", PAGE)
    hver = meta.get("header_version", 2)
    hdr = bytearray(page)
    hdr[0:8] = MAGIC
    struct.pack_into("<10I", hdr, 8, len(kern), meta["kernel_addr"], len(rd), meta["ramdisk_addr"],
                     0, meta["second_addr"], meta["tags_addr"], page, hver, meta.get("os_version", 0))
    hdr[48:64] = meta.get("name", "").encode()[:15].ljust(16, b"\0")
    hdr[64:576] = meta.get("cmdline", "").encode()[:511].ljust(512, b"\0")
    # id: sha256-ish placeholder; original uses a random id, keep original id if present
    if os.path.exists(os.path.join(indir, "id")):
        hdr[576:608] = open(os.path.join(indir, "id"), "rb").read()[:32]
    hdr[608:1632] = meta.get("extra_cmdline", "").encode()[:1023].ljust(1024, b"\0")
    struct.pack_into("<IQI", hdr, 1632, meta.get("rec_dtbo_size", 0), meta.get("rec_dtbo_offset", 0), 1660)
    if hver >= 2:
        struct.pack_into("<IQ", hdr, 1648, len(dtb), meta.get("dtb_addr", 0x10000000))
    out = bytearray(hdr)
    out += kern.ljust(pad(len(kern), page), b"\0")
    out += rd.ljust(pad(len(rd), page), b"\0")
    out += b""
    out += dtb.ljust(pad(len(dtb), page), b"\0")
    open(img_path, "wb").write(out)
    print(f"packed {img_path}: {len(out)} bytes (kernel={len(kern)} ramdisk={len(rd)} dtb={len(dtb)})")


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] not in ("unpack", "pack"):
        raise SystemExit(__doc__)
    (unpack if sys.argv[1] == "unpack" else pack)(sys.argv[2], sys.argv[3])
