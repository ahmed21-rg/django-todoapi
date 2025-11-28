from rest_framework import serializers
from .models import *
from django.contrib.auth.password_validation import validate_password
from django.utils.encoding import smart_str, force_bytes, DjangoUnicodeDecodeError 
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from . import utils



class UserRegistrationSerializer(serializers.ModelSerializer):
    password2 = serializers.CharField(style={'input_type': 'password'}, write_only=True)
    class Meta:
        model = User
        fields = ['id', 'email', 'name', 'tc', 'password', 'password2'] 
        extra_kwargs = {
            'password1': {'write_only': True},
            'password2': {'write_only': True},
        }
    def validate(self, data):  #validate passwords
        if data['password'] != data['password2']:
            raise serializers.ValidationError("Passwords do not match.")
        validate_password(data['password'])
        return data
    

    def create(self, validate_data):
        return User.objects.create_user(**validate_data)
    

class LoginSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(max_length=255)
    password = serializers.CharField(style={'input_type': 'password'}, write_only=True)
    class Meta:
        model = User
        fields = ['email', 'password']


class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'email', 'name', 'tc', 'created_at', 'updated_at']


class ChangePasswordSerializer(serializers.Serializer):
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password], style={'input_type': 'password'})
    password2 = serializers.CharField(write_only=True, required=True, style={'input_type': 'password'})
    
    class Meta:
        fields = ['password', 'password2']

    def validate(self, data):
        password = data.get('password')
        password2 = data.get('password2')

        user = self.context.get('user') #taking the user from context

        if password != password2:
            raise serializers.ValidationError("Passwords do not match.")
        user.set_password(password)
        user.save()
        return data

class ChangePasswordEmailSerializer(serializers.Serializer):
    email = serializers.EmailField(max_length=255)

    class Meta:
        fields = ['email']

    def validate_email(self, value):
        email = value
        if User.objects.filter(email=email).exists():
            user = User.objects.get(email=email)
            #generating uid and token
            uid = urlsafe_base64_encode(force_bytes(user.id))
            token = PasswordResetTokenGenerator().make_token(user)

            link = f"http://localhost:8000/api/user/reset/{uid}/{token}"
            #sending email
            data = {'body' : 'Click the link to reset your password \n {link}',
            'subject' : 'Reset your password',
            'to_email' : user.email}
            utils.send_email(data)
            return value
        else:
            raise serializers.ValidationError("User with this email does not exist.")
        

class UserPasswordResetSerializer(serializers.Serializer):
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password], style={'input_type': 'password'})
    password2 = serializers.CharField(write_only=True, required=True, style={'input_type': 'password'})

    class Meta:
        fields = ['password', 'password2']

    def validate(self, data):
        try:
            password = data.get('password')
            password2 = data.get('password2')
            uid = self.context.get('uid')
            token = self.context.get('token')

            if password != password2:
                raise serializers.ValidationError("Passwords do not match.")
        
            id = smart_str(urlsafe_base64_decode(uid))  #decode uid to id and get user
            user = User.objects.get(id=id)
        
            if not PasswordResetTokenGenerator().check_token(user, token): #validate token
                raise serializers.ValidationError("Token is not valid or expired.")
        
            user.set_password(password)
            user.save()
            return data
        except DjangoUnicodeDecodeError:
            PasswordResetTokenGenerator().check_token(user, token)
            raise serializers.ValidationError("Token is not valid or expired.")
        


class CreateTodoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Todo
        fields = ['id', 'title', 'description', 'completed', 'created_at', 'updated_at']
    
    def create(self, validated_data):
        user = self.context.get('user')
        return Todo.objects.create(user=user, **validated_data)


class GetTodoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Todo
        fields = ['id', 'title', 'description', 'completed', 'created_at', 'updated_at']



class UpdateTodoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Todo
        fields = ['id', 'title', 'description', 'completed']

    def update(self, instance, validated_data):

        instance.title = validated_data.get('title', instance.title)
        instance.description = validated_data.get('description', instance.description)
        instance.completed = validated_data.get('completed', instance.completed)
        instance.save()
        return instance
    
