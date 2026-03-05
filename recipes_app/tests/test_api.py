from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from recipes_app.models import Recipe


class RecipeAPITestCaseHappy(APITestCase):
    """Happy path: allowed access (successful auth, 200, 201)."""

    def setUp(self):
        super().setUp()
        User = get_user_model()
        self.user = User.objects.create_user(username="testuser", password="testpass123")
        self.token = Token.objects.create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {self.token.key}")
        self.recipe = Recipe.objects.create(
            title="Detail Recipe",
            description="For detail retrieval test.",
            author=self.user,
        )

    def test_get_recipes_list_returns_200_ok(self):
        """GET /recipes-list/ as authenticated user returns list and status 200 OK."""
        response = self.client.get("/recipes-list/")
        self.assertEqual(response.status_code, 200)

    def test_post_recipes_list_creates_recipe_returns_201_created(self):
        """POST /recipes-list/ with auth creates a recipe and returns 201 Created."""
        data = {
            "title": "Test Recipe",
            "description": "A test recipe description.",
            "author": self.user.id,
        }
        response = self.client.post("/recipes-list/", data=data, format="json")
        self.assertEqual(response.status_code, 201)

    def test_logged_in_user_can_create_recipe_returns_201_created(self):
        """As a logged-in user (authenticated via token), create a recipe; expect 201 Created."""
        data = {
            "title": "Recipe by logged-in user",
            "description": "Created with token auth.",
            "author": self.user.id,
        }
        response = self.client.post("/recipes-list/", data=data, format="json")
        self.assertEqual(response.status_code, 201)

    def test_logged_in_user_retrieve_recipe_detail_returns_200_ok(self):
        """Retrieve recipe detail as logged-in user; expect 200 OK."""
        url = reverse("recipe-detail", kwargs={"pk": self.recipe.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)


class RecipeAPITestCaseUnhappy(APITestCase):
    """Unhappy path: missing or wrong auth (e.g. 401, 403)."""

    def setUp(self):
        super().setUp()
        User = get_user_model()
        self.user = User.objects.create_user(username="anon", password="testpass123")
        self.recipe = Recipe.objects.create(
            title="Secret Recipe",
            description="Should not be visible without auth.",
            author=self.user,
        )

    def test_get_recipes_list_unauthenticated_returns_401_unauthorized(self):
        """GET /recipes-list/ without auth returns 401 Unauthorized."""
        response = self.client.get("/recipes-list/")
        self.assertEqual(response.status_code, 401)

    def test_get_recipe_detail_unauthenticated_returns_401_unauthorized(self):
        """GET recipe detail without auth returns 401 Unauthorized."""
        url = reverse("recipe-detail", kwargs={"pk": self.recipe.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 401)

    def test_post_recipes_list_unauthenticated_returns_401_unauthorized(self):
        """POST /recipes-list/ without auth returns 401 Unauthorized."""
        data = {
            "title": "Test Recipe",
            "description": "A test recipe description.",
        }
        response = self.client.post("/recipes-list/", data=data, format="json")
        self.assertEqual(response.status_code, 401)
