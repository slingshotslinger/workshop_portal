import io
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from PIL import Image

from .models import UserProfile


def make_test_image(fmt='PNG', name='avatar.png', size=(40, 40)):
    buf = io.BytesIO()
    img = Image.new('RGB', size, color=(30, 58, 95))
    img.save(buf, format=fmt)
    buf.seek(0)
    content_type = f'image/{fmt.lower()}'
    return SimpleUploadedFile(name, buf.read(), content_type=content_type)


class AuthAndProfileTests(TestCase):
    def test_signup_with_valid_image_and_login_logout(self):
        img = make_test_image('PNG', 'profile.png')
        resp = self.client.post(
            reverse('accounts:signup'),
            {
                'username': 'alice',
                'first_name': 'Alice',
                'last_name': 'Smith',
                'email': 'alice@example.edu',
                'department': 'Computer Science',
                'password1': 'StrongPass!234',
                'password2': 'StrongPass!234',
                'profile_image': img,
            },
        )
        self.assertRedirects(resp, reverse('workshops:workshop_list'))
        user = User.objects.get(username='alice')
        self.assertTrue(UserProfile.objects.filter(user=user).exists())
        self.assertTrue(bool(user.profile.profile_image))

        # Logout via POST
        logout_resp = self.client.post(reverse('accounts:logout'))
        self.assertRedirects(logout_resp, reverse('workshops:workshop_list'))

        # Login again
        login_resp = self.client.post(
            reverse('accounts:login'),
            {'username': 'alice', 'password': 'StrongPass!234'},
        )
        self.assertRedirects(login_resp, reverse('workshops:workshop_list'))

    def test_invalid_image_extension_rejected(self):
        bad_file = SimpleUploadedFile('notes.txt', b'not an image', content_type='text/plain')
        resp = self.client.post(
            reverse('accounts:signup'),
            {
                'username': 'bob',
                'first_name': 'Bob',
                'last_name': 'Lee',
                'email': 'bob@example.edu',
                'department': 'CS',
                'password1': 'StrongPass!234',
                'password2': 'StrongPass!234',
                'profile_image': bad_file,
            },
        )
        self.assertEqual(resp.status_code, 200)
        self.assertFalse(User.objects.filter(username='bob').exists())
        self.assertContains(resp, 'Unsupported image format')

    def test_oversized_image_rejected(self):
        oversized = SimpleUploadedFile('huge.png', b'0' * (2 * 1024 * 1024 + 100), content_type='image/png')
        resp = self.client.post(
            reverse('accounts:signup'),
            {
                'username': 'carol',
                'first_name': 'Carol',
                'last_name': 'Ray',
                'email': 'carol@example.edu',
                'department': 'CS',
                'password1': 'StrongPass!234',
                'password2': 'StrongPass!234',
                'profile_image': oversized,
            },
        )
        self.assertEqual(resp.status_code, 200)
        self.assertFalse(User.objects.filter(username='carol').exists())
        self.assertContains(resp, 'must not exceed 2 MB')

    def test_profile_image_replacement(self):
        user = User.objects.create_user('dave', 'dave@example.edu', 'StrongPass!234')
        UserProfile.objects.create(user=user, department='CS')
        self.client.force_login(user)

        new_img = make_test_image('WEBP', 'new_avatar.webp')
        resp = self.client.post(
            reverse('accounts:profile'),
            {
                'first_name': 'Dave',
                'last_name': 'Kim',
                'email': 'dave@example.edu',
                'department': 'Data Science',
                'bio': 'PG Researcher',
                'profile_image': new_img,
            },
        )
        self.assertRedirects(resp, reverse('accounts:profile'))
        user.refresh_from_db()
        self.assertEqual(user.profile.department, 'Data Science')
        self.assertTrue(user.profile.profile_image.name.endswith('.webp'))
