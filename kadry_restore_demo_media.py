"""Repair known demo media references after the old Render disk disappeared.

Only exact observed legacy paths are changed. Extra pictures of these
confirmed demo works/tasks are repaired in the same transaction. The new
Cloudinary names make this operation idempotent on future starts.
"""
from itertools import cycle
import re

import cloudinary
from django.db import transaction

from catalog.models import CreatorProfile, PortfolioWork
from tasks.models import Task


# (observed original database filename, Cloudinary demo asset number)
AVATARS = {
    "avatars/7ecd40dcd6d44f8090efa3feb23dbac2.jpg": 2,    # Лина
    "avatars/fa6097f2a37047bdad4b3e12bc192848.jpg": 7,    # Мила
    "avatars/2cd366520e4b47c3b7f48efcf2125a91.jpg": 1,    # Ника
    "avatars/f3f5929281164d38ba588d45f794e637.jpg": 16,   # Вера
    "avatars/dc6e1932df794a9197ab9fcc9170c21c.jpg": 15,   # Студия Норд
}
# Cover image and thematic additional images for each existing work.
WORKS = {
    "covers/f0684b8310ac442da13d988b8c949a6a.jpg": (6, (2, 12)),
    "covers/ba167887d60e42fd8d1a3605a8f48ef4.jpg": (12, (6, 2)),
    "covers/10493301e77c463d920ddc00d0d960db.jpg": (14, (20, 5)),
    "covers/6703e15c473b45d3b241892bfff03740.jpg": (4, (7, 13)),
    "covers/1f665778a0e34ab29c07e3bee58dad0e.jpg": (11, (3, 10)),
    "covers/14fb1e7d44124a498f4620abaea35dc8.jpg": (1, (8, 9)),
    "covers/0297952b3671435d902c05ba727da4e5.jpg": (20, (16, 17)),
    "covers/18a78327d5ec460fb4ca72bc8e9291f5.jpg": (3, (19, 18)),
    "covers/4a809afafb5d4b37b3c6e337d1ce4e27.jpg": (15, (17, 18)),
}
TASKS = {
    "tasks/87d585db1a334a54a63590a276c9c145.jpg": (11, (3, 10)),
    "tasks/6d3d0c391f694cafb6b9c30ccf13c978.jpg": (15, (3, 17)),
    "tasks/e437cc761edb4404a5b5732b4bace899.jpg": (1, (8, 9)),
    "tasks/d366f0b37f94425ead5000aea5e1a872.jpg": (6, (2, 12)),
    "tasks/8c6ebe78ed3d4192a5db33fb0561a230.jpg": (7, (4, 13)),
    "tasks/13519587db2041359ee5f3ec5d79c0c3.jpg": (2, (12, 14)),
}
_LEGACY = re.compile(r"(?:portfolio|tasks)/[0-9a-f]{32}\.jpg\Z")


def _name(number):
    return f"kadry-demo-{number:02d}.jpg"


def _repair_group(model, mapping):
    changed = 0
    for old, (cover, extras) in mapping.items():
        for row in model.objects.select_for_update().filter(cover=old):
            # QuerySet.update avoids deleting the previously lost physical file.
            model.objects.filter(pk=row.pk, cover=old).update(cover=_name(cover))
            changed += 1
            choices = cycle(extras)
            for photo in row.photos.all():
                if _LEGACY.fullmatch(photo.image.name):
                    type(photo).objects.filter(pk=photo.pk, image=photo.image.name).update(
                        image=_name(next(choices))
                    )
                    changed += 1
    return changed


def restore():
    if cloudinary.config().cloud_name != "t0felimt":
        print("Skipping demo media repair: a different Cloudinary environment is configured.")
        return
    with transaction.atomic():
        changed = 0
        for old, number in AVATARS.items():
            changed += CreatorProfile.objects.filter(avatar=old).update(avatar=_name(number))
        changed += _repair_group(PortfolioWork, WORKS)
        changed += _repair_group(Task, TASKS)
    print(f"Cloudinary demo media repair: {changed} references updated.")
