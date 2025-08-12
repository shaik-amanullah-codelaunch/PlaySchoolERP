from django.contrib import admin
from .models import ClassRoom, Student, AttendanceRecord, FeeInvoice, Event, Announcement, ActivityLog


@admin.register(ClassRoom)
class ClassRoomAdmin(admin.ModelAdmin):
    list_display = ("name", "teacher")
    search_fields = ("name", "teacher__username")


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("first_name", "last_name", "classroom", "guardian")
    search_fields = ("first_name", "last_name", "guardian__username")
    list_filter = ("classroom",)


@admin.register(AttendanceRecord)
class AttendanceRecordAdmin(admin.ModelAdmin):
    list_display = ("date", "student", "present")
    list_filter = ("date", "present")


@admin.register(FeeInvoice)
class FeeInvoiceAdmin(admin.ModelAdmin):
    list_display = ("student", "amount", "due_date", "paid")
    list_filter = ("paid", "due_date")


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("title", "date", "classroom")
    list_filter = ("date", "classroom")


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ("title", "created_at", "created_by", "classroom")
    list_filter = ("created_at", "classroom")


@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ("student", "activity_type", "timestamp")
    list_filter = ("activity_type", "timestamp")
