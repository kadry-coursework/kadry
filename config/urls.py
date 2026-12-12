from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.db import OperationalError, connection
from django.http import JsonResponse
from django.urls import path
from django.views.decorators.http import require_safe

from accounts import views as account_views
from accounts.forms import LoginForm
from catalog import views as catalog_views
from tasks import application_views, notification_views
from tasks import views as task_views
from wallets import views as wallet_views

from . import views


@require_safe
def health(request):
    try:
        connection.ensure_connection()
    except OperationalError:
        return JsonResponse({"status": "unavailable"}, status=503)
    return JsonResponse({"status": "ok"})


urlpatterns = [
    path("admin/", admin.site.urls),
    path("health/", health, name="health"),
    path("", views.home, name="home"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("tasks/", task_views.task_list, name="tasks"),
    path("tasks/create/", task_views.task_form, name="task_create"),
    path("tasks/confirm/<uuid:publication_key>/", task_views.task_resume, name="task_resume"),
    path("wallet/top-up/", wallet_views.top_up_view, name="wallet_top_up"),
    path(
        "wallet/top-up/<uuid:publication_key>/",
        wallet_views.top_up_view,
        name="wallet_top_up_for_task",
    ),
    path("tasks/<int:pk>/", task_views.task_detail, name="task_detail"),
    path("tasks/<int:pk>/apply/", application_views.apply, name="task_apply"),
    path("tasks/<int:pk>/apply/<uuid:review_key>/", application_views.resume_application, name="task_apply_resume"),
    path("tasks/<int:pk>/applications/", application_views.received_applications, name="task_applications"),
    path("wallet/top-up/application/<int:pk>/<uuid:review_key>/", wallet_views.top_up_view, name="wallet_top_up_for_application"),
    path("creators/", catalog_views.creators, name="creators"),
    path("creators/<int:pk>/", catalog_views.creator_detail, name="creator_detail"),
    path(
        "login/",
        auth_views.LoginView.as_view(
            template_name="users/login.html",
            authentication_form=LoginForm,
            next_page="dashboard",
        ),
        name="login",
    ),
    path("register/", account_views.register, name="register"),
    path("logout/", auth_views.LogoutView.as_view(next_page="home"), name="logout"),
    path("profile/", catalog_views.profile, name="profile"),
    path("services/new/", catalog_views.service_form, name="service_create"),
    path("services/<int:pk>/edit/", catalog_views.service_form, name="service_edit"),
    path("mine/", task_views.mine, name="mine"),
    path("room/", views.room, name="room"),
    path("messages/", views.messages, name="messages"),
    path("notifications/", notification_views.notifications, name="notifications"),
    path("notifications/<int:pk>/open/", notification_views.open_notification, name="notification_open"),
    path("prototype/", views.prototype, name="prototype"),
]
