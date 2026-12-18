"""Unit checks for Cloudinary storage without accessing external services."""
from unittest.mock import patch

from django.core.files.base import ContentFile
from django.test import SimpleTestCase
from cloudinary.exceptions import NotFound

from kadry_cloudinary import CloudinaryMediaStorage, _public_id


class CloudinaryMediaStorageTests(SimpleTestCase):
    def setUp(self):
        self.storage = CloudinaryMediaStorage()

    @patch("kadry_cloudinary.cloudinary.api.resource", side_effect=NotFound("missing"))
    @patch("kadry_cloudinary.cloudinary.uploader.upload")
    def test_save_uses_cloud_prefix(self, upload, resource):
        name = self.storage.save("avatars/new.jpg", ContentFile(b"image"))
        self.assertEqual(name, "cloud/avatars/new.jpg")
        self.assertEqual(upload.call_args.kwargs["public_id"], "kadry/avatars/new")
        self.assertFalse(upload.call_args.kwargs["overwrite"])

    @patch("kadry_cloudinary.cloudinary.uploader.destroy")
    def test_shared_demo_asset_not_deleted(self, destroy):
        self.storage.delete("kadry-demo-01.jpg")
        destroy.assert_not_called()

    @patch("kadry_cloudinary.cloudinary.uploader.destroy")
    def test_new_photo_deleted(self, destroy):
        self.storage.delete("cloud/avatars/new.jpg")
        destroy.assert_called_once_with(
            "kadry/avatars/new", resource_type="image", type="upload", invalidate=True
        )

    def test_demo_public_id(self):
        self.assertEqual(_public_id("kadry-demo-20.jpg"), "kadry-demo-20")
