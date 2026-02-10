from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from kalolsavam.models import Student, Team


def home(request):
    """Public home page view - no login required"""
    from kalolsavam.models import Event, Item, SiteSettings
    from kalolsavam.services import LeaderboardService
    from django.db.models import Count, Q
    
    # Get site settings
    site_settings = SiteSettings.get_settings()
    
    # Get upcoming events
    from datetime import date
    events = Event.objects.filter(date__gte=date.today()).order_by('date')[:3]
    
    # Get all events for browsing
    all_events = Event.objects.all().order_by('-date')
    
    # Get items with participant counts
    items = Item.objects.annotate(
        participant_count=Count('participants')
    ).order_by('event__date', 'name')[:6]
    
    # Calculate total items and completed items (items with results)
    total_items = Item.objects.count()
    completed_items = Item.objects.annotate(
        results_count=Count('results')
    ).filter(results_count__gt=0).count()
    
    # Get top 5 students and teams for preview
    student_leaderboard = LeaderboardService.get_student_leaderboard()[:5]
    team_leaderboard = LeaderboardService.get_team_leaderboard()[:5]
    
    context = {
        'site_settings': site_settings,
        'events': events,
        'all_events': all_events,
        'items': items,
        'total_items': total_items,
        'completed_items': completed_items,
        'student_leaderboard': student_leaderboard,
        'team_leaderboard': team_leaderboard,
    }
    
    # Redirect admin users to dashboard
    if request.user.is_authenticated and hasattr(request.user, 'role') and request.user.role == 'ADMIN':
        return redirect('admin_dashboard')
    
    return render(request, 'home.html', context)


def login_view(request):
    """Admin login view - only for administrators"""
    if request.user.is_authenticated and hasattr(request.user, 'role') and request.user.role == 'ADMIN':
        return redirect('admin_dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            # Only allow admin users to login
            if hasattr(user, 'role') and user.role == 'ADMIN':
                login(request, user)
                messages.success(request, f'Welcome back, {user.username}!')
                return redirect('admin_dashboard')
            else:
                messages.error(request, 'Access denied. Admin login only.')
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'login.html')


def logout_view(request):
    """Logout view"""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('login_view')


def register_view(request):
    """Student registration view"""
    if request.user.is_authenticated:
        if request.user.role == 'ADMIN':
            return redirect('admin_dashboard')
        else:
            return redirect('user_dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password_confirm = request.POST.get('password_confirm')
        name = request.POST.get('name')
        phone = request.POST.get('phone', '')
        team_id = request.POST.get('team')
        
        # Validation
        if not all([username, email, password, password_confirm, name]):
            messages.error(request, 'Please fill in all required fields.')
            return render(request, 'register.html', {'teams': Team.objects.all()})
        
        if password != password_confirm:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'register.html', {'teams': Team.objects.all()})
        
        if len(password) < 6:
            messages.error(request, 'Password must be at least 6 characters long.')
            return render(request, 'register.html', {'teams': Team.objects.all()})
        
        # Check if username already exists
        from django.contrib.auth import get_user_model
        User = get_user_model()
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists. Please choose another.')
            return render(request, 'register.html', {'teams': Team.objects.all()})
        
        # Check if email already exists
        if Student.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered. Please use another email.')
            return render(request, 'register.html', {'teams': Team.objects.all()})
        
        try:
            # Create student record
            team = None
            if team_id:
                team = Team.objects.get(id=team_id)
            
            student = Student.objects.create(
                name=name,
                email=email,
                phone=phone,
                team=team
            )
            
            # Create user account
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                role='USER',
                student=student
            )
            
            messages.success(request, 'Registration successful! You can now login.')
            return redirect('login_view')
            
        except Exception as e:
            messages.error(request, f'Registration failed: {str(e)}')
            return render(request, 'register.html', {'teams': Team.objects.all()})
    
    teams = Team.objects.all()
    return render(request, 'register.html', {'teams': teams})


@login_required
def user_dashboard(request):
    """User dashboard"""
    if request.user.role != 'USER':
        messages.error(request, 'Access denied. Admin users cannot access user dashboard.')
        return redirect('admin_dashboard')
    
    # Get user's student record
    student = request.user.student
    
    context = {
        'student': student,
    }
    return render(request, 'user/dashboard.html', context)


@login_required
def user_results(request):
    """User results view"""
    if request.user.role != 'USER':
        messages.error(request, 'Access denied.')
        return redirect('admin_dashboard')
    
    student = request.user.student
    if not student:
        messages.warning(request, 'No student record found for your account.')
        return redirect('user_dashboard')
    
    results = student.results.all().select_related('item', 'item__event')
    
    context = {
        'student': student,
        'results': results,
    }
    return render(request, 'user/results.html', context)


@login_required
def user_team_view(request):
    """User team view"""
    if request.user.role != 'USER':
        messages.error(request, 'Access denied.')
        return redirect('admin_dashboard')
    
    student = request.user.student
    if not student:
        messages.warning(request, 'No student record found for your account.')
        return redirect('user_dashboard')
    
    team = student.team
    if team:
        # Use TeamPointsService for detailed breakdown
        from kalolsavam.services import TeamPointsService
        team_data = TeamPointsService.get_team_detailed_breakdown(team.id)
    else:
        team_data = None
    
    context = {
        'student': student,
        'team': team,
        'team_data': team_data,
    }
    return render(request, 'user/team.html', context)


def item_results_view(request, item_id):
    """Public view - all results for a specific item (no marks shown)"""
    from kalolsavam.models import Item
    from kalolsavam.services import MarksEntryService
    
    try:
        item = Item.objects.select_related('event').get(id=item_id)
        results = MarksEntryService.get_item_results_with_positions(item_id)
        
        context = {
            'item': item,
            'results': results,
            'show_marks': False,  # Hide marks from public view
        }
        return render(request, 'public/item_results.html', context)
    except Item.DoesNotExist:
        messages.error(request, 'Item not found.')
        return redirect('home')


def leaderboard_view(request):
    """Public leaderboard view with items"""
    from kalolsavam.services import LeaderboardService
    from kalolsavam.models import Item
    from django.db.models import Count
    
    # Get leaderboards using the service
    student_leaderboard = LeaderboardService.get_student_leaderboard()
    team_leaderboard = LeaderboardService.get_team_leaderboard()
    
    # Get items with results count
    items = Item.objects.select_related('event').annotate(
        results_count=Count('results')
    ).filter(results_count__gt=0).order_by('event__date', 'name')
    
    context = {
        'student_leaderboard': student_leaderboard,
        'team_leaderboard': team_leaderboard,
        'items': items,
    }
    return render(request, 'leaderboard.html', context)


@login_required
def admin_dashboard(request):
    """Admin dashboard"""
    if request.user.role != 'ADMIN':
        messages.error(request, 'Access denied. You must be an administrator.')
        return redirect('user_dashboard')
    
    from kalolsavam.models import Student, Team, Event, Result
    
    # Get statistics
    total_students = Student.objects.count()
    total_teams = Team.objects.count()
    total_events = Event.objects.count()
    total_results = Result.objects.count()
    
    context = {
        'total_students': total_students,
        'total_teams': total_teams,
        'total_events': total_events,
        'total_results': total_results,
    }
    return render(request, 'admin/dashboard.html', context)


@login_required
def event_list(request):
    """Event list view"""
    if request.user.role != 'ADMIN':
        messages.error(request, 'Access denied.')
        return redirect('user_dashboard')
    
    from kalolsavam.models import Event
    events = Event.objects.all().order_by('-date')
    
    context = {
        'events': events,
    }
    return render(request, 'admin/event_list.html', context)


@login_required
def student_list(request):
    """Student list view"""
    if request.user.role != 'ADMIN':
        messages.error(request, 'Access denied.')
        return redirect('user_dashboard')
    
    from kalolsavam.models import Student
    students = Student.objects.all().select_related('team').order_by('-total_points', 'name')
    
    context = {
        'students': students,
    }
    return render(request, 'admin/student_list.html', context)


@login_required
def student_participation(request):
    """Item participation list - shows items with participant counts"""
    if request.user.role != 'ADMIN':
        messages.error(request, 'Access denied.')
        return redirect('user_dashboard')
    
    from kalolsavam.models import Item, Event
    from django.db.models import Count
    
    # Get all items with participant counts
    items = Item.objects.select_related('event').annotate(
        participant_count=Count('participants')
    ).order_by('event__date', 'event__name', 'name')
    
    # Get all events for filtering
    events = Event.objects.all().order_by('date')
    
    context = {
        'items': items,
        'events': events,
    }
    return render(request, 'admin/student_participation.html', context)


@login_required
def item_calling_list(request, item_id):
    """Calling list for a specific item - shows all participants"""
    if request.user.role != 'ADMIN':
        messages.error(request, 'Access denied.')
        return redirect('user_dashboard')
    
    from kalolsavam.models import Item
    from kalolsavam.services import ItemParticipantService
    
    try:
        item = Item.objects.select_related('event').get(id=item_id)
        participants = ItemParticipantService.get_item_participants(item_id)
        
        context = {
            'item': item,
            'participants': participants,
        }
        return render(request, 'admin/item_calling_list.html', context)
    except Item.DoesNotExist:
        messages.error(request, 'Item not found.')
        return redirect('items_list')


@login_required
def items_list(request):
    """List all items with participant counts"""
    if request.user.role != 'ADMIN':
        messages.error(request, 'Access denied.')
        return redirect('user_dashboard')
    
    from kalolsavam.models import Item
    from django.db.models import Count
    
    items = Item.objects.select_related('event').annotate(
        participant_count=Count('results')
    ).order_by('event__date', 'name')
    
    context = {
        'items': items,
    }
    return render(request, 'admin/items_list.html', context)


@login_required
def view_database(request):
    """View all database contents"""
    if request.user.role != 'ADMIN':
        messages.error(request, 'Access denied.')
        return redirect('user_dashboard')
    
    from kalolsavam.models import Team, Student, Event, Item, Result
    from django.contrib.auth import get_user_model
    
    User = get_user_model()
    
    context = {
        'users': User.objects.all(),
        'teams': Team.objects.all(),
        'students': Student.objects.select_related('team').all(),
        'events': Event.objects.all(),
        'items': Item.objects.select_related('event').all(),
        'results': Result.objects.select_related('student', 'item', 'item__event').all(),
        'counts': {
            'users': User.objects.count(),
            'teams': Team.objects.count(),
            'students': Student.objects.count(),
            'events': Event.objects.count(),
            'items': Item.objects.count(),
            'results': Result.objects.count(),
        }
    }
    return render(request, 'admin/view_database.html', context)

@login_required
def item_participants_view(request, item_id):
    """View and manage participants for a specific item"""
    if request.user.role != 'ADMIN':
        messages.error(request, 'Access denied.')
        return redirect('user_dashboard')
    
    from kalolsavam.models import Item
    from kalolsavam.services import ItemParticipantService
    
    try:
        item = Item.objects.select_related('event').get(id=item_id)
        participants = ItemParticipantService.get_item_participants(item_id)
        
        context = {
            'item': item,
            'participants': participants,
        }
        return render(request, 'admin/item_participants.html', context)
    except Item.DoesNotExist:
        messages.error(request, 'Item not found.')
        return redirect('items_list')


@login_required
def item_participants_add(request, item_id):
    """Add participants to a specific item"""
    if request.user.role != 'ADMIN':
        messages.error(request, 'Access denied.')
        return redirect('user_dashboard')
    
    from kalolsavam.models import Item, Student
    from kalolsavam.services import ItemParticipantService
    
    try:
        item = Item.objects.select_related('event').get(id=item_id)
        
        if request.method == 'POST':
            student_ids = request.POST.getlist('students')
            added_count = 0
            
            for student_id in student_ids:
                try:
                    participant, created = ItemParticipantService.add_participant_to_item(item_id, student_id)
                    if created:
                        added_count += 1
                except Student.DoesNotExist:
                    messages.warning(request, f'Student with ID {student_id} not found.')
                except Exception as e:
                    messages.error(request, f'Error adding participant: {str(e)}')
            
            if added_count > 0:
                messages.success(request, f'Added {added_count} participants to {item.name}.')
            
            return redirect('item_participants_view', item_id=item_id)
        
        # Get students not already participating in this item
        current_participants = ItemParticipantService.get_item_participants(item_id)
        current_student_ids = [p.student.id for p in current_participants]
        available_students = Student.objects.exclude(id__in=current_student_ids).order_by('name')
        
        context = {
            'item': item,
            'available_students': available_students,
        }
        return render(request, 'admin/item_participants_add.html', context)
    except Item.DoesNotExist:
        messages.error(request, 'Item not found.')
        return redirect('items_list')


@login_required
def item_participants_remove(request, item_id, student_id):
    """Remove a participant from an item"""
    if request.user.role != 'ADMIN':
        messages.error(request, 'Access denied.')
        return redirect('user_dashboard')
    
    from kalolsavam.services import ItemParticipantService
    
    if ItemParticipantService.remove_participant_from_item(item_id, student_id):
        messages.success(request, 'Participant removed successfully.')
    else:
        messages.warning(request, 'Participant not found.')
    
    return redirect('item_participants_view', item_id=item_id)


@login_required
def item_marks_entry(request, item_id):
    """Enter marks for all participants in an item with judge columns"""
    if request.user.role != 'ADMIN':
        messages.error(request, 'Access denied.')
        return redirect('user_dashboard')
    
    from kalolsavam.models import Item, JudgeMarks, Result
    from kalolsavam.services import ItemParticipantService, MarksEntryService
    
    try:
        item = Item.objects.select_related('event').get(id=item_id)
        participants = ItemParticipantService.get_item_participants(item_id)
        
        if request.method == 'POST':
            # Step 1: Process judge marks for all participants
            results_to_update = []
            
            for participant in participants:
                student_id = participant.student.id
                
                # Get or create result for this student-item combination
                result, created = Result.objects.get_or_create(
                    student=participant.student,
                    item=item,
                    defaults={'marks': 0, 'points': 0}
                )
                
                # Process marks for each judge
                judge_marks_list = []
                for judge_num in range(1, item.number_of_judges + 1):
                    marks_key = f'judge_{judge_num}_marks_{student_id}'
                    
                    if marks_key in request.POST and request.POST[marks_key]:
                        try:
                            marks = float(request.POST[marks_key])
                            
                            # Validate marks range (0 to item's max marks)
                            if marks < 0 or marks > float(item.max_points):
                                messages.error(request, f'Invalid marks for {participant.student.name}, Judge {judge_num}. Marks must be between 0 and {item.max_points}.')
                                continue
                            
                            judge_marks_list.append(marks)
                            
                            # Create or update judge marks
                            judge_mark, created = JudgeMarks.objects.update_or_create(
                                result=result,
                                judge_number=judge_num,
                                defaults={'marks_awarded': marks}
                            )
                        except ValueError:
                            messages.error(request, f'Invalid marks format for {participant.student.name}, Judge {judge_num}.')
                            continue
                
                # Calculate average and convert to 100 scale
                if judge_marks_list:
                    average_marks = sum(judge_marks_list) / len(judge_marks_list)
                    # Convert to 100 scale: (average / max_points) * 100
                    result.marks = (average_marks / float(item.max_points)) * 100
                
                # Add remarks if provided
                remarks_key = f'remarks_{student_id}'
                if remarks_key in request.POST:
                    result.remarks = request.POST[remarks_key]
                
                # Don't save yet - we need to calculate ranks first
                results_to_update.append(result)
            
            # Step 2: Calculate ranks based on marks (sorted descending)
            # Sort results by marks in descending order
            results_to_update.sort(key=lambda r: float(r.marks), reverse=True)
            
            current_rank = 1
            previous_marks = None
            
            for idx, result in enumerate(results_to_update, 1):
                # Handle ties - same marks get same rank
                if result.marks != previous_marks:
                    current_rank = idx
                
                result.rank = current_rank
                previous_marks = result.marks
            
            # Step 3: Save all results (this will trigger grade and points calculation with rank bonuses)
            for result in results_to_update:
                result.save()
            
            messages.success(request, f'Marks entered successfully with rank bonuses applied.')
            return redirect('item_results_view', item_id=item_id)
        
        # Get existing results and judge marks for display
        existing_results = MarksEntryService.get_item_results_with_positions(item_id)
        results_dict = {result.student.id: result for result in existing_results}
        
        # Get judge marks for each result
        judge_marks_dict = {}
        for result in existing_results:
            judge_marks = {}
            for jm in result.judge_marks.all():
                judge_marks[jm.judge_number] = jm.marks_awarded
            judge_marks_dict[result.student.id] = judge_marks
        
        context = {
            'item': item,
            'participants': participants,
            'results_dict': results_dict,
            'judge_marks_dict': judge_marks_dict,
            'judge_numbers': range(1, item.number_of_judges + 1),
        }
        return render(request, 'admin/item_marks_entry.html', context)
    except Item.DoesNotExist:
        messages.error(request, 'Item not found.')
        return redirect('items_list')


@login_required
def admin_leaderboard(request):
    """Admin leaderboard view with management options"""
    if request.user.role != 'ADMIN':
        messages.error(request, 'Access denied.')
        return redirect('user_dashboard')
    
    from kalolsavam.services import LeaderboardService, ScoreCalculator
    
    # Handle recalculation request
    if request.method == 'POST' and 'recalculate' in request.POST:
        try:
            result = ScoreCalculator.recalculate_all()
            messages.success(request, 
                f"Recalculated scores for {result['students_recalculated']} students "
                f"and {result['teams_recalculated']} teams."
            )
        except Exception as e:
            messages.error(request, f'Error recalculating scores: {str(e)}')
    
    # Get leaderboards
    student_leaderboard = LeaderboardService.get_student_leaderboard()
    team_leaderboard = LeaderboardService.get_team_leaderboard()
    
    context = {
        'student_leaderboard': student_leaderboard,
        'team_leaderboard': team_leaderboard,
    }
    return render(request, 'admin/leaderboard.html', context)



@login_required
def item_judge_marks_entry(request, item_id):
    """Enter or edit judge marks for all participants in an item"""
    if request.user.role != 'ADMIN':
        messages.error(request, 'Access denied.')
        return redirect('user_dashboard')
    
    from kalolsavam.models import Item, JudgeMarks
    from kalolsavam.services import ItemParticipantService, MarksEntryService
    
    try:
        item = Item.objects.select_related('event').get(id=item_id)
        participants = ItemParticipantService.get_item_participants(item_id)
        
        if request.method == 'POST':
            # Process judge marks for all participants
            for participant in participants:
                student_id = participant.student.id
                
                # Get or create result for this student-item combination
                from kalolsavam.models import Result
                result, created = Result.objects.get_or_create(
                    student=participant.student,
                    item=item,
                    defaults={'marks': 0, 'points': 0}
                )
                
                # Process marks for each judge
                for judge_num in range(1, item.number_of_judges + 1):
                    marks_key = f'judge_{judge_num}_marks_{student_id}'
                    
                    if marks_key in request.POST and request.POST[marks_key]:
                        try:
                            marks = float(request.POST[marks_key])
                            
                            # Validate marks range
                            if marks < 0 or marks > 100:
                                messages.error(request, f'Invalid marks for {participant.student.name}, Judge {judge_num}. Marks must be between 0 and 100.')
                                continue
                            
                            # Create or update judge marks
                            judge_mark, created = JudgeMarks.objects.update_or_create(
                                result=result,
                                judge_number=judge_num,
                                defaults={'marks_awarded': marks}
                            )
                        except ValueError:
                            messages.error(request, f'Invalid marks format for {participant.student.name}, Judge {judge_num}.')
                            continue
                
                # Add remarks if provided
                remarks_key = f'remarks_{student_id}'
                if remarks_key in request.POST:
                    result.remarks = request.POST[remarks_key]
                    result.save()
            
            messages.success(request, f'Judge marks entered successfully.')
            return redirect('item_results_view', item_id=item_id)
        
        # Get existing results and judge marks for display
        existing_results = MarksEntryService.get_item_results_with_positions(item_id)
        results_dict = {result.student.id: result for result in existing_results}
        
        # Get judge marks for each result
        judge_marks_dict = {}
        for result in existing_results:
            judge_marks = {}
            for jm in result.judge_marks.all():
                judge_marks[jm.judge_number] = jm.marks_awarded
            judge_marks_dict[result.student.id] = judge_marks
        
        context = {
            'item': item,
            'participants': participants,
            'results_dict': results_dict,
            'judge_marks_dict': judge_marks_dict,
            'judge_numbers': range(1, item.number_of_judges + 1),
        }
        return render(request, 'admin/item_judge_marks_entry.html', context)
    except Item.DoesNotExist:
        messages.error(request, 'Item not found.')
        return redirect('items_list')
