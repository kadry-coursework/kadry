"""Cloudinary media storage for Kadry's Render deployment.

Database names distinguish cloud uploads from the old ephemeral media paths.
The reserved demo images are reusable, so deleting one demo record must not
destroy a shared demonstration asset.
"""
import re
from pathlib import PurePosixPath
from tempfile import SpooledTemporaryFile
from urllib.request import urlopen

import cloudinary
import cloudinary.api
import cloudinary.uploader
import cloudinary.utils
from cloudinary.exceptions import NotFound
from django.core.files import File
from django.core.files.storage import Storage
from django.core.exceptions import SuspiciousFileOperation


_DEMO = re.compile(r"kadry-demo-(?:0[1-9]|1[0-9]|20)\.jpg\Z")
_CLOUD_PREFIX = "cloud/"


def _is_demo(name):
    return bool(_DEMO.fullmatch(name))


def _public_id(name):
    if _is_demo(name):
        return PurePosixPath(name).stem
    path = PurePosixPath(name)
    if path.is_absolute() or ".." in path.parts or path.suffix.lower() not in {
        ".jpg", ".jpeg", ".png", ".webp"
    }:
        raise SuspiciousFileOperation("Invalid media name")
    relative = name.removeprefix(_CLOUD_PREFIX)
    return "kadry/" + str(PurePosixPath(relative).with_suffix(""))


class CloudinaryMediaStorage(Storage):
    """Use the CLOUDINARY_URL environment variable, never credentials in code."""

    def _save(self, name, content):
        cloud_name = _CLOUD_PREFIX + name.removeprefix(_CLOUD_PREFIX)
        content.seek(0)
        cloudinary.uploader.upload(
            content,
            resource_type="image",
            type="upload",
            public_id=_public_id(cloud_name),
            overwrite=False,
            unique_filename=False,
        )
        return cloud_name

    def _open(self, name, mode="rb"):
        if mode not in ("r", "rb"):
            raise ValueError("Cloudinary media is read-only through open()")
        buffer = SpooledTemporaryFile(max_size=2 * 1024 * 1024, mode="w+b")
        try:
            with urlopen(self.url(name), timeout=15) as response:
                while chunk := response.read(64 * 1024):
                    buffer.write(chunk)
            buffer.seek(0)
            return File(buffer, name=name)
        except Exception:
            buffer.close()
            raise

    def exists(self, name):
        try:
            cloudinary.api.resource(_public_id(name), resource_type="image", type="upload")
            return True
        except NotFound:
            return False

    def url(self, name):
        if not name:
            raise ValueError("No media file is associated with this field")
        url, _ = cloudinary.utils.cloudinary_url(
            _public_id(name), resource_type="image", type="upload",
            format=PurePosixPath(name).suffix.lstrip(".").lower(),
            secure=True,
        )
        return url

    def size(self, name):
        return cloudinary.api.resource(
            _public_id(name), resource_type="image", type="upload"
        )["bytes"]

    def delete(self, name):
        if not name or _is_demo(name):
            return
        cloudinary.uploader.destroy(
            _public_id(name), resource_type="image", type="upload", invalidate=True,
        )
