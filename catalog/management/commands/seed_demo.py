from datetime import timedelta

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from accounts.models import User
from catalog.models import CreatorCategory, CreatorProfile, PortfolioWork, Service
from tasks.models import Task, TaskPosition


CREATORS = [
    ("vera_light", "Вера Лукина", "photographer", "camera", "Портрет в студии", 4500,
     "Снимаю портреты с импульсным светом. Помогу выбрать ракурс, отдам 8 кадров с ретушью."),
    ("lina_move", "Лина Волкова", "model", "mirror", "Съёмка лукбука", 3000,
     "Работаю в движении. Покажу посадку одежды в кадре и помогу снять короткие видео."),
    ("mila_style", "Мила Орлова", "stylist", "sport", "Подбор образов", 3500,
     "Соберу три комплекта по мудборду, проведу примерку и прослежу за деталями на площадке."),
    ("nika_makeup", "Ника Белова", "makeup_artist", "shadow", "Макияж для крупного плана", 2800,
     "Подготовлю кожу к съёмке и адаптирую макияж под свет. Остаюсь на смену образа."),
    ("zal_nord", "Студия Норд", "photo_studio", "studio", "Аренда зала с циклорамой", 2200,
     "Белая циклорама, гримёрная и три источника света. Ассистент поможет собрать схему освещения."),
]
WORKS = [
    (0, "lights", "По ту сторону света", "Студийный портрет", "Два круглых софтбокса остаются в кадре и подчёркивают силуэт."),
    (1, "blue", "Синий час", "Лукбук", "Лаконичная поза на границе синего света и глубокой тени."),
    (2, "rings", "Гранат", "Аксессуары", "Кольца на переднем плане и блик в очках на фоне красной стены."),
    (3, "focus", "Веснушки", "Бьюти", "Фокус на коже и глазах в резкой полосе на размытом портрете."),
    (4, "studio", "Белая циклорама", "Студия", "Схема для каталога с двумя источниками света и монитором для просмотра кадров."),
    (1, "wind", "На взмахе", "Движение", "Поворот головы и развевающиеся волосы задают ритм кадру."),
    (3, "tint", "Вишнёвый тон", "Косметика", "Мягкий румянец и макияж губ в палитре упаковки."),
    (0, "ice", "За рамкой", "Портрет", "Часть лица скрыта тенью. Взгляд остаётся в световом проёме."),
    (2, "sport", "Контактный лист", "Стайлинг", "Спортивные образы в движении и портреты в раскладке из полароидов."),
]
JOBS = [
    ("prints", "Лукбук весенней капсулы", "Снимем пять образов на светлом фоне. Важно показать движение ткани.", [0, 1, 2]),
    ("tint", "Кампания для линейки косметики", "Нужны три крупных плана с продуктом в руке и два портрета.", [3, 1]),
    ("rings", "Съёмка украшений на бордовом фоне", "Подберём перчатки и снимем серию с кольцами при жёстком свете.", [2, 0]),
    ("lights", "Чёрно-белый портрет", "Включим осветительные приборы в композицию. Нужен просторный зал.", [4, 1]),
    ("wind", "Движение в студии", "Соберём серию из шести динамичных кадров с вентилятором и цветным светом.", [0, 4, 2]),
    ("fig", "Предметная съёмка инжирного джема", "Снимем срез инжира и каплю джема на кремовом фоне. Оставим место под название продукта.", [0, 4]),
]


def photo(name):
    suffix = ".jpg" if name == "focus" else ".webp"
    path = settings.BASE_DIR / "catalog" / "demo_images" / (name + suffix)
    return ContentFile(path.read_bytes(), name=path.name)


def account(nick, name, kind):
    first, last = name.split(" ", 1)
    return User.objects.create_user(email=f"{nick}@example.invalid", nickname=nick,
                                    first_name=first, last_name=last, account_type=kind)


class Command(BaseCommand):
    help = "Добавить демонстрационные профили один раз. Уже существующие аккаунты не меняются."

    @transaction.atomic
    def handle(self, *args, **kwargs):
        nicks = [row[0] for row in CREATORS] + ["forma_demo", "muse_demo"]
        emails = [nick + "@example.invalid" for nick in nicks]
        if User.objects.filter(Q(nickname__in=nicks) | Q(email__in=emails)).exists():
            self.stdout.write("Демоаккаунты уже существуют или никнейм занят. Заполнение пропущено.")
            return
        categories = {c.code: c for c in CreatorCategory.objects.all()}
        profiles = []
        for nick, name, code, avatar, service, price, bio in CREATORS:
            user = account(nick, name, "creator")
            profile, _ = CreatorProfile.objects.update_or_create(
                user=user, defaults=dict(city="Москва", avatar=photo(avatar), description=bio))
            profile.specialties.add(categories[code])
            profiles.append(profile)
            Service.objects.create(profile=profile, title=service, description=bio,
                                   min_hourly_rate=price, max_hourly_rate=price + 1500)
        for owner, image, title, genre, text in WORKS:
            PortfolioWork.objects.create(profile=profiles[owner], title=title, genre=genre,
                                         about=text + " Демонстрационный референс.",
                                         role=categories[CREATORS[owner][2]].name,
                                         year=timezone.localdate().year, cover=photo(image))
        customers = []
        for nick, name, brand, img in [("forma_demo", "Елена Морозова", "Форма", "film"),
                                       ("muse_demo", "Саша Мирова", "Муза", "prints")]:
            user = account(nick, name, "customer")
            customers.append(user)
            CreatorProfile.objects.update_or_create(user=user, defaults=dict(
                city="Москва", company=brand, avatar=photo(img),
                customer_bio=f"Команда «{brand}». Организуем съёмки для каталогов и рекламы."))
        for index, (img, title, text, roles) in enumerate(JOBS):
            task = Task.objects.create(author=customers[index % 2], title=title,
                                       cover=photo(img), description=text, city="Москва",
                                       deadline=timezone.localdate() + timedelta(days=14 + 3 * index),
                                       published_at=timezone.now(),
                                       requirements="Смена 3 часа. В отклике укажите стоимость и приложите примеры работ.")
            for role in roles:
                low = [10000, 8000, 9000, 6000, 6000][role]
                TaskPosition.objects.create(task=task, category=categories[CREATORS[role][2]],
                                            budget_min=low, budget_max=low + 5000)
        self.stdout.write("Демоданные добавлены.")
