from django.test import Client, TestCase

from .models import User


class AccountTests(TestCase):
    credentials = {"email": "alex@example.org", "password": "Tea-forest-4829"}
    registration = {**credentials, "nickname": "alex", "mode": "creator"}

    def post(self, url, data):
        return self.client.post(url, data, HTTP_ACCEPT="application/json")

    def test_guest_auth_dialog(self):
        page = self.client.get("/")
        self.assertContains(page, 'id="authForm"')
        self.assertContains(page, 'id="kd-signup"')
        self.assertNotContains(page, "demo1234")
        self.assertRedirects(self.client.get("/register/"), "/?auth=register")
        self.assertRedirects(self.client.get("/login/"), "/?auth=login")

    def test_registration_login_logout(self):
        for mode in User.AccountType.values:
            data = {**self.registration, "mode": mode, "nickname": mode, "email": f"{mode}@example.org"}
            self.assertEqual(self.post("/register/", data).json(), {"redirect": "/profile/"})
            user = User.objects.get(nickname=mode)
            self.assertTrue(user.check_password(data["password"]))
            self.assertEqual(user.account_type, mode)
            self.assertEqual(self.client.session["_auth_user_id"], str(user.pk))
            self.assertContains(self.client.get("/profile/"), 'action="/logout/"')
            self.assertRedirects(self.client.get("/"), "/dashboard/")
            self.assertRedirects(self.client.post("/logout/"), "/")
            self.assertNotIn("_auth_user_id", self.client.session)

    def test_nickname_login_preserves_mode_and_next(self):
        User.objects.create_user(**self.credentials, nickname="alex", account_type="customer")
        result = self.post("/login/", {
            "nickname": "alex", "password": self.credentials["password"], "mode": "creator", "next": "/mine/",
        })
        self.assertEqual(result.json(), {"redirect": "/mine/"})
        self.assertEqual(User.objects.get().account_type, "customer")
        self.assertEqual(self.client.get("/mine/").status_code, 200)

    def test_invalid_login(self):
        User.objects.create_user(**self.credentials, nickname="alex")
        for data in (
            self.credentials,
            {"nickname": self.credentials["email"], "password": self.credentials["password"]},
            {"nickname": "alex", "password": "bad"},
        ):
            result = self.post("/login/", data)
            self.assertEqual(result.status_code, 400)
            self.assertIn("errors", result.json())
            self.assertNotIn("_auth_user_id", self.client.session)

    def test_admin_still_uses_email(self):
        User.objects.create_superuser(**self.credentials, nickname="admin")
        page = self.client.get("/admin/login/")
        self.assertEqual(page.context["next"], "/admin/")
        result = self.client.post("/admin/login/", {
            "next": page.context["next"],
            "username": self.credentials["email"], "password": self.credentials["password"],
        })
        self.assertRedirects(result, "/admin/")

    def test_invalid_registration(self):
        User.objects.create_user(**self.credentials, nickname="alex")
        result = self.post("/register/", {
            **self.registration, "email": "ALEX@example.org", "mode": "admin", "password": "1234",
        })
        self.assertEqual(result.status_code, 400)
        self.assertEqual(set(result.json()["errors"]), {"email", "nickname", "mode", "password"})
        self.assertEqual(User.objects.count(), 1)

    def test_external_redirect_is_ignored(self):
        for target in ("https://example.org/", "//example.org/"):
            result = self.post("/register/", {**self.registration, "next": target})
            self.assertEqual(result.json(), {"redirect": "/profile/"})
            User.objects.all().delete()
            self.client.logout()

    def test_private_redirect_and_csrf(self):
        page = self.client.get("/dashboard/", follow=True)
        self.assertContains(page, 'id="authForm"')
        self.assertEqual(page.request["QUERY_STRING"], "auth=login&next=%2Fdashboard%2F")
        client = Client(enforce_csrf_checks=True)
        self.assertEqual(client.post("/register/", self.registration).status_code, 403)
        client.get("/")
        data = {**self.registration, "csrfmiddlewaretoken": client.cookies["csrftoken"].value}
        self.assertRedirects(client.post("/register/", data), "/profile/")
