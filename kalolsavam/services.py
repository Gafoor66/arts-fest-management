"""
Service classes for business logic in the Kalolsavam management system.
"""

from django.db.models import Sum
from kalolsavam.models import Student, Team, Result, Item, ItemParticipant


class ScoreCalculator:
    """
    Service class for calculating and recalculating scores for students and teams.
    Handles automatic aggregation of points from results.
    """
    
    @staticmethod
    def recalculate_student_total(student_id):
        """
        Recalculate total points for a student from all their results.
        
        Args:
            student_id: The ID of the student to recalculate
            
        Returns:
            The new total points for the student
            
        Raises:
            Student.DoesNotExist: If the student with the given ID doesn't exist
        """
        student = Student.objects.get(id=student_id)
        
        # Sum all points from the student's results
        total = Result.objects.filter(student=student).aggregate(
            total=Sum('points')
        )['total'] or 0
        
        # Update the student's total_points field
        student.total_points = total
        student.save()
        
        return total

    @staticmethod
    def recalculate_team_total(team_id):
        """
        Recalculate total points for a team from all their members' points.
        
        Args:
            team_id: The ID of the team to recalculate
            
        Returns:
            The new total points for the team
            
        Raises:
            Team.DoesNotExist: If the team with the given ID doesn't exist
        """
        team = Team.objects.get(id=team_id)
        
        # Sum all points from team members
        total = Student.objects.filter(team=team).aggregate(
            total=Sum('total_points')
        )['total'] or 0
        
        # Update the team's total_points field
        team.total_points = total
        team.save()
        
        return total

    @staticmethod
    def recalculate_all():
        """
        Recalculate all student and team totals.
        Useful for data maintenance and ensuring consistency.
        
        Returns:
            A dictionary with counts of recalculated students and teams
        """
        student_count = 0
        team_count = 0
        
        # Recalculate all students
        for student in Student.objects.all():
            ScoreCalculator.recalculate_student_total(student.id)
            student_count += 1
        
        # Recalculate all teams
        for team in Team.objects.all():
            ScoreCalculator.recalculate_team_total(team.id)
            team_count += 1
        
        return {
            'students_recalculated': student_count,
            'teams_recalculated': team_count
        }

    @staticmethod
    def recalculate_all():
        """
        Recalculate all student and team totals.
        Useful for data maintenance and ensuring consistency.

        Returns:
            A dictionary with counts of recalculated students and teams
        """
        student_count = 0
        team_count = 0

        # Recalculate all students
        for student in Student.objects.all():
            ScoreCalculator.recalculate_student_total(student.id)
            student_count += 1

        # Recalculate all teams
        for team in Team.objects.all():
            ScoreCalculator.recalculate_team_total(team.id)
            team_count += 1

        return {
            'students_recalculated': student_count,
            'teams_recalculated': team_count
        }


class ItemParticipantService:
    """
    Service class for managing item participants.
    Handles adding/removing students from items and querying participation data.
    """
    
    @staticmethod
    def add_participant_to_item(item_id, student_id):
        """
        Add a student as participant to an item.
        
        Args:
            item_id: The ID of the item
            student_id: The ID of the student
            
        Returns:
            Tuple of (participant, created) where created is True if new participant was created
            
        Raises:
            Item.DoesNotExist: If the item doesn't exist
            Student.DoesNotExist: If the student doesn't exist
        """
        item = Item.objects.get(id=item_id)
        student = Student.objects.get(id=student_id)
        
        participant, created = ItemParticipant.objects.get_or_create(
            item=item, 
            student=student
        )
        
        return participant, created
    
    @staticmethod
    def remove_participant_from_item(item_id, student_id):
        """
        Remove a student from item participation.
        
        Args:
            item_id: The ID of the item
            student_id: The ID of the student
            
        Returns:
            True if participant was removed, False if participant didn't exist
        """
        try:
            participant = ItemParticipant.objects.get(
                item_id=item_id, 
                student_id=student_id
            )
            participant.delete()
            return True
        except ItemParticipant.DoesNotExist:
            return False
    
    @staticmethod
    def get_item_participants(item_id):
        """
        Get all participants for a specific item.
        
        Args:
            item_id: The ID of the item
            
        Returns:
            QuerySet of ItemParticipant objects with related student data
        """
        return ItemParticipant.objects.filter(
            item_id=item_id
        ).select_related('student').order_by('student__name')
    
    @staticmethod
    def get_student_items(student_id):
        """
        Get all items a student is participating in.
        
        Args:
            student_id: The ID of the student
            
        Returns:
            QuerySet of ItemParticipant objects with related item data
        """
        return ItemParticipant.objects.filter(
            student_id=student_id
        ).select_related('item', 'item__event').order_by('item__event__date', 'item__name')


class MarksEntryService:
    """
    Service class for entering marks and managing results.
    Handles batch marks entry with automatic rank calculation.
    """
    
    @staticmethod
    def enter_marks_for_item(item_id, marks_data):
        """
        Enter marks for all participants in an item.
        
        Args:
            item_id: The ID of the item
            marks_data: List of dicts with format:
                [{'student_id': 1, 'marks': 85.5, 'remarks': 'Good performance'}, ...]
                
        Returns:
            List of Result objects created/updated
            
        Raises:
            Item.DoesNotExist: If the item doesn't exist
            ValidationError: If marks are invalid
        """
        item = Item.objects.get(id=item_id)
        results = []
        
        # Sort by marks to assign ranks
        sorted_marks = sorted(marks_data, key=lambda x: x['marks'], reverse=True)
        
        current_rank = 1
        previous_marks = None
        
        for idx, mark_data in enumerate(sorted_marks, 1):
            marks = mark_data['marks']
            
            # Handle ties - same marks get same rank
            if marks != previous_marks:
                current_rank = idx
            
            # Create or update result
            result, created = Result.objects.update_or_create(
                student_id=mark_data['student_id'],
                item=item,
                defaults={
                    'marks': marks,
                    'rank': current_rank,
                    'remarks': mark_data.get('remarks', '')
                }
            )
            results.append(result)
            previous_marks = marks
        
        # Trigger recalculation for all affected students
        for result in results:
            ScoreCalculator.recalculate_student_total(result.student.id)
            if result.student.team:
                ScoreCalculator.recalculate_team_total(result.student.team.id)
        
        return results
    
    @staticmethod
    def get_item_results_with_positions(item_id):
        """
        Get all results for an item sorted by rank.
        
        Args:
            item_id: The ID of the item
            
        Returns:
            QuerySet of Result objects with related student data, ordered by rank
        """
        return Result.objects.filter(
            item_id=item_id
        ).select_related('student').order_by('rank', '-marks')


class TeamPointsService:
    """
    Service class for team points analysis and detailed breakdowns.
    """
    
    @staticmethod
    def get_team_detailed_breakdown(team_id):
        """
        Get detailed breakdown of team points by member.
        
        Args:
            team_id: The ID of the team
            
        Returns:
            Dictionary with team info, ranking, and member breakdown
            
        Raises:
            Team.DoesNotExist: If the team doesn't exist
        """
        team = Team.objects.get(id=team_id)
        members = Student.objects.filter(team=team).prefetch_related('results__item')
        
        breakdown = []
        for member in members:
            member_results = member.results.all()
            
            # Count items participated in
            items_participated = ItemParticipant.objects.filter(student=member).count()
            
            member_data = {
                'student': member,
                'total_points': member.total_points,
                'items_participated': items_participated,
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


class LeaderboardService:
    """
    Service class for generating leaderboards and rankings.
    """
    
    @staticmethod
    def get_student_leaderboard():
        """
        Get ranked list of students by total points.
        
        Returns:
            List of dicts with student, rank, and points information
        """
        students = Student.objects.all().order_by('-total_points', 'name')
        return LeaderboardService._assign_ranks(students, 'total_points')
    
    @staticmethod
    def get_team_leaderboard():
        """
        Get ranked list of teams by total points.
        
        Returns:
            List of dicts with team, rank, and points information
        """
        teams = Team.objects.all().order_by('-total_points', 'name')
        return LeaderboardService._assign_ranks(teams, 'total_points')
    
    @staticmethod
    def _assign_ranks(queryset, points_field):
        """
        Assign ranks handling ties.
        
        Args:
            queryset: QuerySet of objects to rank
            points_field: Field name containing points
            
        Returns:
            List of dicts with object, rank, and points
        """
        ranked = []
        current_rank = 1
        previous_points = None
        
        for idx, obj in enumerate(queryset, 1):
            points = getattr(obj, points_field)
            
            # Handle ties - same points get same rank
            if points != previous_points:
                current_rank = idx
                
            ranked.append({
                'object': obj,
                'rank': current_rank,
                'points': points
            })
            previous_points = points
        
        return ranked