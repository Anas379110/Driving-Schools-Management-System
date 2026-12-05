from django.contrib import admin

from .models import Branch, Instructor, Vehicle

admin.site.register(Branch)
admin.site.register(Instructor)
admin.site.register(Vehicle)
