from django.contrib import admin
from .models import Application, Category, Event

admin.site.site_header = "ДоброДесант"
admin.site.register(Category)


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ["title", "category", "date", "place"]
    list_filter = ["category", "date"]
    search_fields = ["title", "description", "place"]
    list_select_related = ["category"]


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ["user", "event", "status", "created_at"]
    list_editable = ["status"]
    list_filter = ["status", "event"]
    list_select_related = ["user", "event"]
