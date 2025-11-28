
from django.urls import path, include
from .views import *




urlpatterns = [
    path('register/', UserRegisterView.as_view(), name='register'),
    path('login/', UserLoginView.as_view(), name='login'),
    path('profile/', ProfileView.as_view(), name='profile'),
    path('changepassword/', ChangePasswordView.as_view(), name='changepassword'),
    path('send-resest-password-email/', ChangePasswordEmailView.as_view(), name='send-reset-password-email'),
    path('reset-password/<uid>/<token>/', UserPasswordResetView.as_view(), name='reset-password'),
    path('createtodo/', CreateTodoView.as_view(), name='createtodo'),
    path('todos/', ListTodoView.as_view(), name='todos'),
    path('updatetodo/<int:id>/', UpdateTodoView.as_view(), name='updatetodo'),
    path('deletetodo/<int:id>/', DeleteTodoView.as_view(), name='deletetodo'),
]