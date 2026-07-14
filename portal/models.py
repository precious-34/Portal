#from .models import Profile
from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver




class UserProfile(models.Model):
    EXPERIENCE_CHOICES = [
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
        ('professional', 'Professional'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    experience = models.CharField(max_length=20, choices=EXPERIENCE_CHOICES, default='beginner')
    bio = models.TextField(blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    points = models.IntegerField(default=0)
    streak = models.IntegerField(default=0)
    last_active = models.DateField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} – Profile"

    def get_initials(self):
        fn = self.user.first_name[:1].upper()
        ln = self.user.last_name[:1].upper()
        return fn + ln if fn or ln else self.user.username[:2].upper()

#from .models import UserProfile
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.get_or_create(user=instance)


@receiver(post_save, sender=User)
def create_or_save_user_profile(sender, instance, **kwargs):
    profile, created_profile = UserProfile.objects.get_or_create(user = instance)
    profile.save()


# ─── Courses ────────────────────────────────────────────────────────────────

class Course(models.Model):
    LEVEL_CHOICES = [
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
    ]
    BADGE_CHOICES = [
        ('new', 'New'),
        ('hot', 'Hot'),
        ('live', 'Live'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    instructor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='taught_courses')
    level = models.CharField(max_length=20, choices=LEVEL_CHOICES, default='beginner')
    badge = models.CharField(max_length=10, choices=BADGE_CHOICES, default='new')
    emoji = models.CharField(max_length=10, default='📈')
    thumb_color = models.CharField(max_length=60, default='rgba(201,168,76,0.1)')
    duration = models.CharField(max_length=50, blank=True)
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    youtube_url = models.URLField()

    def __str__(self):
        return self.title

    @property
    def lessons_count(self):
        return self.lessons.count()

    @property
    def badge_style(self):
        return self.badge


class Lesson(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='lessons')
    title = models.CharField(max_length=200)
    content = models.TextField(blank=True)
    video_url = models.URLField(blank=True)
    order = models.PositiveIntegerField(default=0)
    duration_minutes = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.course.title} – {self.title}"


class Enrollment(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='enrollments')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments')
    enrolled_at = models.DateTimeField(auto_now_add=True)
    completed = models.BooleanField(default=False)

    class Meta:
        unique_together = ('student', 'course')

    def __str__(self):
        return f"{self.student.username} → {self.course.title}"

    @property
    def progress(self):
        total = self.course.lessons.filter(is_published=True).count()
        if total == 0:
            return 0
        done = LessonCompletion.objects.filter(
            student=self.student, lesson__course=self.course
        ).count()
        return int((done / total) * 100)


class LessonCompletion(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE)
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE)
    completed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('student', 'lesson')

    def __str__(self):
        return f"{self.student.username} ✓ {self.lesson.title}"


# ─── Admin Content ───────────────────────────────────────────────────────────

class Announcement(models.Model):
    title = models.CharField(max_length=200)
    content = models.TextField()
    posted_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class LiveSession(models.Model):
    title = models.CharField(max_length=200)
    instructor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='sessions')
    course = models.ForeignKey(Course, on_delete=models.SET_NULL, null=True, blank=True)
    scheduled_at = models.DateTimeField()
    meeting_url = models.URLField(blank=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ['scheduled_at']

    def __str__(self):
        return self.title

    @property
    def time_display(self):
        return self.scheduled_at.strftime('%a %H:%M')


class MarketTicker(models.Model):
    symbol = models.CharField(max_length=20)
    price = models.CharField(max_length=30)
    change_pct = models.FloatField(default=0.0)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.symbol


class Certificate(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='certificates')
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    issued_at = models.DateTimeField(auto_now_add=True)
    certificate_id = models.CharField(max_length=64, unique=True)

    def __str__(self):
        return f"{self.student.username} – {self.course.title}"
