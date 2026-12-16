from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path
from . import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.home, name="home"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("tasks/", views.tasks, name="tasks"),
    path("tasks/create/", views.task_create, name="task_create"),
    path("tasks/<int:pk>/", views.task_detail, name="task_detail"),
    path("tasks/<int:pk>/apply/", views.task_apply, name="task_apply"),
    path("creators/", views.creators, name="creators"),
    path("creators/<int:pk>/", views.creator_detail, name="creator_detail"),
    path("login/", views.login_preview, name="login"),
    path("register/", views.register_preview, name="register"),
    path("logout/", auth_views.LogoutView.as_view(next_page="home"), name="logout"),
    path("profile/edit/", views.profile_edit, name="profile_edit"),
    path("services/<int:pk>/edit/", views.service_create, name="service_edit"),
    path("profile/mode/", views.switch_mode, name="switch_mode"),
    path("profile/works/new/", views.work_edit, name="work_new"),
    path("profile/works/<int:pk>/delete/", views.work_delete, name="work_delete"),
    path("profile/works/<int:pk>/edit/", views.work_edit, name="work_edit"),
    path("profile/works/<int:pk>/", views.my_work, name="my_work"),
    path("works/", views.gallery, name="gallery"),
    path("works/<int:pk>/", views.work_detail, name="work_detail"),
    path("profile/", views.profile, name="profile"),
    path("services/new/", views.service_create, name="service_create"),
    path("mine/", views.mine, name="mine"),
    path("mine/applications/", views.applications, name="applications"),
    path("room/", views.room, name="room"),
    path("messages/", views.messages, name="messages"),
    path("notifications/", views.notifications, name="notifications"),
    path("prototype/", views.prototype, name="prototype"),
]

