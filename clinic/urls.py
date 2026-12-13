from django.urls import include, path
from rest_framework.routers import SimpleRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from . import views

# Router сам создаёт маршруты list/detail для ViewSet-ов
router = SimpleRouter()
router.register('doctors', views.DoctorViewSet, basename='doctor')
router.register('appointments', views.AppointmentViewSet, basename='appointment')
router.register('patients', views.PatientViewSet, basename='patient')
router.register('announcements', views.AnnouncementViewSet, basename='announcement')
router.register('gallery', views.GalleryViewSet, basename='gallery')

urlpatterns = [
    path('register/', views.RegisterView.as_view()),
    path('token/', TokenObtainPairView.as_view()),      # выдаёт access + refresh
    path('token/refresh/', TokenRefreshView.as_view()),
    path('me/', views.MeView.as_view()),
    path('', include(router.urls)),
]
