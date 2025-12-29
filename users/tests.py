from django.test import TestCase
from django.contrib.auth import get_user_model

User = get_user_model()

class PINLoginTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="testuser", pin="1234")
        self.user.save()

    def test_login_with_pin(self):
        response = self.client.post('/pin-login/', {'pin': '1234'})
        print(response.content.decode())
        self.assertEqual(response.status_code, 302)  # Redirect to secure page