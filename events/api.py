from django.db import IntegrityError, transaction
from django.db.models import ProtectedError
from rest_framework import permissions, serializers, viewsets

from .models import Application, Category, Event


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "created_at", "updated_at"]


class EventSerializer(serializers.ModelSerializer):
    class Meta:
        model = Event
        fields = ["id", "title", "category", "description", "date", "place",
                  "created_at", "updated_at"]


class ApplicationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Application
        fields = ["id", "event", "user", "comment", "status", "created_at", "updated_at"]
        read_only_fields = ["user"]
        validators = []

    def validate(self, attrs):
        user = self.context["request"].user
        if not user.is_staff and "status" in attrs:
            raise serializers.ValidationError("Статус назначает администратор.")
        if self.instance and "event" in attrs and attrs["event"] != self.instance.event:
            raise serializers.ValidationError("Мероприятие нельзя заменить.")
        if not self.instance and not attrs["event"].open:
            raise serializers.ValidationError("Мероприятие уже прошло.")
        return attrs


class CatalogPermission(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_staff or request.method in permissions.SAFE_METHODS


class CatalogViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated, CatalogPermission]


class CategoryViewSet(CatalogViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

    def perform_destroy(self, instance):
        try:
            instance.delete()
        except ProtectedError:
            raise serializers.ValidationError("В направлении ещё есть мероприятия.")


class EventViewSet(CatalogViewSet):
    queryset = Event.objects.all()
    serializer_class = EventSerializer


class ApplicationViewSet(viewsets.ModelViewSet):
    serializer_class = ApplicationSerializer
    queryset = Application.objects.all()

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return self.queryset.none()
        user = self.request.user
        return self.queryset.all() if user.is_staff else self.queryset.filter(user=user)

    def perform_create(self, serializer):
        try:
            with transaction.atomic():
                serializer.save(user=self.request.user)
        except IntegrityError:
            raise serializers.ValidationError("Вы уже подали заявку.")
