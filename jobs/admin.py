from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from .models import CustomUser, Job, JobApplication


@admin.register(CustomUser)
class CustomUserAdmin(BaseUserAdmin):
    """
    Admin configuration for CustomUser model.
    """
    list_display = ('email', 'first_name', 'last_name', 'role', 'is_active', 'is_staff', 'date_joined')
    list_filter = ('role', 'is_active', 'is_staff', 'is_superuser', 'date_joined')
    search_fields = ('email', 'first_name', 'last_name', 'phone')
    ordering = ('-date_joined',)
    
    # Fields shown when editing a user
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal Info', {'fields': ('first_name', 'last_name', 'phone', 'role')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )
    
    # Fields shown when creating a new user
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'password1', 'password2', 'first_name', 'last_name', 'role'),
        }),
    )
    
    # Customize the displayed fields
    readonly_fields = ('date_joined', 'last_login')


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    """
    Admin configuration for Job model.
    """
    list_display = ('title', 'company_name', 'location', 'job_type', 'employer', 'is_active', 'application_count_display', 'created_at')
    list_filter = ('job_type', 'is_active', 'created_at', 'location')
    search_fields = ('title', 'company_name', 'location', 'description')
    ordering = ('-created_at',)
    readonly_fields = ('created_at', 'updated_at', 'application_count_display')
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'company_name', 'location', 'job_type', 'employer')
        }),
        ('Compensation', {
            'fields': ('salary_range',)
        }),
        ('Job Details', {
            'fields': ('description', 'requirements', 'benefits')
        }),
        ('Application Details', {
            'fields': ('application_deadline', 'is_active')
        }),
        ('Statistics', {
            'fields': ('application_count_display', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def application_count_display(self, obj):
        """Display total number of applications"""
        count = obj.application_set.count()
        if count > 0:
            return format_html(
                '<a href="/admin/jobs/jobapplication/?job__id__exact={}" style="color: green;">{} Applications</a>',
                obj.id, count
            )
        return format_html('<span style="color: gray;">No Applications</span>')
    application_count_display.short_description = 'Total Applications'
    
    def get_queryset(self, request):
        """Optimize queries by selecting related"""
        qs = super().get_queryset(request)
        return qs.select_related('employer')


@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    """
    Admin configuration for JobApplication model.
    """
    list_display = ('applicant', 'job_title', 'company_name', 'status', 'applied_at', 'updated_at')
    list_filter = ('status', 'applied_at', 'updated_at')
    search_fields = ('applicant__email', 'applicant__first_name', 'applicant__last_name', 'job__title', 'job__company_name')
    ordering = ('-applied_at',)
    readonly_fields = ('applied_at', 'updated_at')
    
    fieldsets = (
        ('Application Details', {
            'fields': ('job', 'applicant', 'status')
        }),
        ('Cover Letter', {
            'fields': ('cover_letter',)
        }),
        ('Timestamps', {
            'fields': ('applied_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def job_title(self, obj):
        """Display job title"""
        return obj.job.title
    job_title.short_description = 'Job Title'
    job_title.admin_order_field = 'job__title'
    
    def company_name(self, obj):
        """Display company name"""
        return obj.job.company_name
    company_name.short_description = 'Company'
    company_name.admin_order_field = 'job__company_name'
    
    def get_queryset(self, request):
        """Optimize queries by selecting related"""
        qs = super().get_queryset(request)
        return qs.select_related('job', 'applicant', 'job__employer')
    
    # Custom actions
    actions = ['mark_accepted', 'mark_rejected', 'mark_pending']
    
    def mark_accepted(self, request, queryset):
        """Mark selected applications as accepted"""
        updated = queryset.update(status='accepted')
        self.message_user(request, f'{updated} application(s) marked as accepted.')
    mark_accepted.short_description = 'Mark selected applications as accepted'
    
    def mark_rejected(self, request, queryset):
        """Mark selected applications as rejected"""
        updated = queryset.update(status='rejected')
        self.message_user(request, f'{updated} application(s) marked as rejected.')
    mark_rejected.short_description = 'Mark selected applications as rejected'
    
    def mark_pending(self, request, queryset):
        """Mark selected applications as pending"""
        updated = queryset.update(status='pending')
        self.message_user(request, f'{updated} application(s) marked as pending.')
    mark_pending.short_description = 'Mark selected applications as pending'
