"""
Management command to seed test data for the Kalolsavam management system.
"""

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from kalolsavam.models import Team, Student, Event, Item, ItemParticipant, Result
from kalolsavam.services import ItemParticipantService, MarksEntryService
from datetime import date, timedelta
import random

User = get_user_model()


class Command(BaseCommand):
    help = 'Seed test data for the Kalolsavam management system'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing data before seeding',
        )

    def handle(self, *args, **options):
        if options['clear']:
            self.stdout.write('Clearing existing data...')
            Result.objects.all().delete()
            ItemParticipant.objects.all().delete()
            Item.objects.all().delete()
            Event.objects.all().delete()
            Student.objects.all().delete()
            Team.objects.all().delete()
            User.objects.filter(is_superuser=False).delete()
            self.stdout.write(self.style.SUCCESS('Existing data cleared.'))

        # Create admin user if not exists
        if not User.objects.filter(username='admin').exists():
            admin_user = User.objects.create_user(
                username='admin',
                email='admin@kalolsavam.com',
                password='admin123',
                role='ADMIN'
            )
            self.stdout.write(f'Created admin user: admin/admin123')

        # Create teams
        teams_data = [
            'Red House', 'Blue House', 'Green House', 'Yellow House',
            'Purple House', 'Orange House'
        ]
        
        teams = []
        for team_name in teams_data:
            team, created = Team.objects.get_or_create(name=team_name)
            teams.append(team)
            if created:
                self.stdout.write(f'Created team: {team_name}')

        # Create students
        students_data = [
            ('Alice Johnson', 'alice@example.com', '1234567890'),
            ('Bob Smith', 'bob@example.com', '1234567891'),
            ('Charlie Brown', 'charlie@example.com', '1234567892'),
            ('Diana Prince', 'diana@example.com', '1234567893'),
            ('Eve Wilson', 'eve@example.com', '1234567894'),
            ('Frank Miller', 'frank@example.com', '1234567895'),
            ('Grace Lee', 'grace@example.com', '1234567896'),
            ('Henry Davis', 'henry@example.com', '1234567897'),
            ('Ivy Chen', 'ivy@example.com', '1234567898'),
            ('Jack Taylor', 'jack@example.com', '1234567899'),
            ('Kate Anderson', 'kate@example.com', '1234567800'),
            ('Liam O\'Connor', 'liam@example.com', '1234567801'),
            ('Maya Patel', 'maya@example.com', '1234567802'),
            ('Noah Kim', 'noah@example.com', '1234567803'),
            ('Olivia Garcia', 'olivia@example.com', '1234567804'),
            ('Peter Zhang', 'peter@example.com', '1234567805'),
            ('Quinn Roberts', 'quinn@example.com', '1234567806'),
            ('Ruby Martinez', 'ruby@example.com', '1234567807'),
            ('Sam Thompson', 'sam@example.com', '1234567808'),
            ('Tina White', 'tina@example.com', '1234567809'),
        ]

        students = []
        for i, (name, email, phone) in enumerate(students_data):
            team = teams[i % len(teams)]  # Distribute students across teams
            student, created = Student.objects.get_or_create(
                email=email,
                defaults={
                    'name': name,
                    'phone': phone,
                    'team': team
                }
            )
            students.append(student)
            if created:
                self.stdout.write(f'Created student: {name} ({team.name})')

                # Create user account for student
                username = email.split('@')[0]
                if not User.objects.filter(username=username).exists():
                    User.objects.create_user(
                        username=username,
                        email=email,
                        password='student123',
                        role='USER',
                        student=student
                    )

        # Create events
        events_data = [
            ('Annual Kalolsavam 2026', date.today() + timedelta(days=30), 'Main Auditorium', 'Annual cultural festival'),
            ('Inter-House Competition', date.today() + timedelta(days=15), 'School Campus', 'Competition between houses'),
            ('Talent Show', date.today() + timedelta(days=45), 'Community Center', 'Showcase of student talents'),
        ]

        events = []
        for name, event_date, place, description in events_data:
            event, created = Event.objects.get_or_create(
                name=name,
                defaults={
                    'date': event_date,
                    'place': place,
                    'description': description
                }
            )
            events.append(event)
            if created:
                self.stdout.write(f'Created event: {name}')

        # Create items
        items_data = [
            # Annual Kalolsavam items
            ('Classical Dance', 'Traditional dance performance', 100),
            ('Folk Song', 'Regional folk song performance', 100),
            ('Drama', 'Short drama performance', 100),
            ('Poetry Recitation', 'Malayalam poetry recitation', 100),
            ('Classical Music', 'Carnatic music performance', 100),
            
            # Inter-House Competition items
            ('Group Dance', 'Team dance performance', 100),
            ('Choir', 'Group singing performance', 100),
            ('Debate', 'Malayalam debate competition', 100),
            
            # Talent Show items
            ('Solo Singing', 'Individual singing performance', 100),
            ('Instrumental Music', 'Musical instrument performance', 100),
            ('Stand-up Comedy', 'Comedy performance', 100),
            ('Magic Show', 'Magic tricks performance', 100),
        ]

        items = []
        for i, (name, description, max_points) in enumerate(items_data):
            event = events[i // 4]  # Distribute items across events
            item, created = Item.objects.get_or_create(
                name=name,
                event=event,
                defaults={
                    'description': description,
                    'max_points': max_points
                }
            )
            items.append(item)
            if created:
                self.stdout.write(f'Created item: {name} ({event.name})')

        # Add participants to items
        self.stdout.write('Adding participants to items...')
        for item in items:
            # Randomly select 5-10 students for each item
            num_participants = random.randint(5, 10)
            selected_students = random.sample(students, num_participants)
            
            for student in selected_students:
                try:
                    ItemParticipantService.add_participant_to_item(item.id, student.id)
                except Exception as e:
                    pass  # Ignore duplicates

        # Add some sample results
        self.stdout.write('Adding sample results...')
        for item in items[:6]:  # Add results for first 6 items
            participants = ItemParticipantService.get_item_participants(item.id)
            marks_data = []
            
            for participant in participants:
                # Generate random marks between 60-95
                marks = round(random.uniform(60, 95), 2)
                remarks = random.choice([
                    'Excellent performance',
                    'Good effort',
                    'Well done',
                    'Nice presentation',
                    'Keep it up',
                    ''
                ])
                
                marks_data.append({
                    'student_id': participant.student.id,
                    'marks': marks,
                    'remarks': remarks
                })
            
            try:
                MarksEntryService.enter_marks_for_item(item.id, marks_data)
                self.stdout.write(f'Added results for: {item.name}')
            except Exception as e:
                self.stdout.write(f'Error adding results for {item.name}: {e}')

        self.stdout.write(self.style.SUCCESS('Successfully seeded test data!'))
        self.stdout.write('')
        self.stdout.write('Login credentials:')
        self.stdout.write('Admin: admin/admin123')
        self.stdout.write('Students: alice/student123, bob/student123, etc.')
        self.stdout.write('')
        self.stdout.write('You can now test the enhanced features:')
        self.stdout.write('1. Item-specific results viewing')
        self.stdout.write('2. Enhanced team points with detailed breakdown')
        self.stdout.write('3. Admin participant management')
        self.stdout.write('4. Marks entry system')
        self.stdout.write('5. Enhanced leaderboards with proper ranking')