from unittest import skipUnless
from django.conf import settings
from django.core.management import call_command
from django.test import TestCase
from accounts.models import User
from catalog.models import MediaFile, PortfolioWork, Service
from tasks.models import Task


@skipUnless(settings.DB_MEDIA, "Run with DB_MEDIA=1")
class DemoTests(TestCase):
    def setUp(self):
        call_command("seed_demo")

    def test_seed_twice(self):
        call_command("seed_demo")
        self.assertEqual([m.objects.count() for m in (User, PortfolioWork, Service, Task, MediaFile)],
                         [7, 9, 5, 6, 22])
        self.assertFalse(any(u.has_usable_password() for u in User.objects.all()))

    def test_catalogs(self):
        for url in ("/", "/tasks/", "/creators/", "/health/"):
            self.assertEqual(self.client.get(url).status_code, 200, url)
        self.assertRedirects(self.client.get("/works/"), "/login/?next=/works/", fetch_redirect_response=False)
        self.client.force_login(User.objects.get(nickname="vera_light"))
        self.assertEqual(self.client.get("/works/").status_code, 200)

    def test_storage(self):
        for item in MediaFile.objects.all():
            response = self.client.get("/media/" + item.name)
            self.assertEqual(response.content, bytes(item.data))
            self.assertEqual(response["Content-Type"], item.mime)
        self.assertEqual(self.client.get("/media/missing").status_code, 404)

    def test_originals(self):
        from pathlib import Path
        originals = {p.read_bytes() for p in (Path(__file__).parent / "demo_images").glob("*") if p.is_file()}
        self.assertEqual(len(originals), 15)
        self.assertSetEqual(originals, {bytes(m.data) for m in MediaFile.objects.all()})
