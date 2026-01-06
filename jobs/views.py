from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count
from django.http import JsonResponse
from .models import CustomUser, Job, JobApplication
from .forms import UserRegistrationForm, UserLoginForm, JobPostForm, JobApplicationForm


def home(request):
    """
    Home page view - displays featured jobs.
    """
    # Get latest 6 active jobs
    jobs = Job.objects.filter(is_active=True).order_by('-created_at')[:6]
    
    context = {
        'jobs': jobs,
    }
    return render(request, 'jobs/home.html', context)


def job_list(request):
    """
    Job listings page with search and filter functionality.
    """
    jobs = Job.objects.filter(is_active=True).order_by('-created_at')
    
    # Search functionality
    search_query = request.GET.get('search', '')
    location_query = request.GET.get('location', '')
    job_type_query = request.GET.get('job_type', '')
    
    if search_query:
        jobs = jobs.filter(
            Q(title__icontains=search_query) |
            Q(company_name__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    
    if location_query:
        jobs = jobs.filter(location__icontains=location_query)
    
    if job_type_query:
        jobs = jobs.filter(job_type=job_type_query)
    
    # Pagination
    paginator = Paginator(jobs, 10)  # Show 10 jobs per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'jobs': page_obj,
        'search_query': search_query,
        'location_query': location_query,
        'job_type_query': job_type_query,
    }
    return render(request, 'jobs/job_list.html', context)


def job_detail(request, job_id):
    """
    Job detail page with application form.
    """
    job = get_object_or_404(Job, id=job_id, is_active=True)
    has_applied = False
    
    if request.user.is_authenticated and request.user.role == 'user':
        has_applied = JobApplication.objects.filter(job=job, applicant=request.user).exists()
    
    context = {
        'job': job,
        'has_applied': has_applied,
    }
    return render(request, 'jobs/job_detail.html', context)


def register(request):
    """
    User registration view for both job seekers and employers.
    """
    if request.user.is_authenticated:
        return redirect('jobs:home')
    
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, f'Account created successfully! Welcome, {user.first_name}!')
            login(request, user)
            return redirect('jobs:home')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = UserRegistrationForm()
    
    context = {
        'form': form,
    }
    return render(request, 'jobs/register.html', context)


def user_login(request):
    """
    User login view using email and password.
    """
    if request.user.is_authenticated:
        return redirect('jobs:home')
    
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        if email and password:
            user = authenticate(request, username=email, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {user.first_name}!')
                next_url = request.GET.get('next', 'jobs:home')
                return redirect(next_url)
            else:
                messages.error(request, 'Invalid email or password.')
        else:
            messages.error(request, 'Please provide both email and password.')
    
    return render(request, 'jobs/login.html')


@login_required
def user_logout(request):
    """
    User logout view.
    """
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('jobs:home')


@login_required
def profile(request):
    """
    User profile view.
    """
    return render(request, 'jobs/profile.html')


@login_required
def user_dashboard(request):
    """
    Job seeker dashboard view.
    """
    if request.user.role != 'user':
        messages.error(request, 'Access denied. This page is for job seekers only.')
        return redirect('jobs:home')
    
    # Get user's applications
    applications = JobApplication.objects.filter(applicant=request.user).order_by('-applied_at')
    
    # Statistics
    total_applications = applications.count()
    pending_applications = applications.filter(status='pending').count()
    saved_jobs = 0  # Placeholder for saved jobs feature
    
    # Recent applications (last 5)
    recent_applications = applications[:5]
    
    context = {
        'total_applications': total_applications,
        'pending_applications': pending_applications,
        'saved_jobs': saved_jobs,
        'recent_applications': recent_applications,
    }
    return render(request, 'jobs/user_dashboard.html', context)


@login_required
def my_applications(request):
    """
    View all applications for the logged-in job seeker.
    """
    if request.user.role != 'user':
        messages.error(request, 'Access denied. This page is for job seekers only.')
        return redirect('jobs:home')
    
    applications = JobApplication.objects.filter(applicant=request.user).order_by('-applied_at')
    
    context = {
        'applications': applications,
    }
    return render(request, 'jobs/my_applications.html', context)


@login_required
def apply_job(request, job_id):
    """
    Apply for a job view (for job seekers).
    """
    if request.user.role != 'user':
        messages.error(request, 'Only job seekers can apply for jobs.')
        return redirect('jobs:job_detail', job_id=job_id)
    
    job = get_object_or_404(Job, id=job_id, is_active=True)
    
    # Check if already applied
    if JobApplication.objects.filter(job=job, applicant=request.user).exists():
        messages.warning(request, 'You have already applied for this job.')
        return redirect('jobs:job_detail', job_id=job_id)
    
    if request.method == 'POST':
        form = JobApplicationForm(request.POST, job=job, applicant=request.user)
        if form.is_valid():
            application = form.save(commit=False)
            application.job = job
            application.applicant = request.user
            application.save()
            messages.success(request, f'Your application for {job.title} has been submitted successfully!')
            return redirect('jobs:job_detail', job_id=job_id)
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = JobApplicationForm(job=job, applicant=request.user)
    
    context = {
        'job': job,
        'form': form,
    }
    return render(request, 'jobs/apply_job.html', context)


@login_required
def employer_dashboard(request):
    """
    Employer dashboard view.
    """
    if request.user.role != 'employer':
        messages.error(request, 'Access denied. This page is for employers only.')
        return redirect('jobs:home')
    
    # Get employer's jobs
    jobs = Job.objects.filter(employer=request.user).order_by('-created_at')
    
    # Statistics
    total_jobs = jobs.count()
    active_jobs = jobs.filter(is_active=True).count()
    total_applications = JobApplication.objects.filter(job__employer=request.user).count()
    
    context = {
        'jobs': jobs,
        'total_jobs': total_jobs,
        'active_jobs': active_jobs,
        'total_applications': total_applications,
    }
    return render(request, 'jobs/employer_dashboard.html', context)


@login_required
def post_job(request):
    """
    Post a new job view (for employers).
    """
    if request.user.role != 'employer':
        messages.error(request, 'Only employers can post jobs.')
        return redirect('jobs:home')
    
    if request.method == 'POST':
        form = JobPostForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.employer = request.user
            job.save()
            messages.success(request, f'Job "{job.title}" has been posted successfully!')
            return redirect('jobs:employer_dashboard')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = JobPostForm()
    
    context = {
        'form': form,
    }
    return render(request, 'jobs/post_job.html', context)


@login_required
def edit_job(request, job_id):
    """
    Edit a job posting view (for employers).
    """
    job = get_object_or_404(Job, id=job_id, employer=request.user)
    
    if request.method == 'POST':
        form = JobPostForm(request.POST, instance=job)
        if form.is_valid():
            form.save()
            messages.success(request, f'Job "{job.title}" has been updated successfully!')
            return redirect('jobs:employer_dashboard')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = JobPostForm(instance=job)
    
    context = {
        'form': form,
        'job': job,
    }
    return render(request, 'jobs/edit_job.html', context)


@login_required
def delete_job(request, job_id):
    """
    Delete a job posting view (for employers).
    """
    job = get_object_or_404(Job, id=job_id, employer=request.user)
    
    if request.method == 'POST':
        job_title = job.title
        job.delete()
        messages.success(request, f'Job "{job_title}" has been deleted successfully!')
        return redirect('jobs:employer_dashboard')
    
    context = {
        'job': job,
    }
    return render(request, 'jobs/delete_job.html', context)


@login_required
def view_applicants(request, job_id):
    """
    View applicants for a job (for employers).
    """
    job = get_object_or_404(Job, id=job_id, employer=request.user)
    applications = JobApplication.objects.filter(job=job).order_by('-applied_at')
    
    context = {
        'job': job,
        'applications': applications,
    }
    return render(request, 'jobs/view_applicants.html', context)


@login_required
def update_application_status(request, application_id):
    """
    Update application status (for employers).
    """
    application = get_object_or_404(JobApplication, id=application_id)
    
    # Check if the employer owns this job
    if application.job.employer != request.user:
        messages.error(request, 'Access denied.')
        return redirect('jobs:employer_dashboard')
    
    if request.method == 'POST':
        status = request.POST.get('status')
        if status in ['pending', 'accepted', 'rejected']:
            application.status = status
            application.save()
            messages.success(request, f'Application status updated to {status}.')
        else:
            messages.error(request, 'Invalid status.')
    
    return redirect('jobs:view_applicants', job_id=application.job.id)
