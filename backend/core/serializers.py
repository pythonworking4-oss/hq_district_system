from rest_framework import serializers
from .models import District, Task, Submission, Profile
from django.contrib.auth.models import User

class DistrictSerializer(serializers.ModelSerializer):
    class Meta:
        model = District
        fields = ['id','code','name']

class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ['id','title','description','status','cutoff','created_at','schema']

class SubmissionSerializer(serializers.ModelSerializer):
    district = DistrictSerializer(read_only=True)
    submitted_by = serializers.CharField(source='submitted_by.username', read_only=True)
    class Meta:
        model = Submission
        fields = ['id','task','district','data','submitted_at','is_valid','validation_errors','submitted_by','submitted_from_ip']

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id','username','is_staff','email','groups']

class UserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    class Meta:
        model = User
        fields = ['username','email','password']

    def create(self, validated_data):
        u = User.objects.create_user(validated_data['username'], validated_data.get('email'), validated_data['password'])
        return u

class UserMeSerializer(serializers.Serializer):
    username = serializers.CharField()
    is_staff = serializers.BooleanField()
    groups = serializers.ListField(child=serializers.CharField())
    district_code = serializers.CharField(allow_null=True)
