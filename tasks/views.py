from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.db.models import Count, Prefetch, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_http_methods, require_safe

from catalog.models import CreatorCategory, remove_photo_after_commit

from .forms import Positions, TaskForm
from .models import Task, TaskApplication, TaskPosition


def task_card(task):
    positions = list(task.positions.all())
    roles = [(p.category.name, p.count, f"{p.budget_max:.0f} ₽", p.count - p.taken) for p in positions]
    return {
        "photos": task.photos.all(),
        "recruitment": positions,
        "id": task.pk, "title": task.title, "description": task.description,
        "requirements": task.requirements, "city": task.city, "date": task.deadline,
        "author": f"@{task.author.nickname}",
        "roles": roles, "free": sum(role[3] for role in roles),
        "completed": task.status == Task.Status.COMPLETED,
        "image": task.cover.url if task.cover else "",
    }


def published_tasks():
    positions = TaskPosition.objects.select_related("category").annotate(taken=Count("applications__membership"))
    return Task.objects.filter(published_at__isnull=False).select_related("author").prefetch_related(
        Prefetch("positions", queryset=positions),
    ).order_by(
        "-published_at", "-pk",
    )


@require_safe
def task_list(request):
    query = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")
    city = request.GET.get("city", "")
    published = published_tasks().filter(status=Task.Status.ACTIVE)
    tasks = published
    if query:
        tasks = tasks.filter(Q(title__icontains=query) | Q(description__icontains=query))
    if category:
        tasks = tasks.filter(positions__category__name=category)
    if city:
        tasks = tasks.filter(city=city)
    return render(request, "tasks/list.html", {
        "tasks": [task_card(t) for t in tasks],
        "categories": CreatorCategory.objects.values_list("name", flat=True),
        "cities": published.order_by("city").values_list("city", flat=True).distinct(),
        "query": query,
        "selected_category": category,
        "selected_city": city,
    })


@require_safe
def task_detail(request, pk):
    task = get_object_or_404(published_tasks(), pk=pk)
    return render(request, "tasks/detail.html", {"task": task_card(task)})


@login_required(login_url="login")
@require_http_methods(["GET", "HEAD", "POST"])
@transaction.atomic
def task_create(request):
    if request.user.is_blocked or request.user.account_type != "customer":
        raise PermissionDenied
    edit_id = request.GET.get("edit")
    instance = None
    initial = []
    submitting = request.method == "POST"
    if edit_id is not None:
        if not edit_id.isdecimal() or len(edit_id) > 18:
            raise Http404
        tasks = Task.objects.select_for_update() if submitting else Task.objects.all()
        instance = get_object_or_404(tasks, pk=edit_id, author=request.user, status=Task.Status.ACTIVE)
        initial = [{"category": p.category_id, "count": p.count, "budget": round(p.budget_max)}
                   for p in instance.positions.all()]
    data = request.POST if submitting else None
    files = request.FILES if submitting else None
    form = TaskForm(data, files, instance=instance, initial={"date": instance.deadline} if instance else {})
    positions = Positions(data, prefix="positions", initial=initial)
    if form.is_valid() and positions.is_valid():
        task = form.save(commit=False)
        task.author = request.user
        task.deadline = form.cleaned_data["date"]
        task.published_at = task.published_at or timezone.now()
        try:
            save_positions(task, [row for row in positions.cleaned_data if row])
        except ValidationError as error:
            form.add_error(None, error)
        else:
            save_references(task, form.cleaned_data["kept_photos"], form.cleaned_data["references"])
            if edit_id:
                return redirect(reverse("room", query={"task": task.pk}))
            return redirect("mine")
    return render(request, "tasks/create.html", {"form": form, "positions": positions, "editing": edit_id})


@transaction.atomic
def save_positions(task, rows):
    task.save()
    by_category = {row["category"].pk: row for row in rows}
    for existing in task.positions.all():
        row = by_category.get(existing.category_id)
        if not row:
            if existing.applications.exists():
                raise ValidationError(f"Нельзя убрать позицию с откликами: {existing.category}.")
            existing.delete()
        elif row["count"] < existing.applications.filter(membership__isnull=False).count():
            raise ValidationError(f"Недостаточно мест для принятой команды: {existing.category}.")
    for row in rows:
        TaskPosition.objects.update_or_create(task=task, category=row["category"], defaults={
            "count": row["count"], "budget_min": row["budget"], "budget_max": row["budget"],
        })


def save_references(task, kept, uploads):
    entries = [(replacement or image.name, photo) for image, replacement, photo in kept]
    entries.extend((upload, None) for upload in uploads)
    cover, promoted = entries[0]
    if task.cover.name != cover:
        remove_photo_after_commit(task.cover)
        task.cover = cover
        task.save(update_fields=["cover"])

    remaining = {photo.pk: image for image, photo in entries[1:] if photo}
    for photo in task.photos.all():
        if photo.pk not in remaining:
            if promoted and photo.pk == promoted.pk and photo.image.name == cover:
                photo.image = ""
            photo.delete()
        elif photo.image.name != remaining[photo.pk]:
            remove_photo_after_commit(photo.image)
            photo.image = remaining[photo.pk]
            photo.save(update_fields=["image"])
    for image, photo in entries[1:]:
        if photo is None:
            task.photos.create(image=image)


@login_required(login_url="login")
@require_safe
def mine(request):
    completed = request.GET.get("status") == "completed"
    organizer = request.user.account_type == "customer"
    items = published_tasks().filter(status=Task.Status.COMPLETED if completed else Task.Status.ACTIVE)
    if organizer:
        items = items.filter(author=request.user).prefetch_related("positions__applications")
    else:
        items = items.filter(positions__applications__membership__isnull=False,
                             positions__applications__creator__user=request.user).distinct()
    cards = []
    for item in items:
        card = task_card(item)
        if organizer:
            card["reply_count"] = sum(len(p.applications.all()) for p in item.positions.all())
        cards.append(card)
    return render(request, "orders/mine.html", {
        "tasks": cards, "organizer": organizer, "completed": completed,
    })


@login_required(login_url="login")
@require_safe
def applications(request):
    if request.user.account_type != "creator":
        return redirect("profile")
    replies = TaskApplication.objects.filter(creator__user=request.user).select_related(
        "position__category", "position__task__author",
    )
    items = [
        {"id": reply.task_id, "title": reply.task.title, "author": f"@{reply.task.author.nickname}",
         "city": reply.task.city, "date": reply.task.deadline, "completed": reply.task.status == "completed",
         "reply": {"role": reply.position.category.name, "amount": reply.amount, "message": reply.message,
                   "status": reply.get_status_display(), "accepted": reply.status == "accepted"}}
        for reply in replies
    ]
    return render(request, "orders/mine.html", {"tasks": items, "applications": True})
