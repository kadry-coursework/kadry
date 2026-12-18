from django.test import TestCase
from django.utils import timezone

from accounts.models import User
from catalog.models import CreatorCategory, CreatorProfile

from .models import ApplicationNotification, CreatorNotification, Task, TaskApplication, TaskPosition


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

    def test_creator_receives_acceptance_and_completion(self):
        room = f"/room/?task={self.task.pk}"
        self.client.force_login(self.owner)
        for _ in range(2):
            self.client.post(room, {"accept": self.notice.application_id})
        accepted = CreatorNotification.objects.get(kind=CreatorNotification.Kind.ACCEPTED)
        open_accepted = f"/notifications/creator/{accepted.pk}/open/"
        self.assertEqual(self.client.post(open_accepted).status_code, 404)

        self.client.force_login(self.creator)
        page = self.client.get("/notifications/")
        self.assertContains(page, "Вас приняли в команду задания «Съёмка»")
        self.assertContains(page, "Перейти в чат")
        self.assertContains(page, "непрочитанных: 1")
        self.assertRedirects(self.client.post(open_accepted), room + "#chat")
        accepted.refresh_from_db()
        self.assertIsNotNone(accepted.read_at)

        self.client.force_login(self.owner)
        for _ in range(2):
            self.client.post(room, {"action": "complete"})
        completed = CreatorNotification.objects.get(kind=CreatorNotification.Kind.COMPLETED)
        self.assertEqual(completed.recipient_id, self.creator.pk)
        self.client.force_login(self.creator)
        page = self.client.get("/notifications/")
        self.assertContains(page, "Задание «Съёмка» завершено")
        self.assertContains(page, "непрочитанных: 1")
        self.assertRedirects(self.client.post(f"/notifications/creator/{completed.pk}/open/"), room + "#about")
        completed.refresh_from_db()
        self.assertIsNotNone(completed.read_at)

        self.client.force_login(User.objects.get(nickname="alex"))
        self.assertContains(self.client.get("/notifications/"), "Пока ничего нового.")
