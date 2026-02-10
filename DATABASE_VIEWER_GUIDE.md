# Database Viewer Guide

## Overview
The Database Viewer provides a comprehensive view of all database tables and records in the Kalolsavam Management System.

## Access
- **URL**: http://127.0.0.1:8000/admin/database/
- **Access Level**: Admin only
- **Navigation**: Admin Dashboard → Database Viewer card

## Features

### Summary Cards
At the top of the page, you'll see summary cards showing counts for:
- Users
- Teams
- Students
- Events
- Items
- Results

### Database Tables
The page displays all database tables with their complete records:

#### 1. Users Table
- ID, Username, Email, Role, Active status
- Color-coded role badges (Admin = red, User = blue)

#### 2. Teams Table
- ID, Name, Total Points, Created date
- Shows team rankings by points

#### 3. Students Table
- ID, Name, Email, Phone, Team, Total Points
- Shows student rankings and team affiliations

#### 4. Events Table
- ID, Name, Date, Place, Description
- Lists all Kalolsavam events

#### 5. Items Table
- ID, Name, Event, Max Points, Description
- Shows all competition items

#### 6. Results Table
- ID, Student, Item, Event, Marks, Grade, Points, Rank
- Complete results with grading information

## Actions
- **Back to Dashboard**: Returns to admin dashboard
- **Refresh**: Reloads the page to show latest data

## Use Cases
- Quick overview of all system data
- Verify data integrity
- Check relationships between tables
- Monitor system growth and activity
- Troubleshoot data issues

## Notes
- All data is read-only in this view
- To edit data, use Django Admin panel or specific management pages
- Page automatically shows latest data on refresh
