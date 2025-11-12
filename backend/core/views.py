from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from .models import District, Task, Submission, Profile
from .serializers import DistrictSerializer, TaskSerializer, SubmissionSerializer, UserMeSerializer, UserSerializer, UserCreateSerializer
from django.shortcuts import get_object_or_404
from rest_framework_simplejwt.views import TokenObtainPairView
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
import csv, io, datetime, re
from django.http import HttpResponse
import pandas as pd
from django.contrib.auth.models import Group, User
from django.views.decorators.csrf import csrf_exempt

def user_in_group(user, name):
    return user.groups.filter(name=name).exists()

def validate_against_schema(schema, data_rows):
    cols = schema.get('columns', [])
    errors = []
    for ri, row in enumerate(data_rows):
        for col in cols:
            fld = col.get('field')
            ctype = col.get('type') or 'text'
            val = row.get(fld)
            if col.get('required') and (val is None or str(val).strip()==''):
                errors.append(f"Row {ri+1}: '{fld}' is required")
                continue
            if val is None or val=='':
                continue
            if ctype == 'number':
                try:
                    float(val)
                except Exception:
                    errors.append(f"Row {ri+1}: '{fld}' must be a number")
            elif ctype == 'date':
                if not re.match(r'^\d{4}-\d{2}-\d{2}$', str(val)):
                    errors.append(f"Row {ri+1}: '{fld}' must be a date YYYY-MM-DD")
                else:
                    try:
                        datetime.datetime.strptime(val, '%Y-%m-%d')
                    except Exception:
                        errors.append(f"Row {ri+1}: '{fld}' has invalid date")
            elif ctype == 'dropdown':
                options = col.get('options', [])
                if options and val not in options:
                    errors.append(f"Row {ri+1}: '{fld}' value '{val}' not in options {options}")
    return (len(errors)==0, errors)


class DistrictViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = District.objects.all()
    serializer_class = DistrictSerializer
    permission_classes = [permissions.IsAuthenticated]


class TaskViewSet(viewsets.ModelViewSet):
    queryset = Task.objects.all().order_by('-created_at')
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        user = self.request.user
        if not (user.is_staff or user_in_group(user,'hq')):
            raise PermissionError('Only HQ or Admin can create tasks')
        serializer.save(created_by=user, published_by=user)

    @action(detail=True, methods=['get'])
    def submissions(self, request, pk=None):
        task = self.get_object()
        subs = task.submissions.all()
        return Response(SubmissionSerializer(subs,many=True).data)

    @action(detail=True, methods=['post'])
    def mark_complete(self, request, pk=None):
        task = self.get_object()
        user = request.user
        if not (user.is_staff or user_in_group(user,'hq')):
            return Response({'detail':'Forbidden'}, status=status.HTTP_403_FORBIDDEN)
        if not task.all_districts_submitted():
            return Response({'detail':'Not all districts have submitted'}, status=status.HTTP_400_BAD_REQUEST)
        task.status = 'completed'
        task.save()
        return Response({'detail':'Task marked as completed'})

    @action(detail=True, methods=['get'])
    def export_xlsx(self, request, pk=None):
        task = self.get_object()
        submissions = task.submissions.all()
        rows = []
        for s in submissions:
            row = {'district_code': s.district.code, 'submitted_at': s.submitted_at.isoformat()}
            for k,v in (s.data or {}).items():
                row[f'col_{k}'] = v
            rows.append(row)
        df = pd.DataFrame(rows)
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
            df.to_excel(writer, index=False, sheet_name='Submissions')
        response = HttpResponse(output.getvalue(), content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = f'attachment; filename="task_{task.id}_export.xlsx"'
        return response


class SubmissionViewSet(viewsets.GenericViewSet):
    queryset = Submission.objects.all()
    serializer_class = SubmissionSerializer
    permission_classes = [permissions.IsAuthenticated]

    @action(detail=False, methods=['post'])
    def submit(self, request):
        task_id = request.data.get('task')
        district_code = request.data.get('district_code')
        data = request.data.get('data', {})
        task = get_object_or_404(Task, id=task_id)
        user = request.user
        district = None
        if hasattr(user, 'profile') and user.profile.district:
            district = user.profile.district
            district_code = district.code
        else:
            district = get_object_or_404(District, code=district_code)
        if not (user.is_staff or user_in_group(user,'hq')):
            if not user_in_group(user,'district'):
                return Response({'detail':'User not allowed to submit'}, status=status.HTTP_403_FORBIDDEN)
            if hasattr(user,'profile') and user.profile.district and user.profile.district.code != district_code:
                return Response({'detail':'Cannot submit for other district'}, status=status.HTTP_403_FORBIDDEN)
        if task.is_past_cutoff():
            return Response({'detail':'Cutoff passed'}, status=status.HTTP_400_BAD_REQUEST)
        schema = task.schema or {}
        rows_to_validate = data if isinstance(data, list) else data.get('rows', data)
        ok, errors = validate_against_schema(schema, rows_to_validate)
        ip = request.META.get('REMOTE_ADDR','')
        obj, created = Submission.objects.update_or_create(
            task=task, district=district,
            defaults={'data':data, 'is_valid': ok, 'validation_errors': errors, 'submitted_by': user, 'submitted_from_ip': ip}
        )
        channel_layer = get_channel_layer()
        payload = {'type':'submission.event','task_id':task.id,'district':district.code,'created':created,'is_valid':ok}
        async_to_sync(channel_layer.group_send)('notifications', {'type':'submission.event','payload':payload})
        return Response(SubmissionSerializer(obj).data)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def me_view(request):
    user = request.user
    groups = list(user.groups.values_list('name', flat=True))
    district_code = None
    if hasattr(user, 'profile') and user.profile.district:
        district_code = user.profile.district.code
    data = {'username': user.username, 'is_staff': user.is_staff, 'groups': groups, 'district_code': district_code}
    return Response(data)


# Admin endpoints
class AdminUserViewSet(viewsets.ViewSet):
    permission_classes = [permissions.IsAuthenticated]

    def list(self, request):
        user = request.user
        if not (user.is_staff or user_in_group(user,'hq')):
            return Response({'detail':'Forbidden'}, status=status.HTTP_403_FORBIDDEN)
        users = User.objects.all()
        serializer = UserSerializer(users, many=True)
        return Response(serializer.data)

    def create(self, request):
        user = request.user
        if not (user.is_staff or user_in_group(user,'hq')):
            return Response({'detail':'Forbidden'}, status=status.HTTP_403_FORBIDDEN)
        ser = UserCreateSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        newu = ser.save()
        # assign group if provided
        group_name = request.data.get('group')
        if group_name:
            g, _ = Group.objects.get_or_create(name=group_name)
            newu.groups.add(g)
        return Response({'username': newu.username, 'id': newu.id})

    @action(detail=False, methods=['post'])
    def reassign(self, request):
        if not (request.user.is_staff or user_in_group(request.user,'hq')):
            return Response({'detail':'Forbidden'}, status=status.HTTP_403_FORBIDDEN)
        username = request.data.get('username')
        district_code = request.data.get('district_code')
        u = get_object_or_404(User, username=username)
        d = get_object_or_404(District, code=district_code)
        profile, created = Profile.objects.get_or_create(user=u)
        profile.district = d
        profile.save()
        return Response({'detail':'Reassigned'})

    @action(detail=False, methods=['post'])
    def reset_password(self, request):
        if not (request.user.is_staff or user_in_group(request.user,'hq')):
            return Response({'detail':'Forbidden'}, status=status.HTTP_403_FORBIDDEN)
        username = request.data.get('username')
        pwd = request.data.get('password')
        u = get_object_or_404(User, username=username)
        u.set_password(pwd)
        u.save()
        return Response({'detail':'Password reset'})

    @action(detail=False, methods=['post'])
    def delete_user(self, request):
        if not (request.user.is_staff or user_in_group(request.user,'hq')):
            return Response({'detail':'Forbidden'}, status=status.HTTP_403_FORBIDDEN)
        username = request.data.get('username')
        u = get_object_or_404(User, username=username)
        if u.username == request.user.username:
            return Response({'detail':'Cannot delete yourself'}, status=status.HTTP_400_BAD_REQUEST)
        u.delete()
        return Response({'detail':'Deleted'})

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def schema_view(request, pk):
    task = get_object_or_404(Task, id=pk)
    return Response(task.schema)
