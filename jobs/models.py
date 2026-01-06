from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.utils import timezone
from datetime import datetime, timedelta


class CustomUserManager(BaseUserManager):
    """
    Custom user manager where email is the unique identifier
    for authentication instead of username.
    """
    def create_user(self, email, password=None, **extra_fields):
        """
        Create and save a regular user with the given email and password.
        """
        if not email:
            raise ValueError('The Email field must be set')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        """
        Create and save a superuser with the given email and password.
        """
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', 'admin')

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self.create_user(email, password, **extra_fields)


class CustomUser(AbstractUser):
    """
    Custom User model with email authentication and role-based access.
    """
    ROLE_CHOICES = [
        ('user', 'Job Seeker'),
        ('employer', 'Employer'),
        ('admin', 'Admin'),
    ]

    # Remove username field, use email instead
    username = None
    email = models.EmailField(unique=True, max_length=255, verbose_name='Email Address')
    
    # Additional fields
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='user', verbose_name='User Role')
    phone = models.CharField(max_length=20, blank=True, null=True, verbose_name='Phone Number')
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Created At')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Updated At')

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']  # Email is automatically included

    objects = CustomUserManager()

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        ordering = ['-created_at']

    def __str__(self):
        return self.email

    def get_full_name(self):
        """
        Return the first_name plus the last_name, with a space in between.
        """
        full_name = f'{self.first_name} {self.last_name}'
        return full_name.strip()

    def get_short_name(self):
        """
        Return the short name for the user.
        """
        return self.first_name

    @property
    def is_job_seeker(self):
        """Check if user is a job seeker"""
        return self.role == 'user'

    @property
    def is_employer(self):
        """Check if user is an employer"""
        return self.role == 'employer'


class Job(models.Model):
    """
    Job model to store job postings.
    """
    JOB_TYPE_CHOICES = [
        ('Full-Time', 'Full-Time'),
        ('Part-Time', 'Part-Time'),
        ('Contract', 'Contract'),
        ('Remote', 'Remote'),
    ]

    # Basic Information
    title = models.CharField(max_length=200, verbose_name='Job Title')
    company_name = models.CharField(max_length=200, verbose_name='Company Name')
    location = models.CharField(max_length=200, verbose_name='Location')
    job_type = models.CharField(max_length=20, choices=JOB_TYPE_CHOICES, default='Full-Time', verbose_name='Job Type')
    
    # Compensation
    salary_range = models.CharField(max_length=100, blank=True, null=True, verbose_name='Salary Range')
    
    # Job Details
    description = models.TextField(verbose_name='Job Description')
    requirements = models.TextField(blank=True, null=True, verbose_name='Requirements')
    benefits = models.TextField(blank=True, null=True, verbose_name='Benefits')
    
    # Application Details
    application_deadline = models.DateField(verbose_name='Application Deadline')
    
    # Relations
    employer = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='posted_jobs', 
                                limit_choices_to={'role': 'employer'}, verbose_name='Employer')
    
    # Status
    is_active = models.BooleanField(default=True, verbose_name='Is Active')
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Created At')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Updated At')

    class Meta:
        verbose_name = 'Job'
        verbose_name_plural = 'Jobs'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} at {self.company_name}"

    @property
    def is_deadline_passed(self):
        """Check if application deadline has passed"""
        return timezone.now().date() > self.application_deadline

    @property
    def application_count(self):
        """Get total number of applications for this job"""
        return self.application_set.count()

    def get_active_applications(self):
        """Get active applications (not rejected)"""
        return self.application_set.exclude(status='rejected')


class JobApplication(models.Model):
    """
    Job Application model to store job applications.
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
    ]

    # Relations
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='application_set', verbose_name='Job')
    applicant = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='applications',
                                 limit_choices_to={'role': 'user'}, verbose_name='Applicant')
    
    # Application Details
    cover_letter = models.TextField(verbose_name='Cover Letter')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name='Status')
    
    # Timestamps
    applied_at = models.DateTimeField(auto_now_add=True, verbose_name='Applied At')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Updated At')

    class Meta:
        verbose_name = 'Job Application'
        verbose_name_plural = 'Job Applications'
        ordering = ['-applied_at']
        unique_together = ['job', 'applicant']  # Prevent duplicate applications

    def __str__(self):
        return f"{self.applicant.email} - {self.job.title}"

    @property
    def is_pending(self):
        """Check if application is pending"""
        return self.status == 'pending'

    @property
    def is_accepted(self):
        """Check if application is accepted"""
        return self.status == 'accepted'

    @property
    def is_rejected(self):
        """Check if application is rejected"""
        return self.status == 'rejected'
