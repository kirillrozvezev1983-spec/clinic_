from datetime import timedelta

from django.contrib.auth.models import User
from django.utils import timezone
from rest_framework.test import APITestCase

from .models import Doctor


class ClinicApiTests(APITestCase):
    def setUp(self):
        self.doc = Doctor.objects.create(full_name='Тест Врач', specialty='Терапевт')
        self.admin = User.objects.create_user('adm', password='x12345', is_staff=True)
        self.when = (timezone.now() + timedelta(days=2)).replace(hour=10, minute=0, second=0, microsecond=0)

    def login(self, user, pwd):
        r = self.client.post('/api/v1/token/', {'username': user, 'password': pwd})
        self.assertEqual(r.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + r.data['access'])

    def test_full_flow(self):
        r = self.client.post('/api/v1/register/', {'username': 'p1', 'password': 'secret1'})
        self.assertEqual(r.status_code, 201)
        self.login('p1', 'secret1')
        # запись
        r = self.client.post('/api/v1/appointments/', {'doctor': self.doc.id,
                             'scheduled_at': self.when.isoformat(), 'reason': 'Кашель'})
        self.assertEqual(r.status_code, 201, r.data)
        aid = r.data['id']
        # занятое время нельзя
        self.assertEqual(self.client.post('/api/v1/appointments/', {'doctor': self.doc.id,
                         'scheduled_at': self.when.isoformat(), 'reason': 'x'}).status_code, 400)
        # будущий приём нельзя оценить
        self.assertEqual(self.client.patch(f'/api/v1/appointments/{aid}/', {'rating': 5}).status_code, 400)
        # пациент не видит админ-разделы и не может править врачей
        self.assertEqual(self.client.get('/api/v1/patients/').status_code, 403)
        self.assertEqual(self.client.post('/api/v1/doctors/', {'full_name': 'a', 'specialty': 'b'}).status_code, 403)
        # удаление своей записи
        self.assertEqual(self.client.delete(f'/api/v1/appointments/{aid}/').status_code, 204)

    def test_admin(self):
        self.client.post('/api/v1/register/', {'username': 'p2', 'password': 'secret1'})
        self.login('adm', 'x12345')
        self.assertEqual(self.client.get('/api/v1/patients/').data['count'], 1)
        self.assertEqual(self.client.post('/api/v1/doctors/', {'full_name': 'Н', 'specialty': 'К'}).status_code, 201)
        self.assertEqual(self.client.get(f'/api/v1/appointments/?doctor={self.doc.id}').status_code, 200)
        self.assertEqual(self.client.post('/api/v1/announcements/', {'title': 't', 'text': 'x', 'kind': 'promo'}).status_code, 201)
