from django.test import TestCase
from django.contrib.auth import get_user_model
from kalolsavam.models import Student, Team, Event, Item

User = get_user_model()


class UserModelTestCase(TestCase):
    """Test cases for the custom User model."""
    
    def setUp(self):
        """Set up test data."""
        self.student = Student.objects.create(
            name="Test Student",
            email="student@example.com"
        )
    
    def test_create_user_with_default_role(self):
        """Test creating a user with default USER role."""
        user = User.objects.create_user(
            username='testuser',
            password='testpass123',
            email='test@example.com'
        )
        self.assertEqual(user.role, 'USER')
        self.assertTrue(user.is_regular_user())
        self.assertFalse(user.is_admin())
    
    def test_create_user_with_admin_role(self):
        """Test creating a user with ADMIN role."""
        user = User.objects.create_user(
            username='adminuser',
            password='adminpass123',
            email='admin@example.com',
            role='ADMIN'
        )
        self.assertEqual(user.role, 'ADMIN')
        self.assertTrue(user.is_admin())
        self.assertFalse(user.is_regular_user())
    
    def test_user_role_choices(self):
        """Test that role field has correct choices."""
        user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        # Check that role choices are defined
        role_choices = dict(User.ROLE_CHOICES)
        self.assertIn('USER', role_choices)
        self.assertIn('ADMIN', role_choices)
        self.assertEqual(role_choices['USER'], 'User')
        self.assertEqual(role_choices['ADMIN'], 'Administrator')
    
    def test_user_student_relationship(self):
        """Test OneToOne relationship between User and Student."""
        user = User.objects.create_user(
            username='studentuser',
            password='testpass123',
            student=self.student
        )
        self.assertEqual(user.student, self.student)
        self.assertEqual(self.student.user_account, user)
    
    def test_user_without_student(self):
        """Test that user can exist without a student record."""
        user = User.objects.create_user(
            username='notstudent',
            password='testpass123'
        )
        self.assertIsNone(user.student)
    
    def test_user_str_representation(self):
        """Test string representation of User."""
        user = User.objects.create_user(
            username='testuser',
            password='testpass123',
            role='ADMIN'
        )
        expected = "testuser (Administrator)"
        self.assertEqual(str(user), expected)
    
    def test_user_get_role_display(self):
        """Test get_role_display method."""
        user = User.objects.create_user(
            username='testuser',
            password='testpass123',
            role='USER'
        )
        self.assertEqual(user.get_role_display(), 'User')
        
        admin = User.objects.create_user(
            username='adminuser',
            password='adminpass123',
            role='ADMIN'
        )
        self.assertEqual(admin.get_role_display(), 'Administrator')
    
    def test_user_inherits_from_abstract_user(self):
        """Test that User model has AbstractUser fields."""
        user = User.objects.create_user(
            username='testuser',
            password='testpass123',
            first_name='Test',
            last_name='User',
            email='test@example.com'
        )
        # Check AbstractUser fields exist
        self.assertEqual(user.username, 'testuser')
        self.assertEqual(user.first_name, 'Test')
        self.assertEqual(user.last_name, 'User')
        self.assertEqual(user.email, 'test@example.com')
        self.assertTrue(user.check_password('testpass123'))
    
    def test_student_deletion_sets_user_student_to_null(self):
        """Test that deleting a student sets user.student to NULL (SET_NULL)."""
        user = User.objects.create_user(
            username='studentuser',
            password='testpass123',
            student=self.student
        )
        student_id = self.student.id
        self.student.delete()
        
        # Refresh user from database
        user.refresh_from_db()
        self.assertIsNone(user.student)
    
    def test_multiple_users_can_have_no_student(self):
        """Test that multiple users can exist without student records."""
        user1 = User.objects.create_user(username='user1', password='pass1')
        user2 = User.objects.create_user(username='user2', password='pass2')
        
        self.assertIsNone(user1.student)
        self.assertIsNone(user2.student)
    
    def test_role_field_max_length(self):
        """Test that role field has correct max_length."""
        user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        max_length = user._meta.get_field('role').max_length
        self.assertEqual(max_length, 10)



class TeamModelTestCase(TestCase):
    """Test cases for the Team model."""
    
    def test_create_team_with_default_values(self):
        """Test creating a team with default total_points."""
        team = Team.objects.create(name="Red Team")
        self.assertEqual(team.name, "Red Team")
        self.assertEqual(team.total_points, 0)
        self.assertIsNotNone(team.created_at)
        self.assertIsNotNone(team.updated_at)
    
    def test_create_team_with_custom_points(self):
        """Test creating a team with custom total_points."""
        from decimal import Decimal
        team = Team.objects.create(
            name="Blue Team",
            total_points=Decimal('150.50')
        )
        self.assertEqual(team.name, "Blue Team")
        self.assertEqual(team.total_points, Decimal('150.50'))
    
    def test_team_name_unique_constraint(self):
        """Test that team names must be unique."""
        from django.db import IntegrityError
        Team.objects.create(name="Unique Team")
        
        with self.assertRaises(IntegrityError):
            Team.objects.create(name="Unique Team")
    
    def test_team_str_representation(self):
        """Test string representation of Team."""
        from decimal import Decimal
        team = Team.objects.create(
            name="Green Team",
            total_points=Decimal('75.25')
        )
        expected = "Green Team (75.25 points)"
        self.assertEqual(str(team), expected)
    
    def test_team_str_with_zero_points(self):
        """Test string representation with zero points."""
        team = Team.objects.create(name="Yellow Team")
        expected = "Yellow Team (0 points)"
        self.assertEqual(str(team), expected)
    
    def test_team_timestamps_auto_update(self):
        """Test that updated_at changes when team is modified."""
        import time
        from decimal import Decimal
        
        team = Team.objects.create(name="Purple Team")
        original_updated_at = team.updated_at
        
        # Wait a small amount to ensure timestamp difference
        time.sleep(0.01)
        
        # Update the team
        team.total_points = Decimal('100.00')
        team.save()
        
        # Refresh from database
        team.refresh_from_db()
        self.assertGreater(team.updated_at, original_updated_at)
    
    def test_team_created_at_immutable(self):
        """Test that created_at doesn't change on update."""
        from decimal import Decimal
        
        team = Team.objects.create(name="Orange Team")
        original_created_at = team.created_at
        
        # Update the team
        team.total_points = Decimal('50.00')
        team.save()
        
        # Refresh from database
        team.refresh_from_db()
        self.assertEqual(team.created_at, original_created_at)
    
    def test_team_total_points_decimal_precision(self):
        """Test that total_points maintains decimal precision."""
        from decimal import Decimal
        
        team = Team.objects.create(
            name="Precision Team",
            total_points=Decimal('123.45')
        )
        team.refresh_from_db()
        self.assertEqual(team.total_points, Decimal('123.45'))
    
    def test_team_ordering(self):
        """Test that teams are ordered by total_points descending, then name."""
        from decimal import Decimal
        
        team1 = Team.objects.create(name="Alpha Team", total_points=Decimal('100.00'))
        team2 = Team.objects.create(name="Beta Team", total_points=Decimal('200.00'))
        team3 = Team.objects.create(name="Gamma Team", total_points=Decimal('200.00'))
        team4 = Team.objects.create(name="Delta Team", total_points=Decimal('50.00'))
        
        teams = list(Team.objects.all())
        
        # Should be ordered by points descending, then name ascending
        # Beta (200), Gamma (200), Alpha (100), Delta (50)
        self.assertEqual(teams[0], team2)  # Beta Team - 200 points
        self.assertEqual(teams[1], team3)  # Gamma Team - 200 points
        self.assertEqual(teams[2], team1)  # Alpha Team - 100 points
        self.assertEqual(teams[3], team4)  # Delta Team - 50 points
    
    def test_team_verbose_names(self):
        """Test that verbose names are set correctly."""
        team = Team.objects.create(name="Test Team")
        self.assertEqual(team._meta.verbose_name, 'Team')
        self.assertEqual(team._meta.verbose_name_plural, 'Teams')
    
    def test_team_name_max_length(self):
        """Test that team name has correct max_length."""
        team = Team.objects.create(name="Test Team")
        max_length = team._meta.get_field('name').max_length
        self.assertEqual(max_length, 200)
    
    def test_team_total_points_field_attributes(self):
        """Test total_points field attributes."""
        team = Team.objects.create(name="Test Team")
        field = team._meta.get_field('total_points')
        self.assertEqual(field.max_digits, 10)
        self.assertEqual(field.decimal_places, 2)



class StudentModelTestCase(TestCase):
    """Test cases for the Student model."""
    
    def setUp(self):
        """Set up test data."""
        self.team = Team.objects.create(name="Test Team")
    
    def test_create_student_with_required_fields(self):
        """Test creating a student with only required fields."""
        student = Student.objects.create(
            name="John Doe",
            email="john@example.com"
        )
        self.assertEqual(student.name, "John Doe")
        self.assertEqual(student.email, "john@example.com")
        self.assertEqual(student.phone, "")
        self.assertIsNone(student.team)
        self.assertEqual(student.total_points, 0)
        self.assertIsNotNone(student.created_at)
        self.assertIsNotNone(student.updated_at)
    
    def test_create_student_with_all_fields(self):
        """Test creating a student with all fields."""
        from decimal import Decimal
        student = Student.objects.create(
            name="Jane Smith",
            email="jane@example.com",
            phone="1234567890",
            team=self.team,
            total_points=Decimal('85.50')
        )
        self.assertEqual(student.name, "Jane Smith")
        self.assertEqual(student.email, "jane@example.com")
        self.assertEqual(student.phone, "1234567890")
        self.assertEqual(student.team, self.team)
        self.assertEqual(student.total_points, Decimal('85.50'))
    
    def test_student_email_unique_constraint(self):
        """Test that student emails must be unique."""
        from django.db import IntegrityError
        Student.objects.create(
            name="Student One",
            email="unique@example.com"
        )
        
        with self.assertRaises(IntegrityError):
            Student.objects.create(
                name="Student Two",
                email="unique@example.com"
            )
    
    def test_student_team_relationship(self):
        """Test ForeignKey relationship between Student and Team."""
        student = Student.objects.create(
            name="Team Member",
            email="member@example.com",
            team=self.team
        )
        self.assertEqual(student.team, self.team)
        self.assertIn(student, self.team.members.all())
    
    def test_student_without_team(self):
        """Test that student can exist without a team."""
        student = Student.objects.create(
            name="Solo Student",
            email="solo@example.com"
        )
        self.assertIsNone(student.team)
    
    def test_team_deletion_sets_student_team_to_null(self):
        """Test that deleting a team sets student.team to NULL (SET_NULL)."""
        student = Student.objects.create(
            name="Team Member",
            email="member@example.com",
            team=self.team
        )
        team_id = self.team.id
        self.team.delete()
        
        # Refresh student from database
        student.refresh_from_db()
        self.assertIsNone(student.team)
    
    def test_student_str_representation(self):
        """Test string representation of Student."""
        from decimal import Decimal
        student = Student.objects.create(
            name="Alice Johnson",
            email="alice@example.com",
            total_points=Decimal('92.75')
        )
        expected = "Alice Johnson (92.75 points)"
        self.assertEqual(str(student), expected)
    
    def test_student_str_with_zero_points(self):
        """Test string representation with zero points."""
        student = Student.objects.create(
            name="Bob Wilson",
            email="bob@example.com"
        )
        expected = "Bob Wilson (0 points)"
        self.assertEqual(str(student), expected)
    
    def test_student_timestamps_auto_update(self):
        """Test that updated_at changes when student is modified."""
        import time
        from decimal import Decimal
        
        student = Student.objects.create(
            name="Update Test",
            email="update@example.com"
        )
        original_updated_at = student.updated_at
        
        # Wait a small amount to ensure timestamp difference
        time.sleep(0.01)
        
        # Update the student
        student.total_points = Decimal('50.00')
        student.save()
        
        # Refresh from database
        student.refresh_from_db()
        self.assertGreater(student.updated_at, original_updated_at)
    
    def test_student_created_at_immutable(self):
        """Test that created_at doesn't change on update."""
        from decimal import Decimal
        
        student = Student.objects.create(
            name="Immutable Test",
            email="immutable@example.com"
        )
        original_created_at = student.created_at
        
        # Update the student
        student.total_points = Decimal('75.00')
        student.save()
        
        # Refresh from database
        student.refresh_from_db()
        self.assertEqual(student.created_at, original_created_at)
    
    def test_student_total_points_decimal_precision(self):
        """Test that total_points maintains decimal precision."""
        from decimal import Decimal
        
        student = Student.objects.create(
            name="Precision Test",
            email="precision@example.com",
            total_points=Decimal('123.45')
        )
        student.refresh_from_db()
        self.assertEqual(student.total_points, Decimal('123.45'))
    
    def test_student_ordering(self):
        """Test that students are ordered by total_points descending, then name."""
        from decimal import Decimal
        
        student1 = Student.objects.create(
            name="Alice",
            email="alice@test.com",
            total_points=Decimal('100.00')
        )
        student2 = Student.objects.create(
            name="Bob",
            email="bob@test.com",
            total_points=Decimal('200.00')
        )
        student3 = Student.objects.create(
            name="Charlie",
            email="charlie@test.com",
            total_points=Decimal('200.00')
        )
        student4 = Student.objects.create(
            name="David",
            email="david@test.com",
            total_points=Decimal('50.00')
        )
        
        students = list(Student.objects.all())
        
        # Should be ordered by points descending, then name ascending
        # Bob (200), Charlie (200), Alice (100), David (50)
        self.assertEqual(students[0], student2)  # Bob - 200 points
        self.assertEqual(students[1], student3)  # Charlie - 200 points
        self.assertEqual(students[2], student1)  # Alice - 100 points
        self.assertEqual(students[3], student4)  # David - 50 points
    
    def test_student_verbose_names(self):
        """Test that verbose names are set correctly."""
        student = Student.objects.create(
            name="Test Student",
            email="test@example.com"
        )
        self.assertEqual(student._meta.verbose_name, 'Student')
        self.assertEqual(student._meta.verbose_name_plural, 'Students')
    
    def test_student_field_max_lengths(self):
        """Test that fields have correct max_length."""
        student = Student.objects.create(
            name="Test Student",
            email="test@example.com"
        )
        name_field = student._meta.get_field('name')
        phone_field = student._meta.get_field('phone')
        
        self.assertEqual(name_field.max_length, 200)
        self.assertEqual(phone_field.max_length, 20)
    
    def test_student_total_points_field_attributes(self):
        """Test total_points field attributes."""
        student = Student.objects.create(
            name="Test Student",
            email="test@example.com"
        )
        field = student._meta.get_field('total_points')
        self.assertEqual(field.max_digits, 10)
        self.assertEqual(field.decimal_places, 2)
    
    def test_student_phone_optional(self):
        """Test that phone field is optional (blank=True)."""
        student = Student.objects.create(
            name="No Phone",
            email="nophone@example.com"
        )
        self.assertEqual(student.phone, "")
        
        # Verify field is marked as blank
        phone_field = student._meta.get_field('phone')
        self.assertTrue(phone_field.blank)
    
    def test_multiple_students_same_team(self):
        """Test that multiple students can belong to the same team."""
        student1 = Student.objects.create(
            name="Student 1",
            email="student1@example.com",
            team=self.team
        )
        student2 = Student.objects.create(
            name="Student 2",
            email="student2@example.com",
            team=self.team
        )
        
        self.assertEqual(student1.team, self.team)
        self.assertEqual(student2.team, self.team)
        self.assertEqual(self.team.members.count(), 2)
        self.assertIn(student1, self.team.members.all())
        self.assertIn(student2, self.team.members.all())
    
    def test_student_team_reassignment(self):
        """Test that student can be reassigned to a different team."""
        team2 = Team.objects.create(name="Team 2")
        
        student = Student.objects.create(
            name="Transferring Student",
            email="transfer@example.com",
            team=self.team
        )
        
        # Verify initial team
        self.assertEqual(student.team, self.team)
        self.assertIn(student, self.team.members.all())
        
        # Reassign to new team
        student.team = team2
        student.save()
        student.refresh_from_db()
        
        # Verify new team
        self.assertEqual(student.team, team2)
        self.assertIn(student, team2.members.all())
        self.assertNotIn(student, self.team.members.all())



class EventModelTestCase(TestCase):
    """Test cases for the Event model."""
    
    def test_create_event_with_required_fields(self):
        """Test creating an event with required fields."""
        from datetime import date
        event = Event.objects.create(
            name="Annual Kalolsavam 2024",
            date=date(2024, 3, 15),
            place="Main Auditorium"
        )
        self.assertEqual(event.name, "Annual Kalolsavam 2024")
        self.assertEqual(event.date, date(2024, 3, 15))
        self.assertEqual(event.place, "Main Auditorium")
        self.assertEqual(event.description, "")
        self.assertIsNotNone(event.created_at)
        self.assertIsNotNone(event.updated_at)
    
    def test_create_event_with_all_fields(self):
        """Test creating an event with all fields including description."""
        from datetime import date
        event = Event.objects.create(
            name="Cultural Festival",
            date=date(2024, 4, 20),
            place="City Hall",
            description="A grand cultural festival celebrating arts and culture"
        )
        self.assertEqual(event.name, "Cultural Festival")
        self.assertEqual(event.date, date(2024, 4, 20))
        self.assertEqual(event.place, "City Hall")
        self.assertEqual(event.description, "A grand cultural festival celebrating arts and culture")
    
    def test_event_str_representation(self):
        """Test string representation of Event."""
        from datetime import date
        event = Event.objects.create(
            name="Spring Festival",
            date=date(2024, 5, 10),
            place="Park"
        )
        expected = "Spring Festival (2024-05-10)"
        self.assertEqual(str(event), expected)
    
    def test_event_timestamps_auto_update(self):
        """Test that updated_at changes when event is modified."""
        import time
        from datetime import date
        
        event = Event.objects.create(
            name="Update Test Event",
            date=date(2024, 6, 1),
            place="Venue A"
        )
        original_updated_at = event.updated_at
        
        # Wait a small amount to ensure timestamp difference
        time.sleep(0.01)
        
        # Update the event
        event.place = "Venue B"
        event.save()
        
        # Refresh from database
        event.refresh_from_db()
        self.assertGreater(event.updated_at, original_updated_at)
    
    def test_event_created_at_immutable(self):
        """Test that created_at doesn't change on update."""
        from datetime import date
        
        event = Event.objects.create(
            name="Immutable Test Event",
            date=date(2024, 7, 1),
            place="Venue C"
        )
        original_created_at = event.created_at
        
        # Update the event
        event.description = "Updated description"
        event.save()
        
        # Refresh from database
        event.refresh_from_db()
        self.assertEqual(event.created_at, original_created_at)
    
    def test_event_ordering(self):
        """Test that events are ordered by date descending, then name."""
        from datetime import date
        
        event1 = Event.objects.create(
            name="Alpha Event",
            date=date(2024, 3, 15),
            place="Place A"
        )
        event2 = Event.objects.create(
            name="Beta Event",
            date=date(2024, 5, 20),
            place="Place B"
        )
        event3 = Event.objects.create(
            name="Gamma Event",
            date=date(2024, 5, 20),
            place="Place C"
        )
        event4 = Event.objects.create(
            name="Delta Event",
            date=date(2024, 2, 10),
            place="Place D"
        )
        
        events = list(Event.objects.all())
        
        # Should be ordered by date descending, then name ascending
        # Beta (May 20), Gamma (May 20), Alpha (Mar 15), Delta (Feb 10)
        self.assertEqual(events[0], event2)  # Beta Event - May 20
        self.assertEqual(events[1], event3)  # Gamma Event - May 20
        self.assertEqual(events[2], event1)  # Alpha Event - Mar 15
        self.assertEqual(events[3], event4)  # Delta Event - Feb 10
    
    def test_event_verbose_names(self):
        """Test that verbose names are set correctly."""
        from datetime import date
        event = Event.objects.create(
            name="Test Event",
            date=date(2024, 1, 1),
            place="Test Place"
        )
        self.assertEqual(event._meta.verbose_name, 'Event')
        self.assertEqual(event._meta.verbose_name_plural, 'Events')
    
    def test_event_field_max_lengths(self):
        """Test that fields have correct max_length."""
        from datetime import date
        event = Event.objects.create(
            name="Test Event",
            date=date(2024, 1, 1),
            place="Test Place"
        )
        name_field = event._meta.get_field('name')
        place_field = event._meta.get_field('place')
        
        self.assertEqual(name_field.max_length, 200)
        self.assertEqual(place_field.max_length, 200)
    
    def test_event_description_optional(self):
        """Test that description field is optional (blank=True)."""
        from datetime import date
        event = Event.objects.create(
            name="No Description Event",
            date=date(2024, 1, 1),
            place="Test Place"
        )
        self.assertEqual(event.description, "")
        
        # Verify field is marked as blank
        description_field = event._meta.get_field('description')
        self.assertTrue(description_field.blank)


class ItemModelTestCase(TestCase):
    """Test cases for the Item model."""
    
    def setUp(self):
        """Set up test data."""
        from datetime import date
        self.event = Event.objects.create(
            name="Test Event",
            date=date(2024, 3, 15),
            place="Test Venue"
        )
    
    def test_create_item_with_required_fields(self):
        """Test creating an item with required fields."""
        from decimal import Decimal
        item = Item.objects.create(
            event=self.event,
            name="Classical Dance",
            max_points=Decimal('100.00')
        )
        self.assertEqual(item.event, self.event)
        self.assertEqual(item.name, "Classical Dance")
        self.assertEqual(item.description, "")
        self.assertEqual(item.max_points, Decimal('100.00'))
        self.assertIsNotNone(item.created_at)
        self.assertIsNotNone(item.updated_at)
    
    def test_create_item_with_all_fields(self):
        """Test creating an item with all fields including description."""
        from decimal import Decimal
        item = Item.objects.create(
            event=self.event,
            name="Group Song",
            description="A group singing competition with 5-10 participants",
            max_points=Decimal('150.00')
        )
        self.assertEqual(item.event, self.event)
        self.assertEqual(item.name, "Group Song")
        self.assertEqual(item.description, "A group singing competition with 5-10 participants")
        self.assertEqual(item.max_points, Decimal('150.00'))
    
    def test_item_event_relationship(self):
        """Test ForeignKey relationship between Item and Event."""
        from decimal import Decimal
        item = Item.objects.create(
            event=self.event,
            name="Drama",
            max_points=Decimal('200.00')
        )
        self.assertEqual(item.event, self.event)
        self.assertIn(item, self.event.items.all())
    
    def test_multiple_items_same_event(self):
        """Test that multiple items can belong to the same event."""
        from decimal import Decimal
        item1 = Item.objects.create(
            event=self.event,
            name="Item 1",
            max_points=Decimal('100.00')
        )
        item2 = Item.objects.create(
            event=self.event,
            name="Item 2",
            max_points=Decimal('150.00')
        )
        
        self.assertEqual(item1.event, self.event)
        self.assertEqual(item2.event, self.event)
        self.assertEqual(self.event.items.count(), 2)
        self.assertIn(item1, self.event.items.all())
        self.assertIn(item2, self.event.items.all())
    
    def test_event_deletion_cascades_to_items(self):
        """Test that deleting an event cascades to delete all associated items (CASCADE)."""
        from decimal import Decimal
        item1 = Item.objects.create(
            event=self.event,
            name="Item 1",
            max_points=Decimal('100.00')
        )
        item2 = Item.objects.create(
            event=self.event,
            name="Item 2",
            max_points=Decimal('150.00')
        )
        
        item1_id = item1.id
        item2_id = item2.id
        
        # Delete the event
        self.event.delete()
        
        # Verify items are also deleted
        self.assertFalse(Item.objects.filter(id=item1_id).exists())
        self.assertFalse(Item.objects.filter(id=item2_id).exists())
        self.assertEqual(Item.objects.count(), 0)
    
    def test_item_str_representation(self):
        """Test string representation of Item."""
        from decimal import Decimal
        item = Item.objects.create(
            event=self.event,
            name="Poetry Recitation",
            max_points=Decimal('80.00')
        )
        expected = f"Poetry Recitation ({self.event.name})"
        self.assertEqual(str(item), expected)
    
    def test_item_timestamps_auto_update(self):
        """Test that updated_at changes when item is modified."""
        import time
        from decimal import Decimal
        
        item = Item.objects.create(
            event=self.event,
            name="Update Test Item",
            max_points=Decimal('100.00')
        )
        original_updated_at = item.updated_at
        
        # Wait a small amount to ensure timestamp difference
        time.sleep(0.01)
        
        # Update the item
        item.max_points = Decimal('120.00')
        item.save()
        
        # Refresh from database
        item.refresh_from_db()
        self.assertGreater(item.updated_at, original_updated_at)
    
    def test_item_created_at_immutable(self):
        """Test that created_at doesn't change on update."""
        from decimal import Decimal
        
        item = Item.objects.create(
            event=self.event,
            name="Immutable Test Item",
            max_points=Decimal('100.00')
        )
        original_created_at = item.created_at
        
        # Update the item
        item.description = "Updated description"
        item.save()
        
        # Refresh from database
        item.refresh_from_db()
        self.assertEqual(item.created_at, original_created_at)
    
    def test_item_max_points_decimal_precision(self):
        """Test that max_points maintains decimal precision."""
        from decimal import Decimal
        
        item = Item.objects.create(
            event=self.event,
            name="Precision Test Item",
            max_points=Decimal('123.45')
        )
        item.refresh_from_db()
        self.assertEqual(item.max_points, Decimal('123.45'))
    
    def test_item_ordering(self):
        """Test that items are ordered by event, then name."""
        from datetime import date
        from decimal import Decimal
        
        # Create event2 with an earlier date so self.event comes first in ordering
        event2 = Event.objects.create(
            name="Event 2",
            date=date(2024, 2, 10),  # Earlier date than self.event (2024-03-15)
            place="Venue 2"
        )
        
        item1 = Item.objects.create(
            event=self.event,
            name="Zulu Dance",
            max_points=Decimal('100.00')
        )
        item2 = Item.objects.create(
            event=self.event,
            name="Alpha Song",
            max_points=Decimal('100.00')
        )
        item3 = Item.objects.create(
            event=event2,
            name="Beta Drama",
            max_points=Decimal('100.00')
        )
        
        items = list(Item.objects.all())
        
        # Should be ordered by event (self.event comes first due to later date), then name
        # Items from self.event (Alpha Song, Zulu Dance), then items from event2 (Beta Drama)
        self.assertEqual(items[0], item2)  # Alpha Song from self.event
        self.assertEqual(items[1], item1)  # Zulu Dance from self.event
        self.assertEqual(items[2], item3)  # Beta Drama from event2
    
    def test_item_verbose_names(self):
        """Test that verbose names are set correctly."""
        from decimal import Decimal
        item = Item.objects.create(
            event=self.event,
            name="Test Item",
            max_points=Decimal('100.00')
        )
        self.assertEqual(item._meta.verbose_name, 'Item')
        self.assertEqual(item._meta.verbose_name_plural, 'Items')
    
    def test_item_field_max_lengths(self):
        """Test that fields have correct max_length."""
        from decimal import Decimal
        item = Item.objects.create(
            event=self.event,
            name="Test Item",
            max_points=Decimal('100.00')
        )
        name_field = item._meta.get_field('name')
        self.assertEqual(name_field.max_length, 200)
    
    def test_item_max_points_field_attributes(self):
        """Test max_points field attributes."""
        from decimal import Decimal
        item = Item.objects.create(
            event=self.event,
            name="Test Item",
            max_points=Decimal('100.00')
        )
        field = item._meta.get_field('max_points')
        self.assertEqual(field.max_digits, 10)
        self.assertEqual(field.decimal_places, 2)
    
    def test_item_description_optional(self):
        """Test that description field is optional (blank=True)."""
        from decimal import Decimal
        item = Item.objects.create(
            event=self.event,
            name="No Description Item",
            max_points=Decimal('100.00')
        )
        self.assertEqual(item.description, "")
        
        # Verify field is marked as blank
        description_field = item._meta.get_field('description')
        self.assertTrue(description_field.blank)
    
    def test_item_event_cascade_with_multiple_events(self):
        """Test cascade delete works correctly with multiple events."""
        from datetime import date
        from decimal import Decimal
        
        event2 = Event.objects.create(
            name="Event 2",
            date=date(2024, 4, 20),
            place="Venue 2"
        )
        
        item1 = Item.objects.create(
            event=self.event,
            name="Item 1",
            max_points=Decimal('100.00')
        )
        item2 = Item.objects.create(
            event=event2,
            name="Item 2",
            max_points=Decimal('150.00')
        )
        
        # Delete first event
        self.event.delete()
        
        # Verify only item1 is deleted, item2 remains
        self.assertFalse(Item.objects.filter(id=item1.id).exists())
        self.assertTrue(Item.objects.filter(id=item2.id).exists())
        self.assertEqual(Item.objects.count(), 1)



class ResultModelTestCase(TestCase):
    """Test cases for the Result model."""
    
    def setUp(self):
        """Set up test data."""
        from datetime import date
        from decimal import Decimal
        
        # Create team
        self.team = Team.objects.create(name="Test Team")
        
        # Create student
        self.student = Student.objects.create(
            name="Test Student",
            email="student@example.com",
            team=self.team
        )
        
        # Create event
        self.event = Event.objects.create(
            name="Test Event",
            date=date(2024, 3, 15),
            place="Test Venue"
        )
        
        # Create item
        self.item = Item.objects.create(
            event=self.event,
            name="Classical Dance",
            max_points=Decimal('100.00')
        )
    
    def test_create_result_with_required_fields(self):
        """Test creating a result with required fields."""
        from kalolsavam.models import Result
        
        result = Result.objects.create(
            student=self.student,
            item=self.item
        )
        self.assertEqual(result.student, self.student)
        self.assertEqual(result.item, self.item)
        self.assertEqual(result.points, 0)
        self.assertIsNone(result.rank)
        self.assertEqual(result.remarks, "")
        self.assertIsNotNone(result.created_at)
        self.assertIsNotNone(result.updated_at)
    
    def test_create_result_with_all_fields(self):
        """Test creating a result with all fields."""
        from decimal import Decimal
        from kalolsavam.models import Result
        
        result = Result.objects.create(
            student=self.student,
            item=self.item,
            points=Decimal('85.50'),
            rank=1,
            remarks="Excellent performance"
        )
        self.assertEqual(result.student, self.student)
        self.assertEqual(result.item, self.item)
        self.assertEqual(result.points, Decimal('85.50'))
        self.assertEqual(result.rank, 1)
        self.assertEqual(result.remarks, "Excellent performance")
    
    def test_result_student_relationship(self):
        """Test ForeignKey relationship between Result and Student."""
        from kalolsavam.models import Result
        
        result = Result.objects.create(
            student=self.student,
            item=self.item
        )
        self.assertEqual(result.student, self.student)
        self.assertIn(result, self.student.results.all())
    
    def test_result_item_relationship(self):
        """Test ForeignKey relationship between Result and Item."""
        from kalolsavam.models import Result
        
        result = Result.objects.create(
            student=self.student,
            item=self.item
        )
        self.assertEqual(result.item, self.item)
        self.assertIn(result, self.item.results.all())
    
    def test_result_unique_together_constraint(self):
        """Test that (student, item) combination must be unique."""
        from django.db import IntegrityError
        from kalolsavam.models import Result
        
        # Create first result
        Result.objects.create(
            student=self.student,
            item=self.item
        )
        
        # Try to create duplicate result for same student and item
        with self.assertRaises(IntegrityError):
            Result.objects.create(
                student=self.student,
                item=self.item
            )
    
    def test_result_allows_different_students_same_item(self):
        """Test that different students can have results for the same item."""
        from kalolsavam.models import Result
        
        student2 = Student.objects.create(
            name="Student 2",
            email="student2@example.com"
        )
        
        result1 = Result.objects.create(
            student=self.student,
            item=self.item
        )
        result2 = Result.objects.create(
            student=student2,
            item=self.item
        )
        
        self.assertEqual(result1.item, self.item)
        self.assertEqual(result2.item, self.item)
        self.assertNotEqual(result1.student, result2.student)
    
    def test_result_allows_same_student_different_items(self):
        """Test that same student can have results for different items."""
        from decimal import Decimal
        from kalolsavam.models import Result
        
        item2 = Item.objects.create(
            event=self.event,
            name="Group Song",
            max_points=Decimal('150.00')
        )
        
        result1 = Result.objects.create(
            student=self.student,
            item=self.item
        )
        result2 = Result.objects.create(
            student=self.student,
            item=item2
        )
        
        self.assertEqual(result1.student, self.student)
        self.assertEqual(result2.student, self.student)
        self.assertNotEqual(result1.item, result2.item)
    
    def test_result_non_negative_points_validation(self):
        """Test that negative points are rejected by validation."""
        from decimal import Decimal
        from django.core.exceptions import ValidationError
        from kalolsavam.models import Result
        
        result = Result(
            student=self.student,
            item=self.item,
            points=Decimal('-10.00')
        )
        
        # Should raise ValidationError when saving
        with self.assertRaises(ValidationError) as context:
            result.save()
        
        self.assertIn('points', context.exception.message_dict)
        self.assertIn('cannot be negative', str(context.exception))
    
    def test_result_zero_points_allowed(self):
        """Test that zero points are allowed."""
        from decimal import Decimal
        from kalolsavam.models import Result
        
        result = Result.objects.create(
            student=self.student,
            item=self.item,
            points=Decimal('0.00')
        )
        self.assertEqual(result.points, Decimal('0.00'))
    
    def test_result_positive_points_allowed(self):
        """Test that positive points are allowed."""
        from decimal import Decimal
        from kalolsavam.models import Result
        
        result = Result.objects.create(
            student=self.student,
            item=self.item,
            points=Decimal('95.75')
        )
        self.assertEqual(result.points, Decimal('95.75'))
    
    def test_student_deletion_cascades_to_results(self):
        """Test that deleting a student cascades to delete all associated results (CASCADE)."""
        from kalolsavam.models import Result
        
        result1 = Result.objects.create(
            student=self.student,
            item=self.item
        )
        
        result_id = result1.id
        
        # Delete the student
        self.student.delete()
        
        # Verify result is also deleted
        self.assertFalse(Result.objects.filter(id=result_id).exists())
        self.assertEqual(Result.objects.count(), 0)
    
    def test_item_deletion_cascades_to_results(self):
        """Test that deleting an item cascades to delete all associated results (CASCADE)."""
        from kalolsavam.models import Result
        
        result1 = Result.objects.create(
            student=self.student,
            item=self.item
        )
        
        result_id = result1.id
        
        # Delete the item
        self.item.delete()
        
        # Verify result is also deleted
        self.assertFalse(Result.objects.filter(id=result_id).exists())
        self.assertEqual(Result.objects.count(), 0)
    
    def test_result_str_representation(self):
        """Test string representation of Result."""
        from decimal import Decimal
        from kalolsavam.models import Result
        
        result = Result.objects.create(
            student=self.student,
            item=self.item,
            points=Decimal('92.50')
        )
        expected = f"{self.student.name} - {self.item.name}: 92.50 points"
        self.assertEqual(str(result), expected)
    
    def test_result_str_with_zero_points(self):
        """Test string representation with zero points."""
        from kalolsavam.models import Result
        
        result = Result.objects.create(
            student=self.student,
            item=self.item
        )
        expected = f"{self.student.name} - {self.item.name}: 0 points"
        self.assertEqual(str(result), expected)
    
    def test_result_timestamps_auto_update(self):
        """Test that updated_at changes when result is modified."""
        import time
        from decimal import Decimal
        from kalolsavam.models import Result
        
        result = Result.objects.create(
            student=self.student,
            item=self.item
        )
        original_updated_at = result.updated_at
        
        # Wait a small amount to ensure timestamp difference
        time.sleep(0.01)
        
        # Update the result
        result.points = Decimal('75.00')
        result.save()
        
        # Refresh from database
        result.refresh_from_db()
        self.assertGreater(result.updated_at, original_updated_at)
    
    def test_result_created_at_immutable(self):
        """Test that created_at doesn't change on update."""
        from decimal import Decimal
        from kalolsavam.models import Result
        
        result = Result.objects.create(
            student=self.student,
            item=self.item
        )
        original_created_at = result.created_at
        
        # Update the result
        result.points = Decimal('80.00')
        result.save()
        
        # Refresh from database
        result.refresh_from_db()
        self.assertEqual(result.created_at, original_created_at)
    
    def test_result_points_decimal_precision(self):
        """Test that points maintains decimal precision."""
        from decimal import Decimal
        from kalolsavam.models import Result
        
        result = Result.objects.create(
            student=self.student,
            item=self.item,
            points=Decimal('123.45')
        )
        result.refresh_from_db()
        self.assertEqual(result.points, Decimal('123.45'))
    
    def test_result_ordering(self):
        """Test that results are ordered by item, then points descending."""
        from datetime import date
        from decimal import Decimal
        from kalolsavam.models import Result
        
        # Create another item
        item2 = Item.objects.create(
            event=self.event,
            name="Group Song",
            max_points=Decimal('150.00')
        )
        
        # Create another student
        student2 = Student.objects.create(
            name="Student 2",
            email="student2@example.com"
        )
        
        # Create results with different points
        result1 = Result.objects.create(
            student=self.student,
            item=self.item,
            points=Decimal('80.00')
        )
        result2 = Result.objects.create(
            student=student2,
            item=self.item,
            points=Decimal('90.00')
        )
        result3 = Result.objects.create(
            student=self.student,
            item=item2,
            points=Decimal('70.00')
        )
        
        results = list(Result.objects.all())
        
        # Should be ordered by item, then points descending
        # Results from self.item (90, 80), then results from item2 (70)
        self.assertEqual(results[0], result2)  # 90 points from self.item
        self.assertEqual(results[1], result1)  # 80 points from self.item
        self.assertEqual(results[2], result3)  # 70 points from item2
    
    def test_result_verbose_names(self):
        """Test that verbose names are set correctly."""
        from kalolsavam.models import Result
        
        result = Result.objects.create(
            student=self.student,
            item=self.item
        )
        self.assertEqual(result._meta.verbose_name, 'Result')
        self.assertEqual(result._meta.verbose_name_plural, 'Results')
    
    def test_result_points_field_attributes(self):
        """Test points field attributes."""
        from kalolsavam.models import Result
        
        result = Result.objects.create(
            student=self.student,
            item=self.item
        )
        field = result._meta.get_field('points')
        self.assertEqual(field.max_digits, 10)
        self.assertEqual(field.decimal_places, 2)
    
    def test_result_rank_optional(self):
        """Test that rank field is optional (null=True, blank=True)."""
        from kalolsavam.models import Result
        
        result = Result.objects.create(
            student=self.student,
            item=self.item
        )
        self.assertIsNone(result.rank)
        
        # Verify field is marked as nullable and blank
        rank_field = result._meta.get_field('rank')
        self.assertTrue(rank_field.null)
        self.assertTrue(rank_field.blank)
    
    def test_result_rank_positive_integer(self):
        """Test that rank is a positive integer field."""
        from kalolsavam.models import Result
        
        result = Result.objects.create(
            student=self.student,
            item=self.item,
            rank=1
        )
        self.assertEqual(result.rank, 1)
        
        # Verify field type
        rank_field = result._meta.get_field('rank')
        self.assertEqual(rank_field.get_internal_type(), 'PositiveIntegerField')
    
    def test_result_remarks_optional(self):
        """Test that remarks field is optional (blank=True)."""
        from kalolsavam.models import Result
        
        result = Result.objects.create(
            student=self.student,
            item=self.item
        )
        self.assertEqual(result.remarks, "")
        
        # Verify field is marked as blank
        remarks_field = result._meta.get_field('remarks')
        self.assertTrue(remarks_field.blank)
    
    def test_result_remarks_text_field(self):
        """Test that remarks can store long text."""
        from kalolsavam.models import Result
        
        long_remarks = "This is a very long remark. " * 50
        result = Result.objects.create(
            student=self.student,
            item=self.item,
            remarks=long_remarks
        )
        result.refresh_from_db()
        self.assertEqual(result.remarks, long_remarks)
    
    def test_multiple_results_for_student(self):
        """Test that a student can have multiple results for different items."""
        from decimal import Decimal
        from kalolsavam.models import Result
        
        item2 = Item.objects.create(
            event=self.event,
            name="Group Song",
            max_points=Decimal('150.00')
        )
        item3 = Item.objects.create(
            event=self.event,
            name="Drama",
            max_points=Decimal('200.00')
        )
        
        result1 = Result.objects.create(
            student=self.student,
            item=self.item,
            points=Decimal('85.00')
        )
        result2 = Result.objects.create(
            student=self.student,
            item=item2,
            points=Decimal('90.00')
        )
        result3 = Result.objects.create(
            student=self.student,
            item=item3,
            points=Decimal('95.00')
        )
        
        # Verify all results are associated with the student
        student_results = self.student.results.all()
        self.assertEqual(student_results.count(), 3)
        self.assertIn(result1, student_results)
        self.assertIn(result2, student_results)
        self.assertIn(result3, student_results)
    
    def test_multiple_results_for_item(self):
        """Test that an item can have multiple results from different students."""
        from decimal import Decimal
        from kalolsavam.models import Result
        
        student2 = Student.objects.create(
            name="Student 2",
            email="student2@example.com"
        )
        student3 = Student.objects.create(
            name="Student 3",
            email="student3@example.com"
        )
        
        result1 = Result.objects.create(
            student=self.student,
            item=self.item,
            points=Decimal('85.00')
        )
        result2 = Result.objects.create(
            student=student2,
            item=self.item,
            points=Decimal('90.00')
        )
        result3 = Result.objects.create(
            student=student3,
            item=self.item,
            points=Decimal('95.00')
        )
        
        # Verify all results are associated with the item
        item_results = self.item.results.all()
        self.assertEqual(item_results.count(), 3)
        self.assertIn(result1, item_results)
        self.assertIn(result2, item_results)
        self.assertIn(result3, item_results)
    
    def test_result_update_points(self):
        """Test updating points on an existing result."""
        from decimal import Decimal
        from kalolsavam.models import Result
        
        result = Result.objects.create(
            student=self.student,
            item=self.item,
            points=Decimal('80.00')
        )
        
        # Update points
        result.points = Decimal('95.00')
        result.save()
        
        # Verify update
        result.refresh_from_db()
        self.assertEqual(result.points, Decimal('95.00'))
    
    def test_result_update_rank(self):
        """Test updating rank on an existing result."""
        from kalolsavam.models import Result
        
        result = Result.objects.create(
            student=self.student,
            item=self.item,
            rank=3
        )
        
        # Update rank
        result.rank = 1
        result.save()
        
        # Verify update
        result.refresh_from_db()
        self.assertEqual(result.rank, 1)
    
    def test_result_clean_method_called_on_save(self):
        """Test that clean() method is called during save()."""
        from decimal import Decimal
        from django.core.exceptions import ValidationError
        from kalolsavam.models import Result
        
        # Create result with negative points
        result = Result(
            student=self.student,
            item=self.item,
            points=Decimal('-50.00')
        )
        
        # Should raise ValidationError when saving
        with self.assertRaises(ValidationError):
            result.save()



class ScoreCalculatorTestCase(TestCase):
    """Test cases for the ScoreCalculator service."""
    
    def setUp(self):
        """Set up test data."""
        from datetime import date
        from decimal import Decimal
        from kalolsavam.models import Result
        
        # Create team
        self.team = Team.objects.create(name="Test Team")
        
        # Create students
        self.student1 = Student.objects.create(
            name="Student 1",
            email="student1@example.com",
            team=self.team
        )
        self.student2 = Student.objects.create(
            name="Student 2",
            email="student2@example.com",
            team=self.team
        )
        
        # Create event
        self.event = Event.objects.create(
            name="Test Event",
            date=date(2024, 3, 15),
            place="Test Venue"
        )
        
        # Create items
        self.item1 = Item.objects.create(
            event=self.event,
            name="Dance",
            max_points=Decimal('100.00')
        )
        self.item2 = Item.objects.create(
            event=self.event,
            name="Song",
            max_points=Decimal('100.00')
        )
        self.item3 = Item.objects.create(
            event=self.event,
            name="Drama",
            max_points=Decimal('100.00')
        )
    
    def test_recalculate_student_total_with_no_results(self):
        """Test recalculating total for a student with no results."""
        from kalolsavam.services import ScoreCalculator
        
        # Student has no results yet
        total = ScoreCalculator.recalculate_student_total(self.student1.id)
        
        # Should return 0
        self.assertEqual(total, 0)
        
        # Verify student's total_points is updated
        self.student1.refresh_from_db()
        self.assertEqual(self.student1.total_points, 0)
    
    def test_recalculate_student_total_with_single_result(self):
        """Test recalculating total for a student with one result."""
        from decimal import Decimal
        from kalolsavam.models import Result
        from kalolsavam.services import ScoreCalculator
        
        # Create a result
        Result.objects.create(
            student=self.student1,
            item=self.item1,
            points=Decimal('85.50')
        )
        
        # Recalculate
        total = ScoreCalculator.recalculate_student_total(self.student1.id)
        
        # Should return the points from the single result
        self.assertEqual(total, Decimal('85.50'))
        
        # Verify student's total_points is updated
        self.student1.refresh_from_db()
        self.assertEqual(self.student1.total_points, Decimal('85.50'))
    
    def test_recalculate_student_total_with_multiple_results(self):
        """Test recalculating total for a student with multiple results."""
        from decimal import Decimal
        from kalolsavam.models import Result
        from kalolsavam.services import ScoreCalculator
        
        # Create multiple results
        Result.objects.create(
            student=self.student1,
            item=self.item1,
            points=Decimal('85.50')
        )
        Result.objects.create(
            student=self.student1,
            item=self.item2,
            points=Decimal('92.25')
        )
        Result.objects.create(
            student=self.student1,
            item=self.item3,
            points=Decimal('78.00')
        )
        
        # Recalculate
        total = ScoreCalculator.recalculate_student_total(self.student1.id)
        
        # Should return sum of all points
        expected_total = Decimal('85.50') + Decimal('92.25') + Decimal('78.00')
        self.assertEqual(total, expected_total)
        
        # Verify student's total_points is updated
        self.student1.refresh_from_db()
        self.assertEqual(self.student1.total_points, expected_total)
    
    def test_recalculate_student_total_with_zero_points(self):
        """Test recalculating total when results have zero points."""
        from decimal import Decimal
        from kalolsavam.models import Result
        from kalolsavam.services import ScoreCalculator
        
        # Create results with zero points
        Result.objects.create(
            student=self.student1,
            item=self.item1,
            points=Decimal('0.00')
        )
        Result.objects.create(
            student=self.student1,
            item=self.item2,
            points=Decimal('0.00')
        )
        
        # Recalculate
        total = ScoreCalculator.recalculate_student_total(self.student1.id)
        
        # Should return 0
        self.assertEqual(total, Decimal('0.00'))
        
        # Verify student's total_points is updated
        self.student1.refresh_from_db()
        self.assertEqual(self.student1.total_points, Decimal('0.00'))
    
    def test_recalculate_student_total_with_mixed_points(self):
        """Test recalculating total with mix of zero and non-zero points."""
        from decimal import Decimal
        from kalolsavam.models import Result
        from kalolsavam.services import ScoreCalculator
        
        # Create results with mixed points
        Result.objects.create(
            student=self.student1,
            item=self.item1,
            points=Decimal('50.00')
        )
        Result.objects.create(
            student=self.student1,
            item=self.item2,
            points=Decimal('0.00')
        )
        Result.objects.create(
            student=self.student1,
            item=self.item3,
            points=Decimal('75.50')
        )
        
        # Recalculate
        total = ScoreCalculator.recalculate_student_total(self.student1.id)
        
        # Should return sum (50.00 + 0.00 + 75.50 = 125.50)
        self.assertEqual(total, Decimal('125.50'))
        
        # Verify student's total_points is updated
        self.student1.refresh_from_db()
        self.assertEqual(self.student1.total_points, Decimal('125.50'))
    
    def test_recalculate_student_total_updates_existing_total(self):
        """Test that recalculation updates existing total_points value."""
        from decimal import Decimal
        from kalolsavam.models import Result
        from kalolsavam.services import ScoreCalculator
        
        # Set initial total_points manually (simulating old data)
        self.student1.total_points = Decimal('999.99')
        self.student1.save()
        
        # Create actual results
        Result.objects.create(
            student=self.student1,
            item=self.item1,
            points=Decimal('80.00')
        )
        Result.objects.create(
            student=self.student1,
            item=self.item2,
            points=Decimal('90.00')
        )
        
        # Recalculate
        total = ScoreCalculator.recalculate_student_total(self.student1.id)
        
        # Should return correct sum, not the old value
        self.assertEqual(total, Decimal('170.00'))
        
        # Verify student's total_points is updated to correct value
        self.student1.refresh_from_db()
        self.assertEqual(self.student1.total_points, Decimal('170.00'))
    
    def test_recalculate_student_total_only_counts_own_results(self):
        """Test that recalculation only counts results for the specific student."""
        from decimal import Decimal
        from kalolsavam.models import Result
        from kalolsavam.services import ScoreCalculator
        
        # Create results for student1
        Result.objects.create(
            student=self.student1,
            item=self.item1,
            points=Decimal('80.00')
        )
        
        # Create results for student2
        Result.objects.create(
            student=self.student2,
            item=self.item2,
            points=Decimal('90.00')
        )
        
        # Recalculate for student1
        total = ScoreCalculator.recalculate_student_total(self.student1.id)
        
        # Should only count student1's results
        self.assertEqual(total, Decimal('80.00'))
        
        # Verify student1's total_points
        self.student1.refresh_from_db()
        self.assertEqual(self.student1.total_points, Decimal('80.00'))
    
    def test_recalculate_student_total_with_decimal_precision(self):
        """Test that recalculation maintains decimal precision."""
        from decimal import Decimal
        from kalolsavam.models import Result
        from kalolsavam.services import ScoreCalculator
        
        # Create results with precise decimal values
        Result.objects.create(
            student=self.student1,
            item=self.item1,
            points=Decimal('85.75')
        )
        Result.objects.create(
            student=self.student1,
            item=self.item2,
            points=Decimal('92.33')
        )
        Result.objects.create(
            student=self.student1,
            item=self.item3,
            points=Decimal('78.12')
        )
        
        # Recalculate
        total = ScoreCalculator.recalculate_student_total(self.student1.id)
        
        # Should maintain precision: 85.75 + 92.33 + 78.12 = 256.20
        expected_total = Decimal('85.75') + Decimal('92.33') + Decimal('78.12')
        self.assertEqual(total, expected_total)
        
        # Verify student's total_points
        self.student1.refresh_from_db()
        self.assertEqual(self.student1.total_points, expected_total)
    
    def test_recalculate_student_total_nonexistent_student(self):
        """Test that recalculating for nonexistent student raises error."""
        from kalolsavam.services import ScoreCalculator
        
        # Try to recalculate for non-existent student ID
        with self.assertRaises(Student.DoesNotExist):
            ScoreCalculator.recalculate_student_total(99999)
    
    def test_recalculate_student_total_after_result_deletion(self):
        """Test recalculation after a result is deleted."""
        from decimal import Decimal
        from kalolsavam.models import Result
        from kalolsavam.services import ScoreCalculator
        
        # Create results
        result1 = Result.objects.create(
            student=self.student1,
            item=self.item1,
            points=Decimal('80.00')
        )
        result2 = Result.objects.create(
            student=self.student1,
            item=self.item2,
            points=Decimal('90.00')
        )
        
        # Initial recalculation
        ScoreCalculator.recalculate_student_total(self.student1.id)
        self.student1.refresh_from_db()
        self.assertEqual(self.student1.total_points, Decimal('170.00'))
        
        # Delete one result
        result1.delete()
        
        # Recalculate again
        total = ScoreCalculator.recalculate_student_total(self.student1.id)
        
        # Should only count remaining result
        self.assertEqual(total, Decimal('90.00'))
        
        # Verify student's total_points is updated
        self.student1.refresh_from_db()
        self.assertEqual(self.student1.total_points, Decimal('90.00'))
    
    def test_recalculate_student_total_after_result_update(self):
        """Test recalculation after a result's points are updated."""
        from decimal import Decimal
        from kalolsavam.models import Result
        from kalolsavam.services import ScoreCalculator
        
        # Create results
        result1 = Result.objects.create(
            student=self.student1,
            item=self.item1,
            points=Decimal('80.00')
        )
        result2 = Result.objects.create(
            student=self.student1,
            item=self.item2,
            points=Decimal('90.00')
        )
        
        # Initial recalculation
        ScoreCalculator.recalculate_student_total(self.student1.id)
        self.student1.refresh_from_db()
        self.assertEqual(self.student1.total_points, Decimal('170.00'))
        
        # Update one result's points
        result1.points = Decimal('95.00')
        result1.save()
        
        # Recalculate again
        total = ScoreCalculator.recalculate_student_total(self.student1.id)
        
        # Should reflect updated points: 95.00 + 90.00 = 185.00
        self.assertEqual(total, Decimal('185.00'))
        
        # Verify student's total_points is updated
        self.student1.refresh_from_db()
        self.assertEqual(self.student1.total_points, Decimal('185.00'))
