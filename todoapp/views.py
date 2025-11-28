

from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from .serializer import *
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken



# Create your views here.

def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }



class UserRegisterView(APIView):
    permission_classes = [AllowAny]
    def post(self, request):
        serializer = UserRegistrationSerializer(data=request.data)

        if serializer.is_valid():
            user = serializer.save()
            token = get_tokens_for_user(user)
            return Response({'token':token, 
                            "msg": "User registered successfully"}, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
class UserLoginView(APIView):
    permission_classes = [AllowAny]
    def post(self, request):
        serializer = LoginSerializer(data=request.data)

        if serializer.is_valid(raise_exception=True):
            
            email = serializer.validated_data.get('email')
            password = serializer.validated_data.get('password')

            user = authenticate(email=email, password=password)
            
            if user is not None:
                token = get_tokens_for_user(user)
                return Response({'token':token,
                    "msg": "Login successful"}, status=status.HTTP_200_OK) 
            else:
                return Response({"error": {'non_feild_error':['email or password is not vaild']}}, status=status.HTTP_404_NOT_FOUND)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)#error in serializer
    


class ProfileView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        serializer = ProfileSerializer(request.user)
        return Response(serializer.data, status=status.HTTP_200_OK)
    


class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request):
        serializer = ChangePasswordSerializer(data=request.data, context={'user':request.user}) #pass user to serializer and validate there
        if serializer.is_valid(raise_exception=True):
            return Response({"msg":"Password changed successfully"}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    

class ChangePasswordEmailView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = ChangePasswordEmailSerializer(data=request.data)
        if serializer.is_valid(raise_exception=True):
            return Response({"msg":"Password reset link sent to your email"}, status=status.HTTP_200_OK)


class UserPasswordResetView(APIView):
    permission_classes = [AllowAny]
    
    def post(self, request, uid, token):
        serializer = UserPasswordResetSerializer(data=request.data, context={'uid':uid, 'token':token})
        if serializer.is_valid(raise_exception=True):
            return Response({"msg":"Password reset successful"}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    

class CreateTodoView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = CreateTodoSerializer(data=request.data,
                                          context={'user':request.user}
                                          )
        if serializer.is_valid():
            todo = serializer.save()
            return Response(
                {"msg":"Todo created successfully",
                 "todo":CreateTodoSerializer(todo).data},
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class ListTodoView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        todos = Todo.objects.filter(user=request.user)
        serializer = GetTodoSerializer(todos, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)\
        

class UpdateTodoView(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request, id):
        try:
            todo = Todo.objects.get(id=id, user=request.user)

            serializer = UpdateTodoSerializer(todo, data=request.data)

            if serializer.is_valid():
                updated_todo = serializer.save()

                return Response(
                    {"msg":"Todo updated successfully",
                    "todo":GetTodoSerializer(updated_todo).data},
                    status=status.HTTP_200_OK 
                )
            
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({"error": e}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
class DeleteTodoView(APIView):
    permission_classes = [IsAuthenticated]
    def delete(self, request, id):
        try:
        
            todo = Todo.objects.get(id=id, user=request.user)
            todo.delete()
            return Response({"msg":"Todo deleted successfully"}, status=status.HTTP_200_OK)
        
        except Todo.DoesNotExist:
            return Response({"error":"Todo not found"}, status=status.HTTP_404_NOT_FOUND)
        

