from django.conf import settings
from django.db import models


class Doctor(models.Model):
    full_name = models.CharField('ФИО', max_length=150)
    specialty = models.CharField('Специальность', max_length=100)
    bio = models.TextField('О враче', blank=True)
    photo_url = models.URLField('Фото (ссылка)', blank=True)
    is_active = models.BooleanField('Работает', default=True)

    class Meta:
        ordering = ['full_name']
        verbose_name = 'Врач'
        verbose_name_plural = 'Врачи'

    def __str__(self):
        return f'{self.full_name} ({self.specialty})'


class Appointment(models.Model):
    patient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                related_name='appointments', verbose_name='Пациент')
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE,
                               related_name='appointments', verbose_name='Врач')
    scheduled_at = models.DateTimeField('Время приёма')
    reason = models.TextField('Причина посещения')
    rating = models.PositiveSmallIntegerField('Оценка за приём (1-5)', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-scheduled_at']
        verbose_name = 'Запись'
        verbose_name_plural = 'Записи'
        constraints = [
            # Один врач не может принять двух пациентов в одно и то же время
            models.UniqueConstraint(fields=['doctor', 'scheduled_at'], name='unique_doctor_slot'),
        ]

    def __str__(self):
        return f'{self.patient} → {self.doctor} {self.scheduled_at:%d.%m.%Y %H:%M}'


class Announcement(models.Model):
    EVENT, PROMO = 'event', 'promo'
    KINDS = [(EVENT, 'Событие'), (PROMO, 'Акция')]

    kind = models.CharField('Тип', max_length=10, choices=KINDS, default=EVENT)
    title = models.CharField('Заголовок', max_length=200)
    text = models.TextField('Текст')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Объявление'
        verbose_name_plural = 'Доска объявлений'

    def __str__(self):
        return self.title


class GalleryImage(models.Model):
    title = models.CharField('Подпись', max_length=150)
    image_url = models.URLField('Ссылка на фото')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Фото'
        verbose_name_plural = 'Альбом клиники'

    def __str__(self):
        return self.title
