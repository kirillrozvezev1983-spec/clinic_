from django.contrib import admin

from .models import Doctor, Appointment, Announcement, GalleryImage

admin.site.register(Doctor)
admin.site.register(Appointment)
admin.site.register(Announcement)
admin.site.register(GalleryImage)
