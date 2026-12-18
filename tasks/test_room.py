from uuid import uuid4

from django.test import TestCase
from django.utils import timezone

from accounts.models import User
from catalog.models import CreatorCategory, CreatorProfile
from .models import Chat, CreatorNotification, Message, Review, Task, TaskPosition, TeamMember
from .services import submit_application


class RoomTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user("owner@example.org", "owner")
        self.task = Task.objects.create(author=self.owner, deadline=timezone.localdate(),
                                        published_at=timezone.now(), cover="tasks/test.jpg", title="Проект")
        self.room = f"/room/?task={self.task.pk}"
        category = CreatorCategory.objects.get(code="photographer")
        TaskPosition.objects.create(task=self.task, category=category, count=2, budget_min=50, budget_max=50)
        self.replies = []
        for name in ("alex", "sam", "other"):
            user = User.objects.create_user(f"{name}@example.org", name, account_type="creator")
            CreatorProfile.objects.create(user=user).specialties.add(category)
            self.replies.append(submit_application(task_id=self.task.pk, user=user, role=category.name,
                                                   message=name, amount=150))
        self.client.force_login(self.owner)

    def test_membership_messages_and_reviews(self):
        first, second, extra = self.replies
        for reply in (first, first, second, extra):
            self.assertRedirects(self.client.post(self.room, {"accept": reply.pk}), self.room + "#team")
        self.assertEqual(TeamMember.objects.count(), 2)
        self.assertEqual(Chat.objects.count(), 4)
        group = Chat.objects.get(key="group")
        self.assertEqual(group.members.count(), 3)
        private = Chat.objects.exclude(key="group").filter(members=first.creator.user).get(members=second.creator.user)
        url = f"/room/chats/{private.pk}/messages/"
        self.assertEqual(self.client.get(url).status_code, 404)
        self.client.force_login(first.creator.user)
        page = self.client.get(self.room)
        self.assertContains(page, "Общий чат")
        self.assertContains(page, "2 из 2 мест занято")
        self.assertContains(page, "Профиль ↗", count=1)
        self.assertContains(page, "data-write=", count=2)
        self.assertContains(self.client.get("/messages/"), "Проект")
        payload = {"message": "Привет!", "client_id": str(uuid4())}
        for _ in range(2):
            self.assertEqual(self.client.post(url, payload).status_code, 200)
        message = Message.objects.get()
        self.client.force_login(second.creator.user)
        self.assertEqual(self.client.get(url).json()["messages"][0]["body"], "Привет!")
        self.assertEqual(self.client.get(url, {"after": message.pk}).json()["messages"], [])
        self.assertEqual(self.client.post(self.room, {"action": "complete"}).status_code, 404)
        self.client.force_login(extra.creator.user)
        self.assertEqual(self.client.get(f"/room/chats/{group.pk}/messages/").status_code, 404)
        self.client.force_login(self.owner)
        self.client.post(self.room, {"action": "complete"})
        recipients = CreatorNotification.objects.filter(task=self.task, kind=CreatorNotification.Kind.COMPLETED)
        self.assertCountEqual(
            recipients.values_list("recipient_id", flat=True),
            [first.creator.user_id, second.creator.user_id],
        )
        self.assertContains(self.client.get(self.room), "Оставить отзыв")
        for score in (4, 5):
            self.client.post(self.room, {"review": first.creator.user_id, "text": "Отлично", "rating": score})
        self.assertEqual(Review.objects.get().rating, 5)
        self.client.force_login(first.creator.user)
        self.assertEqual(self.client.post(url, payload).status_code, 403)
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertContains(self.client.get("/mine/?status=completed"), "Проект")

    def test_edit_preserves_candidates_and_positions(self):
        category = CreatorCategory.objects.get(code="photographer")
        second = CreatorCategory.objects.get(code="model")
        url = f"/tasks/create/?edit={self.task.pk}"
        self.assertContains(self.client.get(url), "Редактировать задание")
        data = {
            "title": "Изменено", "description": "Серия", "city": "Москва", "date": "2027-01-15",
            "requirements": "Студия", "positions-TOTAL_FORMS": 2, "positions-INITIAL_FORMS": 1,
            "positions-0-category": category.pk, "positions-0-count": 2, "positions-0-budget": 500,
            "positions-1-category": second.pk, "positions-1-count": 1, "positions-1-budget": 200,
        }
        self.assertRedirects(self.client.post(url, data), self.room)
        self.assertEqual(self.task.positions.count(), 2)
        self.assertEqual(self.task.positions.get(category=category).applications.count(), 3)
        data["positions-1-category"] = category.pk
        self.assertContains(self.client.post(url, data), "Для одной специальности")
        self.client.force_login(self.replies[0].creator.user)
        self.assertEqual(self.client.post(url, data).status_code, 403)
