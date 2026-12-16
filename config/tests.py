from pathlib import Path

from django.conf import settings
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse


class NavigationTests(TestCase):
    def test_guest_pages(self):
        for url in ("/", "/tasks/", "/creators/", "/tasks/1/", "/creators/1/"):
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertContains(response, '<dialog id="auth"', count=1)
                self.assertNotContains(response, 'class="iconbtn"')
        for action in ("login", "register"):
            self.assertRedirects(self.client.get(reverse(action)), f"/?auth={action}")

    def test_demo_session(self):
        data = {"email": "demo@example.com", "password": "test1234", "next": "/tasks/1/apply/"}
        response = self.client.post("/login/", data, HTTP_ACCEPT="application/json")
        self.assertEqual(response.json(), {"redirect": data["next"]})
        self.assertRedirects(self.client.get("/"), "/dashboard/")
        for url in ("/dashboard/", "/mine/", "/mine/?status=completed", "/mine/applications/",
                    "/profile/", "/room/?task=2", "/messages/", "/notifications/", "/tasks/1/apply/"):
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertContains(response, 'class="iconbtn"', count=3)
                self.assertNotContains(response, '<dialog id="auth"')
        self.assertRedirects(self.client.post("/logout/"), "/")
        self.assertNotIn("preview_nick", self.client.session)

    def test_demo_registration(self):
        data = {"email": "demo@example.com", "password": "test1234", "nickname": "studio",
                "mode": "customer", "next": "//example.org"}
        self.assertEqual(self.client.post("/register/", {}).status_code, 400)
        self.assertRedirects(self.client.post("/register/", data), "/profile/")
        self.assertContains(self.client.get("/mine/"), "Создать задание")
        self.assertNotIn("password", self.client.session)
        self.assertNotIn("email", self.client.session)

    def login(self, mode="creator"):
        return self.client.post("/login/", {"email": "demo@example.com", "password": "test1234", "mode": mode})

    def test_chat_navigation(self):
        self.login()
        self.assertContains(self.client.get("/messages/"), "/room/?task=1#chat")
        response = self.client.get("/room/?task=1")
        self.assertContains(response, 'data-channel="group"')
        self.assertContains(response, 'data-channel="owner"')
        self.assertContains(response, 'data-write="c2"')
        self.assertNotContains(response, 'data-channel="self"')
        self.assertEqual(self.client.get("/room/?task=999").status_code, 404)

    def test_organizer_channels(self):
        self.login("customer")
        response = self.client.get("/room/?task=2")
        self.assertNotContains(response, 'data-channel="owner"')
        self.assertContains(response, 'data-channel="c1"')
        self.assertContains(response, 'data-channel="group"')

    def test_featured_photos(self):
        response = self.client.get("/")
        for number in (14, 20, 18, 25):
            self.assertContains(response, f"/static/img/asset-{number}.jpeg")

    def test_guest_private_pages(self):
        for path in ("/dashboard/", "/mine/", "/room/", "/messages/", "/notifications/", "/profile/",
                     "/tasks/create/", "/tasks/1/apply/", "/works/", "/mine/applications/"):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 302)
                self.assertTrue(response.url.startswith("/?auth=login&"))

    def test_mode_navigation(self):
        self.login("customer")
        home = self.client.get("/dashboard/")
        self.assertContains(home, "Найти креатора")
        self.assertNotContains(home, "account-action")
        self.assertNotContains(home, "account-tabs")
        self.assertNotContains(home, "Мои отклики")
        self.assertNotContains(self.client.get("/tasks/1/"), "/tasks/1/apply/")
        self.assertNotContains(self.client.get("/profile/"), "Добавить работу")
        for path in ("/mine/applications/", "/tasks/1/apply/", "/profile/works/new/", "/services/new/"):
            self.assertRedirects(self.client.get(path), "/profile/")
        self.assertEqual(self.client.get("/profile/mode/").status_code, 405)
        self.assertEqual(self.client.post("/profile/mode/", {"mode": "bad"}).status_code, 400)
        self.assertRedirects(self.client.post("/profile/mode/", {"mode": "creator"}), "/dashboard/")
        home = self.client.get("/dashboard/")
        self.assertNotContains(home, "Мои отклики")
        self.assertContains(self.client.get("/profile/"), "Мои отклики")
        self.assertContains(home, "Найти задание")
        for path in ("/creators/1/", "/tasks/", "/creators/", "/dashboard/"):
            self.assertNotContains(self.client.get(path), "/tasks/create/")
        self.assertRedirects(self.client.post("/tasks/create/"), "/profile/")
        self.assertContains(self.client.get("/works/"), "/works/1/")
        self.assertContains(self.client.get("/works/1/"), "/creators/1/")

    def test_portfolio(self):
        self.client.post("/register/", {"mode": "creator", "email": "demo@example.com",
                                         "password": "test1234", "nickname": "studio"})
        work = {"title": "Свет", "material": "https://example.com/photo", "team": "Анна"}
        self.assertRedirects(self.client.post("/profile/works/new/", work), "/profile/works/1/")
        work["title"] = "Новый свет"
        self.assertRedirects(self.client.post("/profile/works/1/edit/", work), "/profile/works/1/")
        self.assertContains(self.client.get("/profile/"), "Новый свет")
        self.assertEqual(self.client.get("/profile/works/0/").status_code, 404)
        self.client.post("/profile/mode/", {"mode": "customer"})
        self.assertRedirects(self.client.get("/profile/works/1/"), "/profile/")

    def test_demo_actions(self):
        self.login()
        reply = {"role": "Фотограф", "message": "Готов", "amount": "5000"}
        self.assertRedirects(self.client.post("/tasks/1/apply/", reply), "/mine/applications/")
        self.assertContains(self.client.get("/mine/applications/"), "5000")
        self.client.post("/profile/mode/", {"mode": "customer"})
        draft = {"title": "Тестовая съёмка", "description": "Идея", "city": "Москва", "date": "2027-01-02",
                 "requirements": "Студия", "category": "Фотограф", "count": 1, "budget": "6000"}
        self.assertRedirects(self.client.post("/tasks/create/", draft), "/mine/")
        self.assertContains(self.client.get("/mine/"), draft["title"])
        self.assertNotContains(self.client.get("/mine/?status=completed"), draft["title"])
        self.client.post("/profile/mode/", {"mode": "creator"})
        self.assertNotContains(self.client.get("/mine/"), draft["title"])

    def test_profile_editor(self):
        self.login()
        response = self.client.get("/profile/edit/")
        self.assertFalse(response.context["form"].is_bound)
        self.assertContains(response, 'value="anna.morozova"')
        path = Path(settings.BASE_DIR, "static/img/asset-24.jpeg")
        fields = {"first_name": "Ирина", "nick": "irina", "specialties": ["Модель", "Стилист"]}
        image = SimpleUploadedFile("avatar.jpeg", path.read_bytes(), "image/jpeg")
        self.assertRedirects(self.client.post("/profile/edit/", dict(fields, avatar=image)), "/profile/")
        self.client.post("/profile/mode/", {"mode": "customer"})
        customer = self.client.get("/profile/")
        self.assertNotContains(customer, "Ирина")
        self.assertNotContains(customer, "Мои отклики")
        self.assertContains(customer, "Мои задания")
        self.client.post("/profile/mode/", {"mode": "creator"})
        profile = self.client.get("/profile/")
        self.assertContains(profile, "Модель, Стилист")
        self.assertContains(profile, "data:image/jpeg;base64,")
        self.assertContains(profile, "https://t.me/igrikexe")
        self.client.post("/profile/edit/", dict(fields, remove_avatar="on"))
        self.assertNotContains(self.client.get("/profile/"), "data:image/jpeg;base64,")
        self.assertNotContains(self.client.get("/profile/"), "asset-21.jpeg")

    def test_new_profile_and_services(self):
        self.client.post("/register/", {"mode": "creator", "email": "new@example.com",
                                         "password": "test1234", "nickname": "fresh"})
        profile = self.client.get("/profile/")
        self.assertNotContains(profile, "Анна Морозова")
        self.assertNotContains(profile, "Свет и силуэт")
        data = {"title": "Съёмка", "description": "На улице", "price": "2500"}
        self.assertRedirects(self.client.post("/services/new/", data), "/profile/#services")
        self.assertContains(self.client.get("/profile/"), "На улице")
        self.client.post("/services/1/edit/", dict(data, description="В студии"))
        self.assertContains(self.client.get("/profile/"), "В студии")

    def test_delete_work(self):
        self.login()
        self.assertNotContains(self.client.get("/profile/works/new/"), "Удалить работу")
        self.assertContains(self.client.get("/profile/works/1/edit/"), "Удалить работу")
        url = "/profile/works/1/delete/"
        self.assertEqual(self.client.get(url).status_code, 405)
        self.assertRedirects(self.client.post(url), "/profile/")
        self.assertEqual(self.client.post(url).status_code, 404)
        self.assertNotContains(self.client.get("/profile/"), "Свет и силуэт")
        self.assertContains(self.client.get("/profile/works/2/"), "Между строк")
