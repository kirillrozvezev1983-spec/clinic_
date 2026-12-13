from django.contrib.auth.models import User
from django.utils import timezone
from rest_framework import serializers

from .models import Doctor, Appointment, Announcement, GalleryImage


class RegisterSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'password', 'first_name', 'last_name', 'email']
        extra_kwargs = {'password': {'write_only': True, 'min_length': 6}}

    # create_user сам хэширует пароль
    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'email', 'is_staff']
        read_only_fields = ['is_staff']


class PatientSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'email']


class DoctorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Doctor
        fields = '__all__'


class AppointmentSerializer(serializers.ModelSerializer):
    doctor_name = serializers.CharField(source='doctor.full_name', read_only=True)
    patient_name = serializers.CharField(source='patient.username', read_only=True)

    class Meta:
        model = Appointment
        fields = ['id', 'patient', 'patient_name', 'doctor', 'doctor_name',
                  'scheduled_at', 'reason', 'rating', 'created_at']
        read_only_fields = ['patient', 'created_at']

    def validate(self, data):
        doctor = data.get('doctor', getattr(self.instance, 'doctor', None))
        time = data.get('scheduled_at', getattr(self.instance, 'scheduled_at', None))
        # нельзя записаться в прошлое
        if 'scheduled_at' in data and time < timezone.now():
            raise serializers.ValidationError('Нельзя записаться на прошедшее время')
        # у врача не может быть двух записей на одно время
        busy = Appointment.objects.filter(doctor=doctor, scheduled_at=time)
        if self.instance:
            busy = busy.exclude(pk=self.instance.pk)
        if busy.exists():
            raise serializers.ValidationError('Это время у врача уже занято')
        # оценку (1-5) можно поставить только после приёма
        rating = data.get('rating')
        if rating is not None:
            if not 1 <= rating <= 5:
                raise serializers.ValidationError('Оценка должна быть от 1 до 5')
            if time > timezone.now():
                raise serializers.ValidationError('Оценить можно только после приёма')
        return data


class AnnouncementSerializer(serializers.ModelSerializer):
    class Meta:
        model = Announcement
        fields = '__all__'


class GalleryImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = GalleryImage
        fields = '__all__'
