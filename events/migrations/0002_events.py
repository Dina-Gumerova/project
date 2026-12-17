from datetime import timedelta
from django.db import migrations
from django.utils import timezone


def fill(apps, schema_editor):
    Category = apps.get_model("events", "Category")
    Event = apps.get_model("events", "Event")
    items = [
        ("Эковолонтёрство", "Чистый лес", "Уберём мусор и высадим саженцы.", "Вход в лесопарк"),
        ("Помощь детям", "Подари улыбку детям", "Проведём мастер-класс по рисованию.", "Детская библиотека"),
        ("Зоозащита", "Помощь приюту «Хвостики»", "Уберём вольеры и выгуляем собак.", "Приют «Хвостики»"),
        ("Социальная помощь", "Встреча старших поколений", "Поможем гостям в зале.", "Дом культуры"),
        ("Эковолонтёрство", "Сбор макулатуры", "Взвесим бумагу и рассортируем картон.", "Студенческий центр"),
        ("Помощь детям", "Книжная полка", "Соберём книги для детского отделения.", "Центральная библиотека"),
    ]
    for number, (name, title, description, place) in enumerate(items, start=1):
        category, _ = Category.objects.get_or_create(name=name)
        Event.objects.create(category=category, title=title, description=description,
                             date=timezone.localdate() + timedelta(days=number * 7), place=place)


class Migration(migrations.Migration):
    dependencies = [("events", "0001_initial")]
    operations = [migrations.RunPython(fill, migrations.RunPython.noop)]
