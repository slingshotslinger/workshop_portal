from datetime import time, timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Workshop, WorkshopProposal


class WorkshopCRUDAndPaginationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('coordinator', 'coord@example.edu', 'StrongPass!234')
        self.future_date = timezone.localdate() + timedelta(days=7)

    def test_create_read_update_delete_workshop(self):
        # Unauthenticated create redirects to login
        resp = self.client.get(reverse('workshops:workshop_create'))
        self.assertEqual(resp.status_code, 302)

        self.client.force_login(self.user)
        create_resp = self.client.post(
            reverse('workshops:workshop_create'),
            {
                'title': 'Django Security Lab',
                'speaker_name': 'Dr. A. Menon',
                'speaker_email': 'amenon@example.edu',
                'session_date': self.future_date.isoformat(),
                'start_time': '10:00',
                'end_time': '12:30',
                'venue': 'Seminar Hall A',
                'seat_limit': 40,
                'status': Workshop.STATUS_UPCOMING,
                'description': 'Hands-on session covering CSRF, XSS, and ORM safety.',
            },
        )
        workshop = Workshop.objects.get(title='Django Security Lab')
        self.assertRedirects(create_resp, reverse('workshops:workshop_detail', args=[workshop.pk]))

        # Update
        update_resp = self.client.post(
            reverse('workshops:workshop_update', args=[workshop.pk]),
            {
                'title': 'Django Security Lab v2',
                'speaker_name': 'Dr. A. Menon',
                'speaker_email': 'amenon@example.edu',
                'session_date': self.future_date.isoformat(),
                'start_time': '10:00',
                'end_time': '13:00',
                'venue': 'Auditorium 1',
                'seat_limit': 60,
                'status': Workshop.STATUS_UPCOMING,
                'description': 'Updated hands-on session covering CSRF, XSS, and ORM safety.',
            },
        )
        self.assertRedirects(update_resp, reverse('workshops:workshop_detail', args=[workshop.pk]))
        workshop.refresh_from_db()
        self.assertEqual(workshop.title, 'Django Security Lab v2')
        self.assertEqual(workshop.seat_limit, 60)

        # Delete
        del_resp = self.client.post(reverse('workshops:workshop_delete', args=[workshop.pk]))
        self.assertRedirects(del_resp, reverse('workshops:workshop_list'))
        self.assertFalse(Workshop.objects.filter(pk=workshop.pk).exists())

    def test_workshop_validation_rejects_invalid_times_and_past_date(self):
        self.client.force_login(self.user)
        past_date = timezone.localdate() - timedelta(days=2)
        resp = self.client.post(
            reverse('workshops:workshop_create'),
            {
                'title': 'Invalid Workshop',
                'speaker_name': 'Dr. Test',
                'speaker_email': 'test@example.edu',
                'session_date': past_date.isoformat(),
                'start_time': '14:00',
                'end_time': '12:00',
                'venue': 'Lab 1',
                'seat_limit': 0,
                'status': Workshop.STATUS_UPCOMING,
                'description': 'Too short',
            },
        )
        self.assertEqual(resp.status_code, 200)
        self.assertFalse(Workshop.objects.filter(title='Invalid Workshop').exists())
        self.assertContains(resp, 'End time must be after start time')

    def test_pagination_five_per_page_and_invalid_page_handling(self):
        for i in range(7):
            Workshop.objects.create(
                title=f'Workshop {i + 1}',
                speaker_name='Prof. Speaker',
                speaker_email='speaker@example.edu',
                session_date=self.future_date + timedelta(days=i),
                start_time=time(10, 0),
                end_time=time(12, 0),
                venue=f'Room {i + 1}',
                seat_limit=30,
                description='Detailed workshop description for testing pagination.',
                created_by=self.user,
            )

        page1 = self.client.get(reverse('workshops:workshop_list'))
        self.assertEqual(len(page1.context['page_obj']), 5)

        page2 = self.client.get(reverse('workshops:workshop_list') + '?page=2')
        self.assertEqual(len(page2.context['page_obj']), 2)

        invalid = self.client.get(reverse('workshops:workshop_list') + '?page=abc')
        self.assertEqual(invalid.status_code, 200)
        self.assertEqual(invalid.context['page_obj'].number, 1)

        out_of_range = self.client.get(reverse('workshops:workshop_list') + '?page=999')
        self.assertEqual(out_of_range.status_code, 200)
        self.assertEqual(out_of_range.context['page_obj'].number, 2)

    def test_proposal_submission(self):
        resp = self.client.post(
            reverse('workshops:proposal_create'),
            {
                'proposed_title': 'Quantum Computing Intro',
                'speaker_name': 'Dr. R. Bose',
                'speaker_email': 'rbose@example.edu',
                'proposed_date': self.future_date.isoformat(),
                'duration_hours': '3.0',
                'venue': 'CS Lab 3',
                'expected_seats': 35,
                'description': 'Introduction to quantum gates, circuits, and Qiskit.',
            },
        )
        self.assertRedirects(resp, reverse('workshops:proposal_list'))
        self.assertTrue(WorkshopProposal.objects.filter(proposed_title='Quantum Computing Intro').exists())
