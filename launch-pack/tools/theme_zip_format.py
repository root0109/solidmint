"""Stable metadata for Shopify ZIP files produced by the local build."""

from datetime import date
from zipfile import ZIP_DEFLATED, ZipInfo

from marketplace_brand import RELEASE_DATE


def write_member(archive, name, data):
    released = date.fromisoformat(RELEASE_DATE)
    member = ZipInfo(name, (released.year, released.month, released.day, 0, 0, 0))
    member.create_system = 3
    member.external_attr = 0o100644 << 16
    archive.writestr(member, data, compress_type=ZIP_DEFLATED, compresslevel=6)
