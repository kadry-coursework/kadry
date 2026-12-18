from django.template.loader import get_template
from io import BytesIO
from PIL import Image
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.conf import settings
from django.utils import timezone

from accounts.models import User
from catalog.models import CreatorCategory, CreatorProfile, PortfolioWork, Service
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
        image = BytesIO()
        Image.new("RGB", (10, 10)).save(image, format="PNG")
        data = {
            "positions-TOTAL_FORMS": 1, "positions-INITIAL_FORMS": 0,
            "positions-0-category": category.pk, "city": "Москва", "title": "Съёмка",
            "description": "Серия", "positions-0-count": 2, "date": "2027-01-15",
            "positions-0-budget": "100.50", "requirements": "Студия",
        }
        self.assertContains(self.client.post("/tasks/create/", data), "Добавьте хотя бы одну")
        for name, content in [("bad.jpg", b"not a photo"), ("bad.txt", image.getvalue())]:
            data["references"] = SimpleUploadedFile(name, content)
            self.assertContains(self.client.post("/tasks/create/", data), "Выберите корректный файл")
        self.assertFalse(Task.objects.exists())
        data["references"] = [SimpleUploadedFile("test.png", image.getvalue()) for _ in range(2)]
        too_many = [SimpleUploadedFile("test.png", image.getvalue()) for _ in range(3)]
        self.assertContains(self.client.post("/tasks/create/", {**data, "references": too_many}),
                            "Можно добавить до 2 фотографий")
        result = self.client.post("/tasks/create/", data)
        self.assertRedirects(result, "/mine/")
        task = Task.objects.get()
        self.assertEqual(task.photos.count(), 1)
        self.assertContains(self.client.get("/tasks/"), task.cover.url)
        self.assertContains(self.client.get(f"/tasks/{task.pk}/"), task.photos.get().image.url)
        room = self.client.get(f"/room/?task={task.pk}")
        self.assertContains(room, task.cover.url)
        self.assertContains(room, task.photos.get().image.url)
        self.assertContains(room, "0 из 2 мест занято")
        previous = task.cover.name
        edit = f"/tasks/create/?edit={task.pk}"
        self.assertContains(room, f'href="{edit}"')
        form = self.client.get(edit).context["form"]
        self.assertFalse(form.is_bound)
        for field in ("title", "description", "city", "requirements", "date"):
            self.assertEqual(form[field].value(), task.deadline if field == "date" else data[field])
        data.pop("references")
        invalid = self.client.post(edit, {**data, "title": "Новое название", "date": ""})
        self.assertEqual(invalid.context["form"]["title"].value(), "Новое название")
        self.assertIn("date", invalid.context["form"].errors)
        self.assertRedirects(self.client.post(edit, data), f"/room/?task={task.pk}")
        task.refresh_from_db()
        self.assertEqual(task.cover.name, previous)
        self.assertEqual(task.photos.count(), 1)
        extra = task.photos.get()
        self.assertContains(self.client.get(edit), f'name="remove_photo_{extra.pk}"')
        self.assertContains(self.client.post(edit, {
            **data, "remove_photo_cover": "on", f"remove_photo_{extra.pk}": "on",
        }), "Добавьте хотя бы одну фотографию.")
        self.assertRedirects(self.client.post(edit, {
            **data, "replace_photo_cover": SimpleUploadedFile("replace.png", image.getvalue()),
        }), f"/room/?task={task.pk}")
        task.refresh_from_db()
        self.assertNotEqual(task.cover.name, previous)
        self.assertEqual(task.photos.get().pk, extra.pk)
        self.assertRedirects(self.client.post(edit, {
            **data, "remove_photo_cover": "on",
        }), f"/room/?task={task.pk}")
        task.refresh_from_db()
        self.assertEqual(task.cover.name, extra.image.name)
        self.assertFalse(task.photos.exists())
        self.pages(f"/room/?task={task.pk}", "/mine/?status=completed")
        self.client.force_login(user)
        self.pages("/dashboard/", "/profile/", "/profile/edit/", "/profile/works/new/",
                   "/works/", "/mine/applications/", "/notifications/")
        self.assertRedirects(self.client.post("/profile/edit/", {
            "nick": "creator", "mode": "creator", "city": "Москва", "specialties": ["Фотограф"],
        }), "/profile/")
        self.assertEqual(self.client.get("/profile/works/team/?q=own").json(), ["owner"])
        creator = CreatorProfile.objects.get()
        self.pages("/services/new/", "/creators/", f"/creators/{creator.pk}/")
        self.assertRedirects(self.client.post("/services/new/", {
            "title": "Фото", "description": "Студия", "price": "250",
        }), "/profile/#services")
        offer = Service.objects.get()
        edit_service = f"/services/{offer.pk}/edit/"
        self.pages(edit_service)
        profile_page = self.client.get("/profile/")
        self.assertContains(profile_page, f'data-service-dialog="service-dialog-{offer.pk}"')
        self.assertContains(profile_page, 'value="Фото"')
        invalid_service = self.client.post(edit_service, {
            "in_profile": "1", "title": "Съёмка в студии", "description": "Студия", "price": "-1",
        })
        self.assertContains(invalid_service, 'data-service-reopen="/profile/#services"')
        self.assertContains(invalid_service, 'value="Съёмка в студии"')
        self.assertContains(invalid_service, 'aria-invalid="true"')
        self.assertRedirects(self.client.post(edit_service, {
            "in_profile": "1", "title": "Съёмка в студии", "description": "Студия", "price": "300",
        }), "/profile/#services")
        offer.refresh_from_db()
        self.assertEqual(offer.title, "Съёмка в студии")
        image = BytesIO()
        Image.new("RGB", (10, 10)).save(image, format="PNG")
        two_photos = [SimpleUploadedFile(f"test-{index}.png", image.getvalue()) for index in range(2)]
        self.assertContains(self.client.post("/profile/works/new/", {
            "photos": two_photos, "role": "Фотограф", "contribution": "Съёмка",
            "permission": "on", "title": "Съёмка",
        }), "Оставьте одну обложку или обложку и два дополнительных фото.")
        published_work = self.client.post("/profile/works/new/", {
            "photos": [SimpleUploadedFile("test.png", image.getvalue(), "image/png")],
            "role": "Фотограф", "contribution": "Съёмка", "permission": "on", "team": "owner",
            "title": "Съёмка",
        })
        work = PortfolioWork.objects.get()
        self.assertRedirects(published_work, f"/profile/works/{work.pk}/")
        self.pages(f"/works/{work.pk}/", f"/profile/works/{work.pk}/edit/",
                   "/tasks/", f"/tasks/{task.pk}/", f"/tasks/{task.pk}/apply/")
        edit_role_url = f"/profile/works/{work.pk}/edit/"
        role = self.client.get(edit_role_url).context["form"]["role"]
        self.assertEqual(list(role.field.choices), [("", "Выберите роль"), ("Фотограф", "Фотограф")])
        self.assertEqual(role.value(), "Фотограф")
        invalid_role = self.client.post(edit_role_url, {
            "title": work.title, "role": "Вымышленная роль",
            "contribution": work.contribution, "permission": "on",
        })
        self.assertContains(invalid_role, "Выберите специальность, активную в вашем профиле.")
        work.refresh_from_db()
        self.assertEqual(work.role, "Фотограф")
        member_url = f"/works/{work.pk}/team/{owner.pk}/"
        self.assertContains(self.client.get(f"/works/{work.pk}/"), member_url)
        self.assertContains(self.client.get(member_url), "@owner")
        teammate = CreatorProfile.objects.create(user=owner, avatar="avatars/teammate.jpg")
        teammate.specialties.add(category)
        other_work = PortfolioWork.objects.create(profile=teammate, title="Чужой проект")
        for url in ("/dashboard/", "/works/"):
            self.assertEqual(list(self.client.get(url).context["gallery"]), [other_work])
        self.assertIn(work, self.client.get("/profile/").context["works"])
        self.assertContains(self.client.get(f"/works/{work.pk}/"), teammate.avatar.url)
        self.assertRedirects(self.client.get(member_url), f"/creators/{teammate.pk}/")
        saved_photo = work.photos.get()
        work_edit = f"/profile/works/{work.pk}/edit/"
        work_fields = {"title": work.title, "role": work.role, "contribution": work.contribution, "permission": "on"}
        self.assertContains(self.client.get(work_edit), saved_photo.image.url)
        self.assertContains(self.client.post(work_edit, {
            **work_fields, f"remove_photo_{saved_photo.pk}": "on",
        }), "Оставьте хотя бы одно фото.")
        previous_photo = saved_photo.image.name
        self.assertRedirects(self.client.post(work_edit, {
            **work_fields,
            f"replace_photo_{saved_photo.pk}": SimpleUploadedFile("replace.png", image.getvalue()),
            "cover": SimpleUploadedFile("cover.png", image.getvalue()),
            "photos": SimpleUploadedFile("extra.png", image.getvalue()),
        }), f"/profile/works/{work.pk}/")
        saved_photo.refresh_from_db()
        self.assertNotEqual(saved_photo.image.name, previous_photo)
        self.assertEqual(work.photos.count(), 2)
        self.assertContains(self.client.post(work_edit, {
            **work_fields, "photos": SimpleUploadedFile("over-limit.png", image.getvalue()),
        }), "Оставьте одну обложку или обложку и два дополнительных фото.")
        self.assertContains(self.client.post(work_edit, {
            **work_fields, f"remove_photo_{saved_photo.pk}": "on",
        }), "Оставьте одну обложку или обложку и два дополнительных фото.")
        self.assertRedirects(self.client.post(work_edit, {
            **work_fields, "remove_cover": "on", f"remove_photo_{saved_photo.pk}": "on",
        }), f"/profile/works/{work.pk}/")
        work.refresh_from_db()
        self.assertFalse(work.cover)
        self.assertEqual(work.photos.count(), 1)
        self.assertContains(self.client.get(f"/works/{work.pk}/"), work.photos.get().image.url)
        for amount in ("0", "150.50"):
            response = self.client.post(f"/tasks/{task.pk}/apply/", {
                "message": "Готов", "amount": amount, "role": category.name,
            })
            self.assertRedirects(response, "/mine/applications/")
        self.assertEqual(str(TaskApplication.objects.get().amount), "150.50")
        self.assertEqual(ApplicationNotification.objects.count(), 1)
        self.assertEqual(self.client.get(f"/room/?task={task.pk}").status_code, 404)

    def test_dashboard_rotates_works_from_other_creators(self):
        creator = User.objects.create_user("viewer@example.org", "viewer", account_type="creator")
        author = User.objects.create_user("other@example.org", "other", account_type="creator")
        own_work = PortfolioWork.objects.create(profile=CreatorProfile.objects.create(user=creator), title="Моя работа")
        other_profile = CreatorProfile.objects.create(user=author)
        other_profile.specialties.add(CreatorCategory.objects.get(code="photographer"))
        task = Task.objects.create(author=author, title="Чужое задание", deadline=timezone.localdate(),
                                   published_at=timezone.now(), status=Task.Status.ACTIVE)
        PortfolioWork.objects.bulk_create(
            PortfolioWork(profile=other_profile, title=f"Работа коллеги {index}") for index in range(5)
        )
        self.client.force_login(creator)
        first = self.client.get("/dashboard/")
        second = self.client.get("/dashboard/")
        self.assertContains(first, "Вдохновляйся работами коллег")
        first_ids = {work.pk for work in first.context["gallery"]}
        second_ids = {work.pk for work in second.context["gallery"]}
        self.assertEqual(len(first_ids), 4)
        self.assertEqual(len(second_ids), 4)
        self.assertNotEqual(first_ids, second_ids)
        self.assertNotIn(own_work.pk, first_ids | second_ids)
        first_order = [(kind, card["id"]) for kind, card in first.context["recommendations"]]
        second_order = [(kind, card["id"]) for kind, card in second.context["recommendations"]]
        self.assertCountEqual(first_order, [("task", task.pk), ("creator", other_profile.pk)])
        self.assertCountEqual(second_order, first_order)
        self.assertNotEqual(first_order, second_order)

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
