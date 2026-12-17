from django.template.loader import get_template
from io import BytesIO
from PIL import Image
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.conf import settings

from accounts.models import User
from catalog.models import CreatorCategory, CreatorProfile, Service
from tasks.models import ApplicationNotification, Task, TaskApplication


class FrontendTests(TestCase):
    def pages(self, *urls):
        for url in urls:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_templates_and_public_pages(self):
        for path in (settings.BASE_DIR / "templates").rglob("*.html"):
            get_template(path.relative_to(settings.BASE_DIR / "templates").as_posix())
        self.pages("/", "/creators/", "/tasks/", "/prototype/", "/health/")
        self.assertEqual(self.client.get("/wallet/top-up/").status_code, 404)

    @override_settings(STORAGES={"default": {"BACKEND": "django.core.files.storage.InMemoryStorage"},
                                 "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"}})
    def test_new_interface(self):
        owner = User.objects.create_user("owner@example.org", "owner")
        user = User.objects.create_user("creator@example.org", "creator", account_type="creator")
        self.client.force_login(owner)
        self.pages("/dashboard/", "/tasks/create/", "/profile/edit/", "/mine/", "/messages/")
        category = CreatorCategory.objects.get(code="photographer")
        result = self.client.post("/tasks/create/", {
            "positions-TOTAL_FORMS": 1, "positions-INITIAL_FORMS": 0,
            "positions-0-category": category.pk, "city": "Москва", "title": "Съёмка",
            "description": "Серия", "positions-0-count": 2, "date": "2027-01-15",
            "positions-0-budget": "100.50", "requirements": "Студия",
        })
        self.assertRedirects(result, "/mine/")
        task = Task.objects.get()
        self.pages(f"/room/?task={task.pk}", "/mine/?status=completed")
        self.client.force_login(user)
        self.pages("/dashboard/", "/profile/", "/profile/edit/", "/profile/works/new/",
                   "/works/", "/mine/applications/", "/notifications/")
        self.assertRedirects(self.client.post("/profile/edit/", {
            "nick": "creator", "mode": "creator", "city": "Москва", "specialties": ["Фотограф"],
        }), "/profile/")
        creator = CreatorProfile.objects.get()
        self.pages("/services/new/", "/creators/", f"/creators/{creator.pk}/")
        self.assertRedirects(self.client.post("/services/new/", {
            "title": "Фото", "description": "Студия", "price": "250",
        }), "/profile/#services")
        self.pages(f"/services/{Service.objects.get().pk}/edit/")
        image = BytesIO()
        Image.new("RGB", (10, 10)).save(image, format="PNG")
        self.assertRedirects(self.client.post("/profile/works/new/", {
            "photos": [SimpleUploadedFile("test.png", image.getvalue(), "image/png")],
            "role": "Фотограф", "contribution": "Съёмка", "permission": "on", "team": "owner",
            "title": "Съёмка", "material": "https://example.org/photo",
        }), "/profile/works/1/")
        self.pages("/works/1/", "/profile/works/1/edit/", "/tasks/", f"/tasks/{task.pk}/", f"/tasks/{task.pk}/apply/")
        for amount in ("0", "150.50"):
            response = self.client.post(f"/tasks/{task.pk}/apply/", {
                "message": "Готов", "amount": amount, "role": category.name,
            })
            self.assertRedirects(response, "/mine/applications/")
        self.assertEqual(str(TaskApplication.objects.get().amount), "150.50")
        self.assertEqual(ApplicationNotification.objects.count(), 1)
        self.assertEqual(self.client.get(f"/room/?task={task.pk}").status_code, 404)

    def test_role_selection_is_saved_with_profile(self):
        user = User.objects.create_user("test@example.org", "test", account_type="customer")
        self.client.force_login(user)
        page = self.client.get("/profile/edit/")
        self.assertContains(page, 'type="button" class="ep-role"', count=2)
        self.assertNotContains(page, "changeMode")
        fields = {"nick": "test", "creator_bio": "Снимаю", "customer_bio": "Ищу команду",
                  "company": "Студия", "specialties": ["Фотограф"]}
        for mode, other in [("creator", "customer"), ("customer", "creator")]:
            result = self.client.post("/profile/edit/", {**fields, "mode": mode, "nick": "!"})
            self.assertEqual(result.status_code, 200)
            self.assertContains(result, f'data-key="{mode}" aria-pressed="true"')
            user.refresh_from_db()
            self.assertEqual(user.account_type, other)
            self.assertRedirects(self.client.post("/profile/edit/", {**fields, "mode": mode}), "/profile/")
            user.refresh_from_db()
            self.assertEqual(user.account_type, mode)
            edit = self.client.get("/profile/edit/")
            for key, value in fields.items():
                self.assertEqual(edit.context["form"][key].value(), value)
        invalid = self.client.post("/profile/edit/", {**fields, "mode": "admin"})
        self.assertIn("mode", invalid.context["form"].errors)
        user.refresh_from_db()
        self.assertEqual(user.account_type, "customer")
