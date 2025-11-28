from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

# Register your models here.

class MyUserAdmin(UserAdmin):
    list_display = ('id', 'email', 'name', 'tc', 'is_admin')
    list_filter = ('is_admin',)
    fieldsets = (
        ('User Crediantials', {'fields': ('email', 'password')}),
        ('Permissions', {'fields': ('is_admin',)}),
        ('Personal info', {'fields': ('tc', 'name')}),
    )

    filter_horizontal = ()
    list_filter = ()
    fieldsets = ()

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'name', 'tc', 
                       'password1', 'password2'),
        }),
    )

    ordering = ('email',)
admin.site.register(User, MyUserAdmin)