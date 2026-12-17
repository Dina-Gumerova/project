from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from events.models import Application, Category, Event


class ApiTests(TestCase):
    def setUp(self):
        self.api = APIClient()
        self.user = get_user_model().objects.create_user("testuser", password="local-test-1234")
        self.event = Event.objects.first()

    def test_jwt_and_pagination(self):
        for name in ("events", "categories", "applications"):
            self.assertEqual(self.api.get(f"/api/{name}/").status_code, 401)
        tokens = self.api.post("/api/token/", {"username": "testuser", "password": "local-test-1234"}).data
        response = self.api.post("/api/token/refresh/", {"refresh": tokens["refresh"]})
        self.assertIn("access", response.data)
        self.api.credentials(HTTP_AUTHORIZATION="Bearer " + tokens["access"])
        page = self.api.get("/api/events/").data
        self.assertEqual(len(page["results"]), 5)
        self.assertTrue(page["next"])
        self.assertEqual(self.api.post("/api/events/", {}).status_code, 403)

    def test_request_lifecycle(self):
        self.api.force_authenticate(self.user)
        url = "/api/applications/"
        data = {"event": self.event.pk}
        response = self.api.post(url, data)
        self.assertEqual(response.status_code, 201)
        pk = response.data["id"]
        self.assertEqual(self.api.post(url, data).status_code, 400)
        item = url + str(pk) + "/"
        self.assertEqual(self.api.patch(item, {"comment": "Буду"}).status_code, 200)
        self.assertEqual(self.api.patch(item, {"status": "approved"}).status_code, 400)
        self.api.force_authenticate(get_user_model().objects.create_user("second"))
        self.assertEqual(self.api.get(item).status_code, 404)
        self.api.force_authenticate(self.user)
        self.assertEqual(self.api.delete(item).status_code, 204)
        self.assertFalse(Application.objects.exists())

    def test_staff_crud(self):
        self.user.is_staff = True
        self.api.force_authenticate(self.user)
        url = "/api/categories/"
        category = self.api.post(url, {"name": "Спорт"}).data
        item = f"{url}{category['id']}/"
        self.assertEqual(self.api.get(item).status_code, 200)
        self.assertEqual(self.api.put(item, {"name": "Спорт и отдых"}).status_code, 200)
        self.assertEqual(self.api.delete(item).status_code, 204)
        self.assertFalse(Category.objects.filter(pk=category["id"]).exists())
        self.assertEqual(self.api.delete(f"{url}{self.event.category_id}/").status_code, 400)
