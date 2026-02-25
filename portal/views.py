from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Count

from .models import (
    UserProfile, Course, Enrollment, LessonCompletion,
    Announcement, LiveSession, MarketTicker, Certificate
)


# ─── Auth Views ─────────────────────────────────────────────────────────────

def register_view(request):
    """Student registration."""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        first_name  = request.POST.get('first_name', '').strip()
        last_name   = request.POST.get('last_name', '').strip()
        username    = request.POST.get('username', '').strip()
        email       = request.POST.get('email', '').strip()
        experience  = request.POST.get('experience', 'beginner')
        password1   = request.POST.get('password1', '')
        password2   = request.POST.get('password2', '')
        terms       = request.POST.get('terms')

        # ── Validations ────────────────────────────────────────────────────
        if not terms:
            messages.error(request, 'You must agree to the Terms of Service.')
            return render(request, 'register.html')

        if password1 != password2:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'register.html')

        if len(password1) < 8:
            messages.error(request, 'Password must be at least 8 characters.')
            return render(request, 'register.html')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'That username is already taken.')
            return render(request, 'register.html')

        if User.objects.filter(email=email).exists():
            messages.error(request, 'An account with that email already exists.')
            return render(request, 'register.html')

        # ── Create user ────────────────────────────────────────────────────
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password1,
            first_name=first_name,
            last_name=last_name,
        )
        user.profile.experience = experience
        user.profile.save()

        messages.success(request, f'Welcome, {first_name}! Your account has been created.')
        login(request, user)
        return redirect('dashboard')

    return render(request, 'register.html')


def login_view(request):
    """Student / admin login."""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            next_url = request.GET.get('next', 'dashboard')
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid username or password.')

    return render(request, 'login.html')


def logout_view(request):
    """Log out and redirect to login."""
    logout(request)
    messages.success(request, 'You have been signed out.')
    return redirect('login')


# ─── Dashboard ───────────────────────────────────────────────────────────────

@login_required(login_url='login')
def dashboard_view(request):
    """Main student dashboard."""
    user = request.user

    # Enrolled courses with progress
    enrollments = (
        Enrollment.objects
        .filter(student=user)
        .select_related('course', 'course__instructor')
        .prefetch_related('course__lessons')
    )

    enrolled_courses = []
    for enr in enrollments:
        course = enr.course
        enrolled_courses.append({
            'title':        course.title,
            'instructor':   course.instructor.get_full_name() if course.instructor else 'Staff',
            'level':        course.get_level_display(),
            'badge':        course.get_badge_display(),
            'badge_style':  course.badge_style,
            'emoji':        course.emoji,
            'thumb_color':  course.thumb_color,
            'lessons_count': course.lessons_count,
            'duration':     course.duration,
            'progress':     enr.progress,
        })

    # Stats
    completed_lessons = LessonCompletion.objects.filter(student=user).count()
    certificates      = Certificate.objects.filter(student=user).count()
    streak            = user.profile.streak

    # Announcements (active, latest 3)
    announcements = Announcement.objects.filter(is_active=True)[:3]

    # Upcoming live sessions
    upcoming_sessions_qs = LiveSession.objects.filter(
        scheduled_at__gte=timezone.now()
    ).select_related('instructor')[:5]

    upcoming_sessions = [
        {
            'title':      s.title,
            'instructor': s.instructor.get_full_name() if s.instructor else 'Instructor',
            'time':       s.time_display,
        }
        for s in upcoming_sessions_qs
    ]

    # Market tickers
    market_data = MarketTicker.objects.all()[:8]

    # Top students leaderboard
    top_profiles = (
        UserProfile.objects
        .select_related('user')
        .order_by('-points')[:5]
    )
    top_students = [
        {
            'name':     p.user.get_full_name() or p.user.username,
            'initials': p.get_initials(),
            'points':   p.points,
        }
        for p in top_profiles
    ]

    context = {
        'enrolled_courses':    enrolled_courses,
        'enrolled_count':      len(enrolled_courses),
        'completed_lessons':   completed_lessons,
        'certificates':        certificates,
        'streak':              streak,
        'announcements':       announcements,
        'upcoming_sessions':   upcoming_sessions,
        'market_data':         market_data,
        'top_students':        top_students,
    }
    return render(request, 'dashboard.html', context)


# ─── Course Views ────────────────────────────────────────────────────────────

@login_required(login_url='login')
def course_list_view(request):
    """Browse all published courses."""
    courses = Course.objects.filter(is_published=True).annotate(
        student_count=Count('enrollments')
    )
    enrolled_ids = set(
        Enrollment.objects.filter(student=request.user)
        .values_list('course_id', flat=True)
    )
    context = {
        'courses': courses,
        'enrolled_ids': enrolled_ids,
    }
    return render(request, 'courses.html', context)


@login_required(login_url='login')
def course_detail_view(request, course_id):
    """Single course detail & enroll."""
    course = get_object_or_404(Course, id=course_id, is_published=True)
    enrollment = Enrollment.objects.filter(student=request.user, course=course).first()
    lessons = course.lessons.filter(is_published=True)
    completed_ids = set(
        LessonCompletion.objects.filter(student=request.user, lesson__course=course)
        .values_list('lesson_id', flat=True)
    )
    context = {
        'course':       course,
        'enrollment':   enrollment,
        'lessons':      lessons,
        'completed_ids': completed_ids,
    }
    return render(request, 'course_detail.html', context)


@login_required(login_url='login')
def enroll_view(request, course_id):
    """Enroll in a course."""
    course = get_object_or_404(Course, id=course_id, is_published=True)
    _, created = Enrollment.objects.get_or_create(student=request.user, course=course)
    if created:
        messages.success(request, f'You are now enrolled in "{course.title}"!')
    else:
        messages.info(request, 'You are already enrolled in this course.')
    return redirect('course_detail', course_id=course_id)


@login_required(login_url='login')
def mark_lesson_complete(request, lesson_id):
    """Mark a lesson as complete and award points."""
    from .models import Lesson
    lesson = get_object_or_404(Lesson, id=lesson_id, is_published=True)

    # Ensure student is enrolled
    if not Enrollment.objects.filter(student=request.user, course=lesson.course).exists():
        messages.error(request, 'You must be enrolled to complete this lesson.')
        return redirect('dashboard')

    _, created = LessonCompletion.objects.get_or_create(
        student=request.user, lesson=lesson
    )
    if created:
        # Award points
        profile = request.user.profile
        profile.points += 10
        profile.save()
        messages.success(request, f'✓ Lesson completed! +10 points')

    return redirect('course_detail', course_id=lesson.course.id)
