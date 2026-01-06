"""
URL configuration for jobs app.
"""
from django.urls import path
from . import views

app_name = 'jobs'

urlpatterns = [
    # Home page
    path('', views.home, name='home'),
    
    # Authentication
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('profile/', views.profile, name='profile'),
    
    # Job listings
    path('jobs/', views.job_list, name='job_list'),
    path('jobs/<int:job_id>/', views.job_detail, name='job_detail'),
    path('jobs/<int:job_id>/apply/', views.apply_job, name='apply_job'),
    
    # User dashboard (Job Seeker)
    path('dashboard/', views.user_dashboard, name='user_dashboard'),
    path('my-applications/', views.my_applications, name='my_applications'),
    
    # Employer dashboard
    path('employer/dashboard/', views.employer_dashboard, name='employer_dashboard'),
    path('employer/post-job/', views.post_job, name='post_job'),
    path('employer/edit-job/<int:job_id>/', views.edit_job, name='edit_job'),
    path('employer/delete-job/<int:job_id>/', views.delete_job, name='delete_job'),
    path('employer/job/<int:job_id>/applicants/', views.view_applicants, name='view_applicants'),
    path('employer/application/<int:application_id>/update-status/', views.update_application_status, name='update_application_status'),
]
