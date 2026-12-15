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

    def test_chat_navigation(self):
        self.assertContains(self.client.get("/messages/"), "/room/?task=1#chat")
        response = self.client.get("/room/?task=1")
        self.assertContains(response, 'data-channel="group"')
        self.assertContains(response, 'data-channel="owner"')
        self.assertContains(response, 'data-write="c2"')
        self.assertNotContains(response, 'data-channel="self"')
        self.assertEqual(self.client.get("/room/?task=999").status_code, 404)

    def test_organizer_channels(self):
        session = self.client.session
        session["preview_mode"] = "customer"
        session.save()
        response = self.client.get("/room/?task=2")
        self.assertNotContains(response, 'data-channel="owner"')
        self.assertContains(response, 'data-channel="c1"')
        self.assertContains(response, 'data-channel="group"')

    def test_featured_photos(self):
        response = self.client.get("/")
        for number in (14, 20, 18, 25):
            self.assertContains(response, f"/static/img/asset-{number}.jpeg")
