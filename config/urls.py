from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.db import OperationalError, connection
from django.http import JsonResponse
from django.urls import path
from django.views.decorators.http import require_safe

from accounts import views as account_views
from catalog import views as catalog_views
from tasks import application_views, notification_views, room
from tasks import views as task_views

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
    path("tasks/create/", task_views.task_create, name="task_create"),
    path("tasks/<int:pk>/", task_views.task_detail, name="task_detail"),
    path("tasks/<int:pk>/apply/", application_views.apply, name="task_apply"),
    path("creators/", catalog_views.creators, name="creators"),
    path("creators/<int:pk>/", catalog_views.creator_detail, name="creator_detail"),
    path("login/", account_views.sign_in, name="login"),
    path("register/", account_views.register, name="register"),
    path("logout/", auth_views.LogoutView.as_view(next_page="home"), name="logout"),
    path("profile/edit/", catalog_views.profile_edit, name="profile_edit"),
    path("services/<int:pk>/edit/", catalog_views.service_form, name="service_edit"),
    path("profile/works/team/", catalog_views.team_search, name="team_search"),
    path("works/<int:pk>/team/<int:user_id>/", catalog_views.work_member_profile, name="work_member_profile"),
    path("profile/works/new/", catalog_views.work_edit, name="work_new"),
    path("profile/works/<int:pk>/delete/", catalog_views.work_delete, name="work_delete"),
    path("profile/works/<int:pk>/edit/", catalog_views.work_edit, name="work_edit"),
    path("profile/works/<int:pk>/", catalog_views.my_work, name="my_work"),
    path("works/", catalog_views.gallery, name="gallery"),
    path("works/<int:pk>/", catalog_views.work_detail, name="work_detail"),
    path("profile/", catalog_views.profile, name="profile"),
    path("services/new/", catalog_views.service_form, name="service_create"),
    path("mine/", task_views.mine, name="mine"),
    path("mine/applications/", task_views.applications, name="applications"),
    path("room/chats/<int:pk>/messages/", room.history, name="chat_history"),
    path("room/", room.room, name="room"),
    path("messages/", room.messages, name="messages"),
    path("notifications/", notification_views.notifications, name="notifications"),
    path("notifications/<int:pk>/open/", notification_views.open_notification, name="notification_open"),
    path("notifications/creator/<int:pk>/open/", notification_views.open_creator_notification, name="creator_notification_open"),
    path("prototype/", views.prototype, name="prototype"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
