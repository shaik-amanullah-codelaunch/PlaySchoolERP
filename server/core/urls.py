from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    ClassRoomViewSet, StudentViewSet, AttendanceRecordViewSet,
    FeeInvoiceViewSet, EventViewSet, AnnouncementViewSet, ActivityLogViewSet
)

router = DefaultRouter()
router.register('classrooms', ClassRoomViewSet, basename='classroom')
router.register('students', StudentViewSet, basename='student')
router.register('attendance', AttendanceRecordViewSet, basename='attendance')
router.register('invoices', FeeInvoiceViewSet, basename='invoice')
router.register('events', EventViewSet, basename='event')
router.register('announcements', AnnouncementViewSet, basename='announcement')
router.register('activities', ActivityLogViewSet, basename='activity')

urlpatterns = [
    path('', include(router.urls)),
]