from rest_framework import viewsets, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied
from django.contrib.auth.models import User
from accounts.models import UserProfile
from .models import ClassRoom, Student, AttendanceRecord, FeeInvoice, Event, Announcement, ActivityLog
from .serializers import (
    ClassRoomSerializer, StudentSerializer, AttendanceRecordSerializer,
    FeeInvoiceSerializer, EventSerializer, AnnouncementSerializer, ActivityLogSerializer
)


class IsAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and hasattr(request.user, 'profile') and request.user.profile.role == UserProfile.Role.ADMIN)


class IsTeacherOrAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated and hasattr(request.user, 'profile')):
            return False
        return request.user.profile.role in [UserProfile.Role.ADMIN, UserProfile.Role.TEACHER]


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def summary_view(request):
    user = request.user
    role = getattr(user.profile, 'role', None) if hasattr(user, 'profile') else None
    if role == UserProfile.Role.ADMIN:
        students = Student.objects.count()
        classrooms = ClassRoom.objects.count()
        unpaid = FeeInvoice.objects.filter(paid=False).count()
        events = Event.objects.count()
    elif role == UserProfile.Role.TEACHER:
        students = Student.objects.filter(classroom__teacher=user).count()
        classrooms = ClassRoom.objects.filter(teacher=user).count()
        unpaid = FeeInvoice.objects.filter(student__classroom__teacher=user, paid=False).count()
        events = Event.objects.filter(classroom__teacher=user).count()
    else:
        students = Student.objects.filter(guardian=user).count()
        classrooms = ClassRoom.objects.filter(students__guardian=user).distinct().count()
        unpaid = FeeInvoice.objects.filter(student__guardian=user, paid=False).count()
        events = Event.objects.filter(classroom__students__guardian=user).distinct().count()
    return Response({
        'students': students,
        'classrooms': classrooms,
        'unpaid_invoices': unpaid,
        'events': events,
    })


class ClassRoomViewSet(viewsets.ModelViewSet):
    queryset = ClassRoom.objects.all()
    serializer_class = ClassRoomSerializer

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            return [permissions.IsAuthenticated()]
        return [IsTeacherOrAdmin()]


class StudentViewSet(viewsets.ModelViewSet):
    serializer_class = StudentSerializer

    def get_queryset(self):
        user = self.request.user
        if not user.is_authenticated:
            return Student.objects.none()
        role = getattr(user.profile, 'role', None) if hasattr(user, 'profile') else None
        if role == UserProfile.Role.ADMIN:
            return Student.objects.all()
        if role == UserProfile.Role.TEACHER:
            return Student.objects.filter(classroom__teacher=user)
        # Parent
        return Student.objects.filter(guardian=user)

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsTeacherOrAdmin()]
        return [permissions.IsAuthenticated()]


class AttendanceRecordViewSet(viewsets.ModelViewSet):
    serializer_class = AttendanceRecordSerializer

    def get_queryset(self):
        user = self.request.user
        if not user.is_authenticated:
            return AttendanceRecord.objects.none()
        role = getattr(user.profile, 'role', None) if hasattr(user, 'profile') else None
        if role == UserProfile.Role.ADMIN:
            return AttendanceRecord.objects.all()
        if role == UserProfile.Role.TEACHER:
            return AttendanceRecord.objects.filter(student__classroom__teacher=user)
        # Parent
        return AttendanceRecord.objects.filter(student__guardian=user)

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsTeacherOrAdmin()]
        return [permissions.IsAuthenticated()]


class FeeInvoiceViewSet(viewsets.ModelViewSet):
    serializer_class = FeeInvoiceSerializer

    def get_queryset(self):
        user = self.request.user
        if not user.is_authenticated:
            return FeeInvoice.objects.none()
        role = getattr(user.profile, 'role', None) if hasattr(user, 'profile') else None
        if role == UserProfile.Role.ADMIN:
            return FeeInvoice.objects.all()
        if role == UserProfile.Role.TEACHER:
            return FeeInvoice.objects.filter(student__classroom__teacher=user)
        # Parent
        return FeeInvoice.objects.filter(student__guardian=user)

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            # Only admin can create/modify invoices
            return [IsAdmin()]
        return [permissions.IsAuthenticated()]


class EventViewSet(viewsets.ModelViewSet):
    queryset = Event.objects.all()
    serializer_class = EventSerializer

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            return [permissions.IsAuthenticated()]
        return [IsTeacherOrAdmin()]


class AnnouncementViewSet(viewsets.ModelViewSet):
    serializer_class = AnnouncementSerializer

    def get_queryset(self):
        return Announcement.objects.all()

    def perform_create(self, serializer):
        user = self.request.user
        if not IsTeacherOrAdmin().has_permission(self.request, self):
            raise PermissionDenied("Only teachers/admins can create announcements")
        serializer.save(created_by=user)

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            return [permissions.IsAuthenticated()]
        return [IsTeacherOrAdmin()]


class ActivityLogViewSet(viewsets.ModelViewSet):
    serializer_class = ActivityLogSerializer

    def get_queryset(self):
        user = self.request.user
        if not user.is_authenticated:
            return ActivityLog.objects.none()
        role = getattr(user.profile, 'role', None) if hasattr(user, 'profile') else None
        if role == UserProfile.Role.ADMIN:
            return ActivityLog.objects.all()
        if role == UserProfile.Role.TEACHER:
            return ActivityLog.objects.filter(student__classroom__teacher=user)
        return ActivityLog.objects.filter(student__guardian=user)

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsTeacherOrAdmin()]
        return [permissions.IsAuthenticated()]
