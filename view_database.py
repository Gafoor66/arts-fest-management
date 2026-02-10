#!/usr/bin/env python
"""
Script to view all data in the Kalolsavam database
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kalolsavam_project.settings')
django.setup()

from kalolsavam.models import Team, Student, Event, Item, Result
from django.contrib.auth import get_user_model

User = get_user_model()

print("=" * 80)
print("KALOLSAVAM DATABASE CONTENTS")
print("=" * 80)

print("\n" + "=" * 80)
print("USERS")
print("=" * 80)
users = User.objects.all()
if users:
    for u in users:
        print(f"ID: {u.id} | Username: {u.username} | Role: {u.role} | Email: {u.email}")
else:
    print("No users found")

print("\n" + "=" * 80)
print("TEAMS")
print("=" * 80)
teams = Team.objects.all()
if teams:
    for t in teams:
        print(f"ID: {t.id} | Name: {t.name} | Total Points: {t.total_points}")
else:
    print("No teams found")

print("\n" + "=" * 80)
print("STUDENTS")
print("=" * 80)
students = Student.objects.all()
if students:
    for s in students:
        team_name = s.team.name if s.team else "No Team"
        print(f"ID: {s.id} | Name: {s.name} | Email: {s.email} | Team: {team_name} | Points: {s.total_points}")
else:
    print("No students found")

print("\n" + "=" * 80)
print("EVENTS")
print("=" * 80)
events = Event.objects.all()
if events:
    for e in events:
        print(f"ID: {e.id} | Name: {e.name} | Date: {e.date} | Place: {e.place}")
else:
    print("No events found")

print("\n" + "=" * 80)
print("ITEMS")
print("=" * 80)
items = Item.objects.all()
if items:
    for i in items:
        print(f"ID: {i.id} | Name: {i.name} | Event: {i.event.name} | Max Points: {i.max_points}")
else:
    print("No items found")

print("\n" + "=" * 80)
print("RESULTS")
print("=" * 80)
results = Result.objects.all()
if results:
    for r in results:
        print(f"ID: {r.id} | Student: {r.student.name} | Item: {r.item.name}")
        print(f"  Marks: {r.marks}/100 | Grade: {r.grade} | Points: {r.points} | Rank: {r.rank or 'N/A'}")
else:
    print("No results found")

print("\n" + "=" * 80)
print("SUMMARY")
print("=" * 80)
print(f"Total Users: {User.objects.count()}")
print(f"Total Teams: {Team.objects.count()}")
print(f"Total Students: {Student.objects.count()}")
print(f"Total Events: {Event.objects.count()}")
print(f"Total Items: {Item.objects.count()}")
print(f"Total Results: {Result.objects.count()}")
print("=" * 80)
