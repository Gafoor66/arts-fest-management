from django.db import models
from django.contrib.auth.models import AbstractUser

# Create your models here.


class SiteSettings(models.Model):
    """
    SiteSettings model for storing customizable site-wide settings.
    Uses singleton pattern - only one instance should exist.
    """
    site_heading = models.CharField(
        max_length=200,
        default='Arts Fest Management System',
        help_text='Main heading displayed on the home page'
    )
    
    site_tagline = models.CharField(
        max_length=300,
        default='Celebrate creativity, showcase talent, and track achievements',
        help_text='Tagline displayed below the main heading'
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text='Timestamp when settings were last updated'
    )
    
    class Meta:
        verbose_name = 'Site Settings'
        verbose_name_plural = 'Site Settings'
    
    def __str__(self):
        return "Site Settings"
    
    @classmethod
    def get_settings(cls):
        """Get or create the singleton settings instance"""
        settings, created = cls.objects.get_or_create(pk=1)
        return settings


class User(AbstractUser):
    """
    Custom User model extending Django's AbstractUser.
    Adds role-based access control for the Kalolsavam management system.
    """
    ROLE_CHOICES = [
        ('USER', 'User'),
        ('ADMIN', 'Administrator'),
    ]
    
    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default='USER',
        help_text='User role for access control'
    )
    
    student = models.OneToOneField(
        'Student',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='user_account',
        help_text='Link to student record if user is a student'
    )
    
    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
    
    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
    
    def is_admin(self):
        """Check if user has administrator role"""
        return self.role == 'ADMIN'
    
    def is_regular_user(self):
        """Check if user has regular user role"""
        return self.role == 'USER'



class Team(models.Model):
    """
    Team model representing a group of students competing together.
    Tracks aggregate points from all team members.
    """
    name = models.CharField(
        max_length=200,
        unique=True,
        help_text='Unique team name'
    )
    
    total_points = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text='Aggregate points from all team members'
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text='Timestamp when team was created'
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text='Timestamp when team was last updated'
    )
    
    class Meta:
        verbose_name = 'Team'
        verbose_name_plural = 'Teams'
        ordering = ['-total_points', 'name']
    
    def __str__(self):
        return f"{self.name} ({self.total_points} points)"


class Student(models.Model):
    """
    Student model representing a participant in the Kalolsavam.
    Tracks individual student information, team membership, and total points.
    """
    name = models.CharField(
        max_length=200,
        help_text='Student full name'
    )
    
    email = models.EmailField(
        unique=True,
        help_text='Student email address (must be unique)'
    )
    
    phone = models.CharField(
        max_length=20,
        blank=True,
        help_text='Student contact phone number'
    )
    
    team = models.ForeignKey(
        Team,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='members',
        help_text='Team the student belongs to'
    )
    
    total_points = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text='Total points earned by student across all items'
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text='Timestamp when student was created'
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text='Timestamp when student was last updated'
    )
    
    class Meta:
        verbose_name = 'Student'
        verbose_name_plural = 'Students'
        ordering = ['-total_points', 'name']
    
    def __str__(self):
        return f"{self.name} ({self.total_points} points)"


class Event(models.Model):
    """
    Event model representing a Kalolsavam cultural festival.
    Contains multiple items/competitions.
    """
    name = models.CharField(
        max_length=200,
        help_text='Event name'
    )
    
    date = models.DateField(
        help_text='Date when the event takes place'
    )
    
    place = models.CharField(
        max_length=200,
        help_text='Location where the event is held'
    )
    
    description = models.TextField(
        blank=True,
        help_text='Detailed description of the event'
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text='Timestamp when event was created'
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text='Timestamp when event was last updated'
    )
    
    class Meta:
        verbose_name = 'Event'
        verbose_name_plural = 'Events'
        ordering = ['-date', 'name']
    
    def __str__(self):
        return f"{self.name} ({self.date})"


class Item(models.Model):
    """
    Item model representing a specific competition or performance category within an event.
    Examples: dance, singing, drama, etc.
    """
    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name='items',
        help_text='Event this item belongs to'
    )
    
    name = models.CharField(
        max_length=200,
        help_text='Item/competition name'
    )
    
    description = models.TextField(
        blank=True,
        help_text='Detailed description of the item'
    )
    
    max_points = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text='Maximum points that can be awarded for this item'
    )
    
    is_team_event = models.BooleanField(
        default=False,
        help_text='Whether this is a group item (group items get double points)'
    )
    
    number_of_judges = models.PositiveIntegerField(
        default=1,
        help_text='Number of judges for this item (for multi-judge marking)'
    )
    
    marks_per_judge = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=100,
        help_text='Maximum marks each judge can award'
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text='Timestamp when item was created'
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text='Timestamp when item was last updated'
    )
    
    class Meta:
        verbose_name = 'Item'
        verbose_name_plural = 'Items'
        ordering = ['event', 'name']
    
    def __str__(self):
        return f"{self.name} ({self.event.name})"
    
    def get_total_max_marks(self):
        """Calculate total maximum marks based on number of judges"""
        return float(self.marks_per_judge) * self.number_of_judges


class ItemParticipant(models.Model):
    """
    ItemParticipant model representing the association between students and items.
    Tracks which students are registered to participate in which items.
    """
    item = models.ForeignKey(
        Item,
        on_delete=models.CASCADE,
        related_name='participants',
        help_text='Item/competition the student is participating in'
    )
    
    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name='item_participations',
        help_text='Student participating in the item'
    )
    
    registered_at = models.DateTimeField(
        auto_now_add=True,
        help_text='Timestamp when student was registered for this item'
    )
    
    class Meta:
        verbose_name = 'Item Participant'
        verbose_name_plural = 'Item Participants'
        unique_together = ['item', 'student']
        ordering = ['item', 'student__name']
    
    def __str__(self):
        return f"{self.student.name} - {self.item.name}"


class Result(models.Model):
    """
    Result model representing the outcome of a student's performance in a specific item.
    Stores marks, grade, points, rank, and remarks for each student-item combination.
    """
    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name='results',
        help_text='Student who participated in this item'
    )
    
    item = models.ForeignKey(
        Item,
        on_delete=models.CASCADE,
        related_name='results',
        help_text='Item/competition this result is for'
    )
    
    marks = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        help_text='Marks obtained out of 100'
    )
    
    grade = models.CharField(
        max_length=2,
        blank=True,
        help_text='Grade (A+, A, B+, B, C, D, E, F)'
    )
    
    points = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text='Grade points earned by the student for this item'
    )
    
    rank = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text='Rank achieved by the student in this item'
    )
    
    remarks = models.TextField(
        blank=True,
        help_text='Additional remarks or comments about the performance'
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text='Timestamp when result was created'
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text='Timestamp when result was last updated'
    )
    
    class Meta:
        verbose_name = 'Result'
        verbose_name_plural = 'Results'
        unique_together = ['student', 'item']
        ordering = ['item', '-points']
    
    def __str__(self):
        return f"{self.student.name} - {self.item.name}: {self.marks} marks ({self.grade})"
    
    def calculate_marks_from_judges(self):
        """
        Calculate average marks from all judge marks.
        Formula: Average of all judge marks (each out of 100)
        """
        judge_marks = self.judge_marks.all()
        
        if judge_marks.exists():
            # Calculate average of all judge marks
            total_marks = sum(float(jm.marks_awarded) for jm in judge_marks)
            num_judges = judge_marks.count()
            
            # Average marks (already out of 100)
            self.marks = total_marks / num_judges if num_judges > 0 else 0
        else:
            # No judge marks, keep current marks
            pass
    
    def calculate_grade_and_points(self):
        """
        Calculate grade and points based on marks and rank.
        Points are calculated based on:
        1. Grade from marks (A+, A, B+, B, C, D, E, F)
        2. Base points from grade
        3. Rank bonus: 1st rank +2, 2nd rank +1
        4. Team events get double points (max 20 instead of 10)
        
        Base points by grade:
        - A+: 10 points
        - A: 9 points
        - B+: 8 points
        - B: 7 points
        - C: 6 points
        - D: 5 points
        - E: 4 points
        - F: 0 points
        
        Rank bonuses:
        - 1st rank: +2 points
        - 2nd rank: +1 point
        
        For team events, all points are doubled (max 20).
        """
        marks = float(self.marks)
        
        # Determine grade based on marks
        if marks >= 90:
            self.grade = 'A+'
            base_points = 10
        elif marks >= 80:
            self.grade = 'A'
            base_points = 9
        elif marks >= 70:
            self.grade = 'B+'
            base_points = 8
        elif marks >= 60:
            self.grade = 'B'
            base_points = 7
        elif marks >= 50:
            self.grade = 'C'
            base_points = 6
        elif marks >= 40:
            self.grade = 'D'
            base_points = 5
        elif marks >= 30:
            self.grade = 'E'
            base_points = 4
        else:
            self.grade = 'F'
            base_points = 0
        
        # Start with base points
        self.points = base_points
        
        # Add rank bonus
        if self.rank == 1:
            self.points += 2  # 1st rank bonus
        elif self.rank == 2:
            self.points += 1  # 2nd rank bonus
        
        # Double points for team events
        if self.item.is_team_event:
            self.points = self.points * 2
    
    def clean(self):
        """
        Validate marks and calculate grade/points.
        """
        from django.core.exceptions import ValidationError
        
        # Validate marks are between 0 and 100
        if self.marks < 0 or self.marks > 100:
            raise ValidationError({
                'marks': 'Marks must be between 0 and 100.'
            })
        
        # Validate points are non-negative
        if self.points < 0:
            raise ValidationError({
                'points': 'Points cannot be negative.'
            })
    
    def save(self, *args, **kwargs):
        """
        Override save to calculate grade and points, then call clean() for validation.
        """
        # Calculate grade and points from marks
        self.calculate_grade_and_points()
        
        # Validate
        self.clean()
        
        # Save
        super().save(*args, **kwargs)
        
        # Recalculate student and team totals
        from kalolsavam.services import ScoreCalculator
        ScoreCalculator.recalculate_student_total(self.student.id)
        if self.student.team:
            ScoreCalculator.recalculate_team_total(self.student.team.id)


class JudgeMarks(models.Model):
    """
    JudgeMarks model for storing individual judge marks for group items.
    Multiple judges can award marks, which are then aggregated and converted to a final score.
    """
    result = models.ForeignKey(
        Result,
        on_delete=models.CASCADE,
        related_name='judge_marks',
        help_text='Result this judge mark belongs to'
    )
    
    judge_number = models.PositiveIntegerField(
        help_text='Judge number (1, 2, 3, etc.)'
    )
    
    marks_awarded = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        help_text='Marks awarded by this judge'
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text='Timestamp when marks were entered'
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text='Timestamp when marks were last updated'
    )
    
    class Meta:
        verbose_name = 'Judge Marks'
        verbose_name_plural = 'Judge Marks'
        unique_together = ['result', 'judge_number']
        ordering = ['result', 'judge_number']
    
    def __str__(self):
        return f"Judge {self.judge_number} - {self.result.student.name} ({self.marks_awarded} marks)"
    
    def clean(self):
        """Validate judge marks"""
        from django.core.exceptions import ValidationError
        
        # Validate marks are non-negative
        if self.marks_awarded < 0:
            raise ValidationError({
                'marks_awarded': 'Marks cannot be negative.'
            })
        
        # Validate marks don't exceed 100 (each judge marks out of 100)
        if self.marks_awarded > 100:
            raise ValidationError({
                'marks_awarded': 'Marks cannot exceed 100.'
            })
    
    def save(self, *args, **kwargs):
        """Override save to validate and update result marks"""
        self.clean()
        super().save(*args, **kwargs)
        
        # Recalculate total marks for the result
        self.result.calculate_marks_from_judges()
        self.result.save()


    class ItemParticipant(models.Model):
        """
        ItemParticipant model representing the association between students and items.
        Tracks which students are registered to participate in which items.
        """
        item = models.ForeignKey(
            Item,
            on_delete=models.CASCADE,
            related_name='participants',
            help_text='Item/competition the student is participating in'
        )

        student = models.ForeignKey(
            Student,
            on_delete=models.CASCADE,
            related_name='item_participations',
            help_text='Student participating in the item'
        )

        registered_at = models.DateTimeField(
            auto_now_add=True,
            help_text='Timestamp when student was registered for this item'
        )

        class Meta:
            verbose_name = 'Item Participant'
            verbose_name_plural = 'Item Participants'
            unique_together = ['item', 'student']
            ordering = ['item', 'student__name']

        def __str__(self):
            return f"{self.student.name} - {self.item.name}"


