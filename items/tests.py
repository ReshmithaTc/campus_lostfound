from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from .models import Item


class ItemModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('alice', password='pass12345')

    def test_item_str(self):
        item = Item.objects.create(
            title='Blue Backpack', description='desc', category='bags',
            status='lost', location='Canteen', date_reported='2026-07-20',
            reported_by=self.user, contact_info='alice@campus.edu',
        )
        self.assertEqual(str(item), '[Lost] Blue Backpack')


class ItemViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('bob', password='pass12345')
        self.item = Item.objects.create(
            title='ID Card', description='desc', category='id_card',
            status='found', location='Gate 2', date_reported='2026-07-22',
            reported_by=self.user, contact_info='bob@campus.edu',
        )

    def test_list_view_status_code(self):
        response = self.client.get(reverse('item_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'ID Card')

    def test_detail_view(self):
        response = self.client.get(reverse('item_detail', args=[self.item.pk]))
        self.assertEqual(response.status_code, 200)

    def test_create_requires_login(self):
        response = self.client.get(reverse('item_create'))
        self.assertEqual(response.status_code, 302)

    def test_create_logged_in(self):
        self.client.login(username='bob', password='pass12345')
        response = self.client.post(reverse('item_create'), {
            'title': 'Water Bottle', 'description': 'Steel bottle',
            'category': 'other', 'status': 'lost', 'location': 'Gym',
            'date_reported': '2026-07-24', 'contact_info': 'bob@campus.edu',
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Item.objects.filter(title='Water Bottle').exists())

    def test_resolve_only_by_owner(self):
        other = User.objects.create_user('eve', password='pass12345')
        self.client.login(username='eve', password='pass12345')
        response = self.client.post(reverse('item_resolve', args=[self.item.pk]))
        self.item.refresh_from_db()
        self.assertFalse(self.item.is_resolved)
