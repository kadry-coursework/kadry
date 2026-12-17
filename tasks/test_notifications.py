from django.test import TestCase
from django.utils import timezone

from accounts.models import User
from catalog.models import CreatorCategory, CreatorProfile

from .models import ApplicationNotification, Task, TaskApplication, TaskPosition


class NotificationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = User.objects.create_user("owner@example.org", "owner")
        category = CreatorCategory.objects.create(code="test-role", name="Тестовая роль")
        cls.task = Task.objects.create(
            author=cls.owner, title="Съёмка", deadline=timezone.localdate(),
            published_at=timezone.now(),
        )
        position = TaskPosition.objects.create(task=cls.task, category=category, budget_min=0, budget_max=500)
        for nick in ("alex", "sam"):
            cls.creator = User.objects.create_user(f"{nick}@example.org", nick, account_type="creator")
            profile = CreatorProfile.objects.create(user=cls.creator)
            application = TaskApplication.objects.create(position=position, creator=profile, amount=100)
            cls.notice = ApplicationNotification.objects.create(application=application)
        cls.url = f"/notifications/{cls.notice.pk}/open/"

    def test_owner_reads_only_selected_application(self):
        self.client.force_login(self.owner)
        page = self.client.get("/notifications/")
        self.assertContains(page, "непрочитанных: 2")
        self.assertContains(page, "Посмотреть отклик", count=2)
        self.assertEqual(self.client.get(self.url).status_code, 405)
        self.assertEqual(ApplicationNotification.objects.filter(read_at__isnull=True).count(), 2)
        target = f"/room/?task={self.task.pk}#application-{self.notice.application_id}"
        self.assertRedirects(self.client.post(self.url), target)
        self.assertContains(self.client.get("/notifications/"), "непрочитанных: 1")

    def test_other_user_only_sees_empty_state(self):
        self.client.force_login(self.creator)
        page = self.client.get("/notifications/")
        self.assertContains(page, "Пока ничего нового.")
        self.assertContains(page, "На главную")
        self.assertNotContains(page, "Посмотреть отклик")
        self.assertEqual(self.client.post(self.url).status_code, 404)
        self.notice.refresh_from_db()
        self.assertIsNone(self.notice.read_at)
