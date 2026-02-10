# Design Document: Kalolsavam Management System

## Overview

The Kalolsavam Management System is a Django-based web application that provides a comprehensive platform for managing cultural festival events, participants, and scoring. The system implements role-based access control with two primary user types: regular Users (students) who can view their performance data, and Administrators who have full CRUD capabilities for managing events, students, and results.

The architecture follows Django's MVT (Model-View-Template) pattern with a clear separation between data models, business logic, and presentation layers. The system emphasizes data integrity through proper foreign key relationships and automatic recalculation of aggregate scores.

## Architecture

### High-Level Architecture

The system follows a three-tier web application architecture:

1. **Presentation Layer**: Django templates with responsive CSS for desktop and mobile views
2. **Application Layer**: Django views and forms handling business logic and request processing
3. **Data Layer**: PostgreSQL/SQLite database with Django ORM for data persistence

### Component Diagram

```mermaid
graph TB
    subgraph "Presentation Layer"
        UT[User Templates]
        AT[Admin Templates]
        LT[Leaderboard Templates]
    end
    
    subgraph "Application Layer"
        AUTH[Authentication Middleware]
        UV[User Views]
        AV[Admin Views]
        LV[Leaderboard Views]
        CALC[Score Calculator]
    end
    
    subgraph "Data Layer"
        USER[User Model]
        EVENT[Event Model]
        ITEM[Item Model]
        STUDENT[Student Model]
        TEAM[Team Model]
        RESULT[Result Model]
    end
    
    UT --> UV
    AT --> AV
    LT --> LV
    UV --> AUTH
    AV --> AUTH
    LV --> AUTH
    
    UV --> STUDENT
    UV --> RESULT
    UV --> TEAM
    
    AV --> EVENT
    AV --> ITEM
    AV --> STUDENT
    AV --> RESULT
    AV --> TEAM
    AV --> CALC
    
    LV --> STUDENT
    LV --> TEAM
    LV --> CALC
    
    CALC --> RESULT
    CALC --> STUDENT
    CALC --> TEAM
```

### Technology Stack

- **Backend Framework**: Django 4.x
- **Database**: PostgreSQL (production) / SQLite (development)
- **Authentication**: Django's built-in authentication system with custom user roles
- **Frontend**: Django templates with Bootstrap 5 for responsive design
- **Testing**: Django TestCase for unit tests, Hypothesis for property-based testing

## Components and Interfaces

### Data Models

#### User Model (extends Django AbstractUser)
```python
class User(AbstractUser):
    ROLE_CHOICES = [
        ('USER', 'User'),
        ('ADMIN', 'Administrator'),
    ]
    role = CharField(max_length=10, choices=ROLE_CHOICES, default='USER')
    student = OneToOneField('Student', null=True, blank=True, on_delete=SET_NULL)
```

#### Team Model
```python
class Team(Model):
    name = CharField(max_length=200, unique=True)
    total_points = DecimalField(max_digits=10, decimal_places=2, default=0)
    created_at = DateTimeField(auto_now_add=True)
    updated_at = DateTimeField(auto_now=True)
```

#### Student Model
```python
class Student(Model):
    name = CharField(max_length=200)
    email = EmailField(unique=True)
    phone = CharField(max_length=20, blank=True)
    team = ForeignKey(Team, on_delete=SET_NULL, null=True, related_name='members')
    total_points = DecimalField(max_digits=10, decimal_places=2, default=0)
    created_at = DateTimeField(auto_now_add=True)
    updated_at = DateTimeField(auto_now=True)
```

#### Event Model
```python
class Event(Model):
    name = CharField(max_length=200)
    date = DateField()
    place = CharField(max_length=200)
    description = TextField(blank=True)
    created_at = DateTimeField(auto_now_add=True)
    updated_at = DateTimeField(auto_now=True)
```

#### Item Model
```python
class Item(Model):
    event = ForeignKey(Event, on_delete=CASCADE, related_name='items')
    name = CharField(max_length=200)
    description = TextField(blank=True)
    max_points = DecimalField(max_digits=10, decimal_places=2)
    created_at = DateTimeField(auto_now_add=True)
    updated_at = DateTimeField(auto_now=True)
```

#### ItemParticipant Model
```python
class ItemParticipant(Model):
    item = ForeignKey(Item, on_delete=CASCADE, related_name='participants')
    student = ForeignKey(Student, on_delete=CASCADE, related_name='item_participations')
    registered_at = DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['item', 'student']
```

#### Result Model
```python
class Result(Model):
    student = ForeignKey(Student, on_delete=CASCADE, related_name='results')
    item = ForeignKey(Item, on_delete=CASCADE, related_name='results')
    points = DecimalField(max_digits=10, decimal_places=2, default=0)
    rank = PositiveIntegerField(null=True, blank=True)
    grade = CharField(max_length=10, blank=True)  # A+, A, B+, B, C, etc.
    remarks = TextField(blank=True)
    created_at = DateTimeField(auto_now_add=True)
    updated_at = DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['student', 'item']
```

### Core Services

#### ScoreCalculator Service
```python
class ScoreCalculator:
    @staticmethod
    def recalculate_student_total(student_id):
        """Recalculate total points for a student from all their results"""
        student = Student.objects.get(id=student_id)
        total = Result.objects.filter(student=student).aggregate(
            total=Sum('points')
        )['total'] or 0
        student.total_points = total
        student.save()
        return total
    
    @staticmethod
    def recalculate_team_total(team_id):
        """Recalculate total points for a team from all member totals"""
        team = Team.objects.get(id=team_id)
        total = Student.objects.filter(team=team).aggregate(
            total=Sum('total_points')
        )['total'] or 0
        team.total_points = total
        team.save()
        return total
    
    @staticmethod
    def recalculate_all():
        """Recalculate all student and team totals"""
        for student in Student.objects.all():
            ScoreCalculator.recalculate_student_total(student.id)
        for team in Team.objects.all():
            ScoreCalculator.recalculate_team_total(team.id)
```

#### ItemParticipantService
```python
class ItemParticipantService:
    @staticmethod
    def add_participant_to_item(item_id, student_id):
        """Add a student as participant to an item"""
        item = Item.objects.get(id=item_id)
        student = Student.objects.get(id=student_id)
        participant, created = ItemParticipant.objects.get_or_create(
            item=item, student=student
        )
        return participant, created
    
    @staticmethod
    def remove_participant_from_item(item_id, student_id):
        """Remove a student from item participation"""
        ItemParticipant.objects.filter(
            item_id=item_id, student_id=student_id
        ).delete()
    
    @staticmethod
    def get_item_participants(item_id):
        """Get all participants for a specific item"""
        return ItemParticipant.objects.filter(item_id=item_id).select_related('student')
    
    @staticmethod
    def get_student_items(student_id):
        """Get all items a student is participating in"""
        return ItemParticipant.objects.filter(student_id=student_id).select_related('item')

#### MarksEntryService
```python
class MarksEntryService:
    @staticmethod
    def enter_marks_for_item(item_id, marks_data):
        """
        Enter marks for all participants in an item
        marks_data: [{'student_id': 1, 'points': 85.5, 'grade': 'A'}, ...]
        """
        item = Item.objects.get(id=item_id)
        results = []
        
        # Sort by points to assign ranks
        sorted_marks = sorted(marks_data, key=lambda x: x['points'], reverse=True)
        
        current_rank = 1
        previous_points = None
        
        for idx, mark_data in enumerate(sorted_marks, 1):
            points = mark_data['points']
            if points != previous_points:
                current_rank = idx
            
            result, created = Result.objects.update_or_create(
                student_id=mark_data['student_id'],
                item=item,
                defaults={
                    'points': points,
                    'rank': current_rank,
                    'grade': mark_data.get('grade', ''),
                    'remarks': mark_data.get('remarks', '')
                }
            )
            results.append(result)
            previous_points = points
        
        # Trigger recalculation for all affected students
        for result in results:
            ScoreCalculator.recalculate_student_total(result.student.id)
            if result.student.team:
                ScoreCalculator.recalculate_team_total(result.student.team.id)
        
        return results
    
    @staticmethod
    def get_item_results_with_positions(item_id):
        """Get all results for an item sorted by rank"""
        return Result.objects.filter(item_id=item_id).select_related('student').order_by('rank', '-points')

#### TeamPointsService
```python
class TeamPointsService:
    @staticmethod
    def get_team_detailed_breakdown(team_id):
        """Get detailed breakdown of team points by member"""
        team = Team.objects.get(id=team_id)
        members = Student.objects.filter(team=team).prefetch_related('results__item')
        
        breakdown = []
        for member in members:
            member_results = member.results.all()
            member_data = {
                'student': member,
                'total_points': member.total_points,
                'items_participated': member_results.count(),
                'results': member_results.order_by('-points')
            }
            breakdown.append(member_data)
        
        # Get team ranking
        team_rank = Team.objects.filter(total_points__gt=team.total_points).count() + 1
        
        return {
            'team': team,
            'rank': team_rank,
            'members_breakdown': breakdown,
            'total_members': len(breakdown)
        }

#### LeaderboardService
```python
class LeaderboardService:
    @staticmethod
    def get_student_leaderboard():
        """Get ranked list of students by total points"""
        students = Student.objects.all().order_by('-total_points', 'name')
        return LeaderboardService._assign_ranks(students, 'total_points')
    
    @staticmethod
    def get_team_leaderboard():
        """Get ranked list of teams by total points"""
        teams = Team.objects.all().order_by('-total_points', 'name')
        return LeaderboardService._assign_ranks(teams, 'total_points')
    
    @staticmethod
    def _assign_ranks(queryset, points_field):
        """Assign ranks handling ties"""
        ranked = []
        current_rank = 1
        previous_points = None
        
        for idx, obj in enumerate(queryset, 1):
            points = getattr(obj, points_field)
            if points != previous_points:
                current_rank = idx
            ranked.append({
                'object': obj,
                'rank': current_rank,
                'points': points
            })
            previous_points = points
        
        return ranked
```
```

### View Layer

#### User Views
- `user_dashboard`: Display user's individual results and team points
- `user_results`: Detailed view of user's performance in each item
- `user_team_view`: Display team members and aggregate points with detailed breakdown
- `item_results_view`: Display all participants' results for a specific item with positions and grades

#### Admin Views
- `admin_dashboard`: Overview of system statistics
- `event_list`, `event_create`, `event_update`, `event_delete`: Event CRUD
- `student_list`, `student_create`, `student_update`, `student_delete`: Student CRUD
- `item_participants_view`: View and manage participants for a specific item
- `item_participants_add`: Add participants to a specific item
- `item_participants_remove`: Remove participants from a specific item
- `item_marks_entry`: Enter marks, grades, and positions for participants in a specific item
- `result_create`, `result_update`, `result_delete`: Result management
- `admin_leaderboard`: Admin view of leaderboard with management options

#### Public Views
- `leaderboard_view`: Public leaderboard display for students and teams
- `login_view`, `logout_view`: Authentication endpoints

### URL Structure

```
/                           # Home/Login page
/login/                     # Login page
/logout/                    # Logout endpoint
/user/dashboard/            # User dashboard
/user/results/              # User's detailed results
/user/team/                 # User's team view with detailed breakdown
/item/<id>/results/         # Item-specific results view (all participants)
/leaderboard/               # Public leaderboard
/admin/dashboard/           # Admin dashboard
/admin/events/              # Event list
/admin/events/create/       # Create event
/admin/events/<id>/edit/    # Edit event
/admin/events/<id>/delete/  # Delete event
/admin/students/            # Student list
/admin/students/create/     # Create student
/admin/students/<id>/edit/  # Edit student
/admin/students/<id>/delete/ # Delete student
/admin/items/<id>/participants/ # View participants for specific item
/admin/items/<id>/participants/add/ # Add participants to item
/admin/items/<id>/participants/remove/<student_id>/ # Remove participant from item
/admin/items/<id>/marks/    # Marks entry for specific item
/admin/results/create/      # Create result
/admin/results/<id>/edit/   # Edit result
/admin/results/<id>/delete/ # Delete result
```

### Authentication and Authorization

#### Middleware
Custom middleware checks user role on each request:
```python
class RoleCheckMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        if request.path.startswith('/admin/'):
            if not request.user.is_authenticated or request.user.role != 'ADMIN':
                return HttpResponseForbidden("Access denied")
        return self.get_response(request)
```

#### Decorators
```python
def admin_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or request.user.role != 'ADMIN':
            return HttpResponseForbidden("Admin access required")
        return view_func(request, *args, **kwargs)
    return wrapper
```

## Data Models

### Entity Relationship Diagram

```mermaid
erDiagram
    User ||--o| Student : "linked to"
    Student }o--|| Team : "belongs to"
    Student ||--o{ Result : "has"
    Student ||--o{ ItemParticipant : "participates in"
    Item ||--o{ Result : "scored in"
    Item ||--o{ ItemParticipant : "has participants"
    Event ||--o{ Item : "contains"
    
    User {
        int id PK
        string username
        string password
        string role
        int student_id FK
    }
    
    Team {
        int id PK
        string name
        decimal total_points
        datetime created_at
        datetime updated_at
    }
    
    Student {
        int id PK
        string name
        string email
        string phone
        int team_id FK
        decimal total_points
        datetime created_at
        datetime updated_at
    }
    
    Event {
        int id PK
        string name
        date date
        string place
        text description
        datetime created_at
        datetime updated_at
    }
    
    Item {
        int id PK
        int event_id FK
        string name
        text description
        decimal max_points
        datetime created_at
        datetime updated_at
    }
    
    ItemParticipant {
        int id PK
        int item_id FK
        int student_id FK
        datetime registered_at
    }
    
    Result {
        int id PK
        int student_id FK
        int item_id FK
        decimal points
        int rank
        string grade
        text remarks
        datetime created_at
        datetime updated_at
    }
```

### Data Integrity Rules

1. **Cascading Deletes**: When an Event is deleted, all associated Items are deleted. When an Item is deleted, all associated Results are deleted.
2. **Soft References**: When a Team is deleted, Students are not deleted but their team reference is set to NULL.
3. **Unique Constraints**: Each Student can have only one Result per Item (enforced by unique_together constraint).
4. **Non-negative Points**: Points must be non-negative decimal values.
5. **Automatic Timestamps**: All models track creation and update timestamps automatically.

### Score Aggregation Logic

1. **Student Total Points**: Sum of all points from Results associated with the Student
2. **Team Total Points**: Sum of total_points from all Students belonging to the Team
3. **Recalculation Triggers**:
   - When a Result is created, updated, or deleted → recalculate Student total → recalculate Team total
   - When a Student's team assignment changes → recalculate both old and new Team totals
   - When a Student is deleted → recalculate Team total


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Authentication and Authorization Properties

**Property 1: Unauthenticated access denial**
*For any* protected endpoint, attempting to access it without valid authentication credentials should result in access denial.
**Validates: Requirements 1.1**

**Property 2: Role assignment correctness**
*For any* successful authentication, the system should assign a role that matches the user's stored role in the database.
**Validates: Requirements 1.2**

**Property 3: User authorization boundary**
*For any* administrative endpoint and any user with role 'USER', access attempts should be denied with an authorization error.
**Validates: Requirements 1.3**

**Property 4: Admin access completeness**
*For any* administrative endpoint and any user with role 'ADMIN', access should be granted.
**Validates: Requirements 1.4**

### User Module Properties

**Property 5: Results completeness**
*For any* student, requesting their individual results should return all Result records associated with that student.
**Validates: Requirements 2.1**

**Property 6: Result data completeness**
*For any* result in a student's individual results view, the response should include both points and rank fields with their correct values.
**Validates: Requirements 2.2, 2.3**

**Property 7: Team points calculation**
*For any* team, the displayed team total points should equal the sum of total_points from all students belonging to that team.
**Validates: Requirements 3.1, 3.2**

**Property 8: Leaderboard sort order**
*For any* leaderboard (student or team), the returned list should be sorted by total_points in descending order.
**Validates: Requirements 4.1**

**Property 9: Leaderboard completeness**
*For any* leaderboard request, the response should include both a student leaderboard and a team leaderboard.
**Validates: Requirements 4.2, 8.4**

**Property 10: Tie handling in rankings**
*For any* two entities (students or teams) with equal total_points, they should be assigned the same rank in the leaderboard.
**Validates: Requirements 4.3**

### Administrator Module Properties

**Property 11: Event CRUD persistence**
*For any* event created or updated by an administrator, all fields (name, date, place, description) should be persisted and retrievable immediately.
**Validates: Requirements 5.1, 5.2, 9.1**

**Property 12: Event deletion cascade**
*For any* event with associated items, deleting the event should also delete all associated items and their results.
**Validates: Requirements 5.3, 9.3**

**Property 13: Item-event association**
*For any* item created for an event, the item should be associated with that event and appear in the event's items list.
**Validates: Requirements 5.4**

**Property 14: Student CRUD persistence**
*For any* student created or updated by an administrator, all fields (name, email, phone, team) should be persisted and retrievable immediately.
**Validates: Requirements 6.1, 6.2, 9.1**

**Property 15: Student deletion cascade**
*For any* student with associated results, deleting the student should also delete all associated results and trigger team points recalculation.
**Validates: Requirements 6.3, 9.2**

**Property 16: Team assignment recalculation**
*For any* student assigned to a team, the team's total_points should be recalculated to include that student's total_points.
**Validates: Requirements 6.4**

**Property 17: Points assignment triggers recalculation**
*For any* result created or updated with points, the associated student's total_points should be recalculated as the sum of all their result points, and their team's total_points should be recalculated as the sum of all member totals.
**Validates: Requirements 7.1, 7.2**

**Property 18: Result-item association**
*For any* result created for a student and item, the result should be associated with both entities and retrievable through either relationship.
**Validates: Requirements 7.3**

**Property 19: Leaderboard automatic update**
*For any* modification to points (create, update, or delete result), the leaderboard rankings should reflect the new point totals and correct sort order.
**Validates: Requirements 7.4, 8.2**

**Property 20: Non-negative points validation**
*For any* attempt to assign negative points to a result, the system should reject the operation with a validation error.
**Validates: Requirements 7.5**

**Property 21: Leaderboard entity completeness**
*For any* leaderboard request, all students should appear in the student leaderboard and all teams should appear in the team leaderboard.
**Validates: Requirements 8.1**

**Property 22: Manual leaderboard refresh**
*For any* state of the database, requesting a leaderboard refresh should produce rankings that match the current point totals in the database.
**Validates: Requirements 8.3**

### Data Integrity Properties

**Property 23: Student-item uniqueness**
*For any* student and item combination, at most one result should exist (enforced by unique constraint).
**Validates: Requirements 9.4**

**Property 24: Points non-negativity invariant**
*For any* result, student, or team in the database, the points or total_points field should always be non-negative.
**Validates: Requirements 7.5**

**Property 25: Item results completeness**
*For any* item with associated results, requesting item-specific results should return all and only the results associated with that item.
**Validates: Requirements 4.1**

**Property 26: Item results display fields**
*For any* result in an item-specific results view, the response should include participant name, rank, and points fields with their correct values.
**Validates: Requirements 4.2, 4.5**

**Property 27: Item results sort order**
*For any* item with multiple results, the item-specific results should be sorted by points in descending order.
**Validates: Requirements 4.3**

**Property 28: Team points display completeness**
*For any* team, the team points view should include the team's total points, member breakdown, and team ranking.
**Validates: Requirements 5.1, 5.2, 5.3**

**Property 29: Team member participation count**
*For any* team member in the team points breakdown, the displayed participation count should equal the number of items that member is registered for.
**Validates: Requirements 5.4**

**Property 30: Item participant association**
*For any* student added as a participant to an item, an ItemParticipant association should be created and retrievable.
**Validates: Requirements 8.2**

**Property 31: Item participants completeness**
*For any* item, viewing participants should return all and only the students who have ItemParticipant associations with that item.
**Validates: Requirements 8.3**

**Property 32: Participant removal preserves student**
*For any* participant removed from an item, the ItemParticipant association should be deleted but the Student record should remain unchanged.
**Validates: Requirements 8.4**

**Property 33: Student existence validation**
*For any* attempt to add a non-existent student as a participant to an item, the operation should fail with a validation error.
**Validates: Requirements 8.5**

**Property 34: Multiple item participation**
*For any* student, they should be able to be added as a participant to multiple items without restriction.
**Validates: Requirements 8.6**

**Property 35: Marks storage completeness**
*For any* marks entered for a participant in an item, all fields (points, rank, grade) should be stored and retrievable in the Result record.
**Validates: Requirements 10.2**

**Property 36: Marks update triggers recalculation**
*For any* marks updated for a participant, the participant's total points and their team's total points should be recalculated to reflect the new values.
**Validates: Requirements 10.3**

**Property 37: Automatic position assignment**
*For any* set of marks entered for participants in an item, positions should be automatically assigned based on points in descending order, with tied scores receiving the same rank.
**Validates: Requirements 10.4**

**Property 38: Points range validation**
*For any* attempt to enter points outside the allowed range for an item (negative or exceeding max_points), the operation should fail with a validation error.
**Validates: Requirements 10.5**

## Error Handling

### Validation Errors

1. **Authentication Failures**: Return 401 Unauthorized with clear error message
2. **Authorization Failures**: Return 403 Forbidden with role requirement message
3. **Invalid Points**: Return 400 Bad Request with validation error details
4. **Duplicate Results**: Return 400 Bad Request indicating student already has result for that item
5. **Missing Required Fields**: Return 400 Bad Request with field-specific error messages

### Database Errors

1. **Integrity Violations**: Catch database integrity errors and return user-friendly messages
2. **Foreign Key Violations**: Prevent deletion of referenced entities or handle cascading appropriately
3. **Unique Constraint Violations**: Return clear error messages indicating which field must be unique

### Not Found Errors

1. **Entity Not Found**: Return 404 Not Found when requested entity doesn't exist
2. **Empty Results**: Return empty list with 200 OK (not an error condition)

### Error Response Format

All errors should return JSON responses with consistent structure:
```python
{
    "error": "Error type",
    "message": "Human-readable error message",
    "details": {
        "field": "Specific field error details"
    }
}
```

### Signal Handlers for Automatic Recalculation

```python
@receiver(post_save, sender=Result)
def recalculate_on_result_save(sender, instance, **kwargs):
    """Recalculate student and team totals when result is saved"""
    ScoreCalculator.recalculate_student_total(instance.student.id)
    if instance.student.team:
        ScoreCalculator.recalculate_team_total(instance.student.team.id)

@receiver(post_delete, sender=Result)
def recalculate_on_result_delete(sender, instance, **kwargs):
    """Recalculate student and team totals when result is deleted"""
    ScoreCalculator.recalculate_student_total(instance.student.id)
    if instance.student.team:
        ScoreCalculator.recalculate_team_total(instance.student.team.id)

@receiver(post_save, sender=Student)
def recalculate_on_team_change(sender, instance, **kwargs):
    """Recalculate team totals when student's team changes"""
    if instance.team:
        ScoreCalculator.recalculate_team_total(instance.team.id)
    # Also recalculate old team if team was changed
    if hasattr(instance, '_old_team_id') and instance._old_team_id:
        ScoreCalculator.recalculate_team_total(instance._old_team_id)

@receiver(post_save, sender=ItemParticipant)
def log_participant_addition(sender, instance, created, **kwargs):
    """Log when a participant is added to an item"""
    if created:
        logger.info(f"Student {instance.student.name} added to item {instance.item.name}")

@receiver(post_delete, sender=ItemParticipant)
def log_participant_removal(sender, instance, **kwargs):
    """Log when a participant is removed from an item"""
    logger.info(f"Student {instance.student.name} removed from item {instance.item.name}")
```

## Testing Strategy

### Dual Testing Approach

The testing strategy employs both unit testing and property-based testing to ensure comprehensive coverage:

- **Unit tests**: Verify specific examples, edge cases, and error conditions
- **Property tests**: Verify universal properties across all inputs using randomized test data

Together, these approaches provide comprehensive coverage where unit tests catch concrete bugs and property tests verify general correctness across a wide range of inputs.

### Property-Based Testing Configuration

**Library**: Hypothesis (Python property-based testing library)

**Configuration**:
- Minimum 100 iterations per property test (due to randomization)
- Each property test must reference its design document property
- Tag format: `# Feature: kalolsavam-management, Property {number}: {property_text}`

**Example Property Test Structure**:
```python
from hypothesis import given, strategies as st
from hypothesis import settings

@settings(max_examples=100)
@given(
    student=st.builds(Student, name=st.text(min_size=1, max_size=100)),
    points=st.decimals(min_value=0, max_value=100, places=2)
)
def test_property_17_points_assignment_triggers_recalculation(student, points):
    """
    Feature: kalolsavam-management, Property 17: Points assignment triggers recalculation
    For any result created or updated with points, the associated student's 
    total_points should be recalculated as the sum of all their result points.
    """
    # Test implementation
    pass
```

### Unit Testing Strategy

**Focus Areas**:
1. **Edge Cases**:
   - Empty results lists (no participation)
   - Students without team assignments
   - Events with no items
   - Zero points scenarios

2. **Error Conditions**:
   - Negative points validation
   - Duplicate result creation
   - Invalid authentication credentials
   - Unauthorized access attempts

3. **Integration Points**:
   - Signal handlers for automatic recalculation
   - Cascading deletes
   - Role-based access control middleware

4. **Specific Examples**:
   - Login with valid credentials
   - Create event with specific data
   - Calculate team points with known values

### Test Coverage Goals

- **Model Layer**: 100% coverage of model methods and properties
- **Service Layer**: 100% coverage of ScoreCalculator and LeaderboardService
- **View Layer**: 90%+ coverage of view functions
- **Property Tests**: One test per correctness property (24 property tests)
- **Unit Tests**: Minimum 50 unit tests covering edge cases and examples

### Testing Tools

- **Django TestCase**: For unit tests with database transactions
- **Hypothesis**: For property-based testing with random data generation
- **Coverage.py**: For measuring test coverage
- **Factory Boy**: For creating test fixtures and model instances

### Continuous Integration

All tests should run on every commit:
1. Run unit tests
2. Run property tests (100 iterations each)
3. Generate coverage report
4. Fail build if coverage drops below 85%
