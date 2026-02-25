from django.contrib import admin
from .models import (
    UserProfile, Course, Lesson, Enrollment, LessonCompletion,
    Announcement, LiveSession, MarketTicker, Certificate
)


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display  = ('user', 'experience', 'points', 'streak', 'last_active')
    list_filter   = ('experience',)
    search_fields = ('user__username', 'user__email')


class LessonInline(admin.TabularInline):
    model  = Lesson
    extra  = 1
    fields = ('title', 'order', 'duration_minutes', 'video_url', 'is_published')


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display  = ('title', 'instructor', 'level', 'badge', 'is_published', 'created_at')
    list_filter   = ('level', 'badge', 'is_published')
    search_fields = ('title', 'description')
    list_editable = ('is_published',)
    inlines       = [LessonInline]


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display  = ('title', 'course', 'order', 'duration_minutes', 'is_published')
    list_filter   = ('course', 'is_published')
    search_fields = ('title', 'content')
    ordering      = ('course', 'order')


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display  = ('student', 'course', 'enrolled_at', 'completed')
    list_filter   = ('completed', 'course')
    search_fields = ('student__username', 'course__title')


@admin.register(LessonCompletion)
class LessonCompletionAdmin(admin.ModelAdmin):
    list_display  = ('student', 'lesson', 'completed_at')
    search_fields = ('student__username', 'lesson__title')


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display  = ('title', 'posted_by', 'is_active', 'created_at')
    list_editable = ('is_active',)
    list_filter   = ('is_active',)
    search_fields = ('title', 'content')

    # Auto-assign poster
    def save_model(self, request, obj, form, change):
        if not obj.pk:
            obj.posted_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(LiveSession)
class LiveSessionAdmin(admin.ModelAdmin):
    list_display  = ('title', 'instructor', 'course', 'scheduled_at', 'meeting_url')
    list_filter   = ('instructor', 'course')
    search_fields = ('title', 'description')


@admin.register(MarketTicker)
class MarketTickerAdmin(admin.ModelAdmin):
    list_display  = ('symbol', 'price', 'change_pct', 'updated_at')
    list_editable = ('price', 'change_pct')


@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display  = ('student', 'course', 'issued_at', 'certificate_id')
    search_fields = ('student__username', 'course__title', 'certificate_id')
