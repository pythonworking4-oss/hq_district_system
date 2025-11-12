from django.urls import path, include
from rest_framework import routers
from .views import DistrictViewSet, TaskViewSet, SubmissionViewSet, me_view, AdminUserViewSet, schema_view
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register(r'districts', DistrictViewSet, basename='district')
router.register(r'tasks', TaskViewSet, basename='task')
router.register(r'submissions', SubmissionViewSet, basename='submission')

admin_router = DefaultRouter()
admin_router.register(r'users', AdminUserViewSet, basename='admin-users')

urlpatterns = [
    path('', include(router.urls)),
    path('admin/', include(admin_router.urls)),
    path('me/', me_view),
    path('task-schema/<int:pk>/', schema_view),
    path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]
