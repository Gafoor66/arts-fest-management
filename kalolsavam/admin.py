from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from kalolsavam.models import User, Student, Team, Event, Item, Result, SiteSettings, JudgeMarks


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    """Admin interface for Site Settings."""
    
    list_display = ('site_heading', 'updated_at')
    
    fieldsets = (
        ('Home Page Settings', {
            'fields': ('site_heading', 'site_tagline'),
            'description': 'Customize the main heading and tagline displayed on the home page.'
        }),
        ('Last Updated', {
            'fields': ('updated_at',),
            'classes': ('collapse',),
        }),
    )
    
    readonly_fields = ('updated_at',)
    
    def has_add_permission(self, request):
        # Only allow one instance
        return not SiteSettings.objects.exists()
    
    def has_delete_permission(self, request, obj=None):
        # Don't allow deletion of settings
        return False


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Admin interface for custom User model."""
    
    # Fields to display in the list view
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'is_staff', 'is_active')
    list_filter = ('role', 'is_staff', 'is_active', 'is_superuser')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    
    # Add role and student fields to the fieldsets
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Custom Fields', {
            'fields': ('role', 'student'),
        }),
    )
    
    # Add role field to the add form
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Custom Fields', {
            'fields': ('role', 'student'),
        }),
    )


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    """Admin interface for Student model."""
    
    list_display = ('name', 'email')
    search_fields = ('name', 'email')



@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    """Admin interface for Team model."""
    
    list_display = ('name', 'total_points', 'created_at', 'updated_at')
    search_fields = ('name',)
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('-total_points', 'name')
    
    fieldsets = (
        ('Team Information', {
            'fields': ('name', 'total_points'),
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )



@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    """Admin interface for Event model."""
    
    list_display = ('name', 'date', 'place', 'created_at')
    search_fields = ('name', 'place')
    list_filter = ('date',)
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('-date', 'name')
    
    fieldsets = (
        ('Event Information', {
            'fields': ('name', 'date', 'place', 'description'),
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    """Admin interface for Item model."""
    
    list_display = ('name', 'event', 'max_points', 'is_team_event', 'number_of_judges', 'marks_per_judge', 'created_at')
    search_fields = ('name', 'event__name')
    list_filter = ('event', 'is_team_event')
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('event', 'name')
    
    fieldsets = (
        ('Item Information', {
            'fields': ('event', 'name', 'description', 'max_points', 'is_team_event'),
        }),
        ('Judge Marking Settings', {
            'fields': ('number_of_judges', 'marks_per_judge'),
            'description': 'Configure multi-judge marking. Each judge marks out of 100, system calculates average.'
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )



@admin.register(Result)
class ResultAdmin(admin.ModelAdmin):
    """Admin interface for Result model."""
    
    list_display = ('student', 'item', 'marks', 'grade', 'points', 'rank', 'created_at')
    search_fields = ('student__name', 'item__name')
    list_filter = ('item__event', 'item', 'grade', 'rank')
    readonly_fields = ('grade', 'points', 'created_at', 'updated_at')
    ordering = ('item', '-marks')
    
    fieldsets = (
        ('Result Information', {
            'fields': ('student', 'item', 'marks', 'rank', 'remarks'),
        }),
        ('Calculated Fields (Auto-generated)', {
            'fields': ('grade', 'points'),
            'classes': ('collapse',),
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )




@admin.register(JudgeMarks)
class JudgeMarksAdmin(admin.ModelAdmin):
    """Admin interface for Judge Marks model."""
    
    list_display = ('result', 'judge_number', 'marks_awarded', 'created_at')
    search_fields = ('result__student__name', 'result__item__name')
    list_filter = ('result__item', 'judge_number')
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('result', 'judge_number')
    
    fieldsets = (
        ('Judge Marks Information', {
            'fields': ('result', 'judge_number', 'marks_awarded'),
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )
