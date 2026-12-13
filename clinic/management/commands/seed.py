"""Заполняет БД демо-данными и создаёт админов с разными правами: python manage.py seed"""
from datetime import timedelta

from django.contrib.auth.models import Group, Permission, User
from django.core.management.base import BaseCommand
from django.utils import timezone

from clinic.models import Announcement, Appointment, Doctor, GalleryImage


def make_admin(username, password, group):
    user, _ = User.objects.get_or_create(username=username, defaults={'is_staff': True})
    user.is_staff = True
    user.set_password(password)
    user.save()
    user.groups.add(group)


class Command(BaseCommand):
    def handle(self, *args, **opts):
        # Группа 1: контент-менеджер — только объявления и альбом
        content, _ = Group.objects.get_or_create(name='Контент-менеджер')
        content.permissions.set(Permission.objects.filter(
            content_type__app_label='clinic', content_type__model__in=['announcement', 'galleryimage']))
        # Группа 2: регистратор — врачи и записи
        reg, _ = Group.objects.get_or_create(name='Регистратор')
        reg.permissions.set(Permission.objects.filter(
            content_type__app_label='clinic', content_type__model__in=['doctor', 'appointment']))

        # Суперадмин (все права) и два админа с ограниченными правами
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@clinic.local', 'admin12345')
        make_admin('content', 'content12345', content)
        make_admin('registrar', 'registrar12345', reg)

        docs = [('Иванов Алексей Петрович', 'Терапевт'), ('Каримова Дилноза Рустамовна', 'Кардиолог'),
                ('Смирнова Елена Игоревна', 'Невролог'), ('Юсупов Бахтиёр Азизович', 'Хирург')]
        for name, spec in docs:
            Doctor.objects.get_or_create(full_name=name, defaults={
                'specialty': spec, 'bio': f'{spec}, опыт работы более 10 лет.'})

        if not Announcement.objects.exists():
            Announcement.objects.create(kind='event', title='День открытых дверей',
                                        text='Бесплатные консультации специалистов в первую субботу месяца.')
            Announcement.objects.create(kind='promo', title='Скидка 20% на check-up',
                                        text='Комплексное обследование со скидкой до конца месяца.')
        # Фото альбома лежат в client/images (сайт открывается на порту 5500)
        GalleryImage.objects.filter(image_url__contains='picsum').delete()
        GalleryImage.objects.filter(image_url__contains='wikimedia').delete()
        if not GalleryImage.objects.exists():
            base = 'http://127.0.0.1:5500/images/'
            photos = [
                ('Здание клиники', 'facade.svg'),
                ('Регистратура', 'reception.svg'),
                ('Зал ожидания', 'waiting.svg'),
                ('Кабинет врача', 'office.svg'),
                ('Лаборатория', 'lab.svg'),
            ]
            for title, file in photos:
                GalleryImage.objects.create(title=title, image_url=base + file)
        patient, _ = User.objects.get_or_create(username='patient', defaults={
            'first_name': 'Тест', 'last_name': 'Пациент'})
        patient.set_password('patient12345')
        patient.save()
        if not Appointment.objects.exists():
            past = timezone.now().replace(minute=0, second=0, microsecond=0) - timedelta(days=3)
            Appointment.objects.create(patient=patient, doctor=Doctor.objects.first(),
                                       scheduled_at=past.replace(hour=10), reason='Головная боль', rating=5)
        self.stdout.write(self.style.SUCCESS('Готово. admin/admin12345, content/content12345, '
                                             'registrar/registrar12345, patient/patient12345'))
