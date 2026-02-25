from django.urls import path
from . import views

urlpatterns = [
    # Auth
    path('',         views.login_view,    name='login'),
    path('login/',   views.login_view,    name='login'),
    path('register/',views.register_view, name='register'),
    path('logout/',  views.logout_view,   name='logout'),

    # Student pages
    path('dashboard/',                         views.dashboard_view,         name='dashboard'),
    path('courses/',                           views.course_list_view,       name='course_list'),
    path('courses/<int:course_id>/',           views.course_detail_view,     name='course_detail'),
    path('courses/<int:course_id>/enroll/',    views.enroll_view,            name='enroll'),
    path('lessons/<int:lesson_id>/complete/',  views.mark_lesson_complete,   name='lesson_complete'),
]
