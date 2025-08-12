from rest_framework import serializers
from .models import ClassRoom, Student, AttendanceRecord, FeeInvoice, Event, Announcement, ActivityLog


class ClassRoomSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClassRoom
        fields = ['id', 'name', 'teacher']


class StudentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Student
        fields = ['id', 'first_name', 'last_name', 'date_of_birth', 'guardian', 'classroom']


class AttendanceRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = AttendanceRecord
        fields = ['id', 'date', 'student', 'present', 'remarks']


class FeeInvoiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = FeeInvoice
        fields = ['id', 'student', 'amount', 'due_date', 'paid', 'created_at']
        read_only_fields = ['created_at']


class EventSerializer(serializers.ModelSerializer):
    class Meta:
        model = Event
        fields = ['id', 'title', 'date', 'description', 'classroom']


class AnnouncementSerializer(serializers.ModelSerializer):
    class Meta:
        model = Announcement
        fields = ['id', 'title', 'message', 'created_at', 'created_by', 'classroom']
        read_only_fields = ['created_at', 'created_by']


class ActivityLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = ActivityLog
        fields = ['id', 'student', 'activity_type', 'notes', 'timestamp']
        read_only_fields = ['timestamp']