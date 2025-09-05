from django.contrib import admin
from .models import *

# Register your models here.
admin.site.register(Question)
admin.site.register(Answer)
admin.site.register(Notification)
admin.site.register(Follow)
admin.site.register(UserProfile)
admin.site.register(Message)

# collage admin here 

admin.site.register(CollageBooking)
admin.site.register(Contact)

class HotelImageAdmin(admin.StackedInline):
    model = Collage_Image

class HotelAdmin(admin.ModelAdmin):
    inlines = [HotelImageAdmin]

admin.site.register(Space,HotelAdmin)
admin.site.register(Collage_Image)