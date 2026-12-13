from django.contrib.auth.models import User
from django.utils import timezone
from rest_framework import generics, viewsets
from rest_framework.exceptions import ValidationError

from .models import Doctor, Appointment, Announcement, GalleryImage
from .permissions import ReadOnly, IsAdmin, IsOwnerOrAdmin
from .serializers import (RegisterSerializer, UserSerializer, PatientSerializer, DoctorSerializer,
                          AppointmentSerializer, AnnouncementSerializer, GalleryImageSerializer)
from rest_framework.permissions import AllowAny, IsAuthenticated


# --------------------------------------- Регистрация и личный кабинет ---------------------------------------
class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = (AllowAny,)


class MeView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer

    def get_object(self):
        return self.request.user


# --------------------------------------- Врачи ---------------------------------------
class DoctorViewSet(viewsets.ModelViewSet):
    queryset = Doctor.objects.all()
    serializer_class = DoctorSerializer
    permission_classes = (ReadOnly,)


# --------------------------------------- Записи на приём ---------------------------------------
class AppointmentViewSet(viewsets.ModelViewSet):
    serializer_class = AppointmentSerializer
    permission_classes = (IsAuthenticated, IsOwnerOrAdmin)

    def get_queryset(self):
        queryset = Appointment.objects.all()
        # пациент видит только свои записи
        if not self.request.user.is_staff:
            return queryset.filter(patient=self.request.user)
        # админ видит все, можно отфильтровать: ?patient=1 или ?doctor=2
        patient = self.request.query_params.get('patient')
        doctor = self.request.query_params.get('doctor')
        if patient:
            queryset = queryset.filter(patient_id=patient)
        if doctor:
            queryset = queryset.filter(doctor_id=doctor)
        return queryset

    # пациент берётся из токена
    def perform_create(self, serializer):
        serializer.save(patient=self.request.user)

    # пациент не может удалить уже прошедший приём
    def perform_destroy(self, instance):
        if not self.request.user.is_staff and instance.scheduled_at < timezone.now():
            raise ValidationError('Нельзя удалить прошедший приём')
        instance.delete()


# --------------------------------------- Пациенты (только админ) ---------------------------------------
class PatientViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = User.objects.filter(is_staff=False)
    serializer_class = PatientSerializer
    permission_classes = (IsAdmin,)


# --------------------------------------- Объявления и альбом ---------------------------------------
class AnnouncementViewSet(viewsets.ModelViewSet):
    serializer_class = AnnouncementSerializer
    permission_classes = (ReadOnly,)

    # ?kind=event - события, ?kind=promo - акции
    def get_queryset(self):
        queryset = Announcement.objects.all()
        kind = self.request.query_params.get('kind')
        if kind:
            queryset = queryset.filter(kind=kind)
        return queryset


class GalleryViewSet(viewsets.ModelViewSet):
    queryset = GalleryImage.objects.all()
    serializer_class = GalleryImageSerializer
    permission_classes = (ReadOnly,)
