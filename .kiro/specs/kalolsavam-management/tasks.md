# Implementation Plan: Enhanced Kalolsavam Management System

## Overview

This implementation plan breaks down the enhanced Kalolsavam Management System into discrete coding tasks. The system includes new functionality for item-specific results viewing, enhanced participant management, comprehensive marks entry, and detailed team points display. The system will be built using Django 4.x with a focus on data integrity, automatic score recalculation, and role-based access control.

## Tasks

- [x] 1. Set up Django project structure and core configuration
  - Create Django project and app structure
  - Configure settings.py for database, static files, and templates
  - Set up requirements.txt with Django, Hypothesis, and other dependencies
  - Create base templates directory and static files structure
  - _Requirements: All (foundation)_

- [ ] 2. Implement enhanced data models
  - [x] 2.1 Create User model extending AbstractUser with role field
    - Implement User model with ROLE_CHOICES and student relationship
    - Create custom user manager if needed
    - _Requirements: 1.1, 1.2_
  
  - [x] 2.2 Create Team model
    - Implement Team model with name and total_points fields
    - Add timestamps and string representation
    - _Requirements: 3.1, 3.2_
  
  - [x] 2.3 Create Student model
    - Implement Student model with name, email, phone, team FK, and total_points
    - Add unique constraint on email
    - _Requirements: 2.1, 6.1_
  
  - [x] 2.4 Create Event and Item models
    - Implement Event model with name, date, place, description
    - Implement Item model with event FK, name, description, max_points
    - Set up cascading delete from Event to Item
    - _Requirements: 5.1, 5.3_
  
  - [ ] 2.5 Create ItemParticipant model
    - Implement ItemParticipant model with item FK, student FK, registered_at
    - Add unique_together constraint on (item, student)
    - Set up proper foreign key relationships
    - _Requirements: 8.2, 8.3, 8.6_
  
  - [x] 2.6 Create enhanced Result model
    - Implement Result model with student FK, item FK, points, rank, grade, remarks
    - Add unique_together constraint on (student, item)
    - Add validation for non-negative points
    - Include grade field for A+, A, B+, etc.
    - _Requirements: 7.1, 7.3, 7.5, 10.2_
  
  - [ ]* 2.7 Write property test for student-item uniqueness
    - **Property 23: Student-item uniqueness**
    - **Validates: Requirements 9.4**
  
  - [ ]* 2.8 Write property test for non-negative points invariant
    - **Property 24: Points non-negativity invariant**
    - **Validates: Requirements 7.5**

- [x] 3. Create and run migrations for enhanced models
  - Generate migrations for all models including ItemPipant
  - Apply migrations to create database schema
  - Verify database structure with new relationships
  - _Requirements: 9.1_

- [ ] 4. Implement enhanced ScoreCalculator service
  - [x] 4.1 Create ScoreCalculator class with recalculate_student_total method
    - Implement method to sum all result points for a student
    - Update student's total_points field
    - _Requirements: 7.1, 7.2_
  
  - [ ] 4.2 Add recalculate_team_total method
    - Implement method to sum all member total_points for a team
    - Update team's total_points field
    - _Requirements: 3.2, 6.4_
  
  - [ ] 4.3 Add recalculate_all method
    - Implement method to recalculate all students and teams
    - _Requirements: 8.3_
  
  - [ ]* 4.4 Write property test for team points calculation
    - **Property 7: Team points calculation**
    - **Validates: Requirements 3.1, 3.2**
  
  - [ ]* 4.5 Write property test for points assignment triggers recalculation
    - **Property 17: Points assignment triggers recalculation**
    - **Validates: Requirements 7.1, 7.2**

- [ ] 5. Implement enhanced signal handlers
  - [ ] 5.1 Create post_save signal for Result model
    - Implement signal to recalculate student and team totals on result save
    - _Requirements: 7.2, 7.4_
  
  - [ ] 5.2 Create post_delete signal for Result model
    - Implement signal to recalculate student and team totals on result delete
    - _Requirements: 7.2, 7.4_
  
  - [ ] 5.3 Create post_save signal for Student model
    - Implement signal to recalculate team totals when student's team changes
    - Track old team to recalculate both old and new teams
    - _Requirements: 6.4_
  
  - [ ] 5.4 Create signals for ItemParticipant model
    - Add logging signals for participant addition/removal
    - _Requirements: 8.2, 8.4_
  
  - [ ]* 5.5 Write unit tests for enhanced signal handlers
    - Test result save triggers recalculation
    - Test result delete triggers recalculation
    - Test team change triggers recalculation
    - Test participant logging
 8.2_

- [ ] 6. Checkpoint - Ensure enhanced model tests pass
  - Run all model and service tests
  - Verify database schema includes new models
  - Test ItemParticipant relationships
  - Ask the user if questions arise

- [ ] 7. Implement new service classes
  - [ ] 7.1 Create ItemParticipantService class
    - Implement add_participant_to_item method
    - Implement remove_participant_from_item method
    - Implement get_item_participants method
    - Implement get_student_items method
    - _Requirements: 8.2, 8.3, 8.4, 8.5_
  
  - [ ] 7.2 Create MarksEntryService class
    - Implement enter_marks_for_item method with automatic rank calculation
    - Implement get_item_results_with_positions method
    - Handle ties in ranking properly
    - Validate points within item max_points range
    - _Requirements: 10.2, 10.3, 10.4, 10.5_
  
  - [ ] 7.3 Create TeamPointsService class
    - Implement get_team_detailed_breakdown method
    - Calculate team ranking among all teams
    - Include member participation counts
    - Show individual member contributions
    - _Requirements: 5.1, 5.2, 5.3, 5.4_
  
  - [ ]* 7.4 Write property test for item participant association
    - **Property 30: Item participant association**
    - **Validates: Requirements 8.2**
  
  - [ ]* 7.5 Write property test for multiple item participation
    - **Property 34: Multiple item participation**
    - **Validates: Requirements 8.6**
  
  - [ ]* 7.6 Write property test for automatic position assignment
    - **Property 37: Automatic position assignment**
    - **Validates: Requirements 10.4**

- [ ] 8. Implement LeaderboardService
  - [ ] 8.1 Create LeaderboardService class with get_student_leaderboard method
    - Query students ordered by total_points descending
    - Call _assign_ranks helper method
    - _Requirements: 4.1, 8.1_
  
  - [ ] 8.2 Add get_team_leaderboard method
    - Query teams ordered by total_points descending
    - Call _assign_ranks helper method
    - _Requirements: 4.1, 8.1_
  
  - [ ] 8.3 Implement _assign_ranks helper method
  ssign ranks handling ties (equal points get same rank)
    - Return list of dicts with object, rank, and points
    - _Requirements: 4.3_
  
  - [ ]* 8.4 Write property test for leaderboard sort order
    - **Property 8: Leaderboard sort order**
    - **Validates: Requirements 4.1**
  
  - [ ]* 8.5 Write property test for tie handling in rankings
    - **Property 10: Tie handling in rankings**
    - **Validates: Requirements 4.3**
  
  - [ ]* 8.6 Write property test for leaderboard entity completeness
    - **Property 21: Leaderboard entity completeness**
    - **Validates: Requirements 8.1**

- [ ] 9. Implement authentication and authorization
  - [ ] 9.1 Create RoleCheckMiddleware
    - Implement middleware to check user role for admin paths
    - Return 403 Forbidden for unauthorized access
    - _Requirements: 1.3_
  
  - [ ] 9.2 Create admin_required decorator
    - Implement decorator to protect admin views
    - Check authentication and role
    - _Requirements: 1.4_
  
  s.py
    - Register RoleCheckMiddleware in MIDDLEWARE setting
    - _Requirements: 1.3_
  
  - [ ]* 9.4 Write property test for unauthenticated access denial
    - **Property 1: Unauthenticated access denial**
    - **Validates: Requirements 1.1**
  
  - [ ]* 9.5 Write property test for user authorization boundary
    - **Property 3: User authorization boundary**
    - **Validates: Requirements 1.3**
  
  - [ ]* 9.6 Write property test for admin access completeness
    - **Property 4: Admin access completeness**
    - **Validates: Requirements 1.4**

- [ ] 10. Implement authentication views
  - [ ] 10.1 Create login view
    - Implement login_view using Django authentication
    - Assign role to session on successful login
    - Redirect based on user role
    - _Requirements: 1.1, 1.2_
  
  - [ ] 10.2 Create logout view
    - Implement logout_view to clear session
    - Redirect to login page
    - _Requirements: 1.1_
  
  - [ ] 10.3 Create login template
    - Design login form with username and password fields
    - Add error message display
    - _Requirements: 1.1_
  
  - [ ]* 10.4 Write property test for role assignment correctness
    - **Property 2: Role assignment correctness**
    - **Validates: Requirements 1.2**

- [ ] 11. Implement enhanced user module views
  - [ ] 11.1 Create user_dashboard view
    - Display user's individual results summary
    - Display team points if user has team
    - Require authentication
    - _Requirements: 2.1, 3.1_
  
  - [ ] 11.2 Create user_results view
    - Query all results for authenticated user's student record
    - Display points and rank for each item
    - Handle case where user has no results
    - _Requirements: 2.1, 2.2, 2.3, 2.4_
  
  - [ ] 11.3 Create enhanced user_team_view
    - Use TeamPointsService to get detailed breakdown
    - Display team name, total points, and ranking
    - Show each member's contribution and participation count
    - Handle case where user has no team
    - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5_
  
  - [ ] 11.4 Create item_results_view
    - Use MarksEntryService to get all participants' results for specific item
    - Display participant names, positions, and grades
    - Sort by rank/points in descending order
    - Handle case where item has no results
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5_
  
  - [ ]* 11.5 Write property test for results completeness
    - **Property 5: Results completeness**
    - **Validates: Requirements 2.1**
  
  - [ ]* 11.6 Write property test for result data completeness
    - **Property 6: Result data completeness**
    - **Validates: Requirements 2.2, 2.3**
  
  - [ ]* 11.7 Write property test for item results completeness
    - **Property 25: Item results completeness**
    - **Validates: Requirements 4.1**
  
  - [ ]* 11.8 Write property test for item results display fields
    - **Property 26: Item results display fields**
    - **Validates: Requirements 4.2, 4.5**
  
  - [ ]* 11.9 Write property test for item results sort order
    - **Property 27: Item results sort order**
    - **Validates: Requirements 4.3**
  
  - [ ]* 11.10 Write property test for team points display completeness
    - **Property 28: Team points display completeness**
    - **Validates: Requirements 5.1, 5.2, 5.3**
  
  - [ ]* 11.11 Write property test for team member participation count
    - **Property 29: Team member participation count**
    - **Validates: Requirements 5.4**
  
  - [ ]* 11.12 Write unit tests for edge cases
    - Test user with no results
    - Test user with no team
    - Test item with no results
    - Test team with zero points
    - _Requirements: 2.4, 3.3, 4.4, 5.5_

- [ ] 12. Create enhanced user module templates
  - [ ] 12.1 Create user_dashboard.html template
    - Design dashboard layout with results summary and team info
    - Add navigation to detailed views
    - _Requirements: 2.1, 3.1_
  
  - [ ] 12.2 Create user_results.html template
    - Design table showing items, points, and ranks
    - Handle empty results case
    - _Requirements: 2.1, 2.2, 2.3_
  
  - [ ] 12.3 Create enhanced user_team.html template
    - Design detailed team view with member breakdown
    - Show team ranking and individual contributions
    - Display participation counts for each member
    - Handle no team case
    - _Requirements: 5.1, 5.2, 5.3, 5.4_
  
  - [ ] 12.4 Create item_results.html template
    - Design view showing all participants' results for an item
    - Display names, positions, and grades in table format
    - Sort by performance with clear ranking
    - Handle empty results case
    - _Requirements: 4.1, 4.2, 4.3, 4.5_

- [ ] 13. Implement leaderboard view
  - [ ] 13.1 Create leaderboard_view
    - Call LeaderboardService to get student and team leaderboards
    - Pass both leaderboards to template
    - _Requirements: 4.1, 4.2, 8.4_
  
  - [ ] 13.2 Create leaderboard.html template
    - Design split view showing student and team rankings
    - Display rank, name, and points for each entry
    - _Requirements: 4.1, 4.2_
  
  - [ ]* 13.3 Write property test for leaderboard completeness
    - **Property 9: Leaderboard completeness**
    - **Validates: Requirements 4.2, 8.4**
  
  - [ ]* 13.4 Write property test for leaderboard automatic update
    - **Property 19: Leaderboard automatic update**
    - **Validates: Requirements 7.4, 8.2**

- [ ] 14. Checkpoint - Ensure user module tests pass
  - Run all user module and leaderboard tests
  - Test enhanced team view functionality
  - Test item-specific results viewing
  - Manually test user flows in browser
  - Ask the user if questions arise

- [ ] 15. Implement admin event management views
  - [ ] 15.1 Create event_list view
    - Query all events and display in table
    - Add links to create, edit, delete
    - Apply admin_required decorator
    - _Requirements: 7.1_
  
  - [ ] 15.2 Create event_create view
    - Implement form to create new event
    - Validate and save event data
    - _Requirements: 7.1_
  
  - [ ] 15.3 Create event_update view
    - Load existing event data into form
    - Validate and save changes
    - _Requirements: 7.2_
  
  - [ ] 15.4 Create event_delete view
    - Confirm deletion
    - Delete event (cascades to items)
    - _Requirements: 7.3_
  
  - [ ]* 15.5 Write property test for event CRUD persistence
    - **Property 11: Event CRUD persistence**
    - **Validates: Requirements 7.1, 7.2, 9.1**
  
  - [ ]* 15.6 Write property test for event deletion cascade
    - **Property 12: Event deletion cascade**
    - **Validates: Requirements 7.3, 9.3**

- [ ] 16. Create admin event management templates
  - [ ] 16.1 Create event_list.html template
    - Design table with event details and action buttons
    - _Requirements: 7.1_
  
  - [ ] 16.2 Create event_form.html template
    - Design form for creating/editing events
    - Include fields for name, date, place, description
    - _Requirements: 7.1, 7.2_
  
  - [ ] 16.3 Create event_confirm_delete.html template
    - Design confirmation page for event deletion
    - _Requirements: 7.3_

- [ ] 17. Implement admin item management
  - [ ] 17.1 Add item management to event views
    - Allow adding items when creating/editing events
e Django formsets for multiple items
    - _Requirements: 7.4_
  
  - [ ]* 17.2 Write property test for item-event association
    - **Property 13: Item-event association**
    - **Validates: Requirements 7.4**

- [ ] 18. Implement admin item participant management views
  - [ ] 18.1 Create item_participants_view
    - Display all participants for a specific item
    - Use ItemParticipantService to get participants
    - Add links to add/remove participants
    - Apply admin_required decorator
    - _Requirements: 8.3_
  
  - [ ] 18.2 Create item_participants_add view
    - Form to add students as participants to an item
    - Validate student exists before adding
    - Use ItemParticipantService.add_participant_to_item
    - _Requirements: 8.2, 8.5_
  
  - [ ] 18.3 Create item_participants_remove view
    - Remove participant from item
    - Use ItemParticipantService.remove_participant_from_item
    - Preserve student record
    - _Requirements: 8.4_
  
  - [ ]* 18.4 Write propempleteness
    - **Property 31: Item participants completeness**
    - **Validates: Requirements 8.3**
  
  - [ ]* 18.5 Write property test for participant removal preserves student
    - **Property 32: Participant removal preserves student**
    - **Validates: Requirements 8.4**
  
  - [ ]* 18.6 Write property test for student existence validation
    - **Property 33: Student existence validation**
    - **Validates: Requirements 8.5**

- [ ] 19. Implement admin enhanced marks entry system
  - [ ] 19.1 Create item_marks_entry view
    - Display all participants for an item with marks entry fields
    - Use MarksEntryService.enter_marks_for_item for batch processing
    - Automatically calculate positions based on points
    - Validate points are within item's max_points range
    - _Requirements: 10.2, 10.3, 10.4, 10.5_
  
  - [ ] 19.2 Create marks entry form handling
    - Handle multiple participant marks in single form submission
    - Provide immediate feedback on total points and team standing
    - Trigger automatic recalculation
    - _Requirements: 10.2, 10.3, 10.6_
  
  - [ ]* 19.3 Write property test for marks storage completeness
    - **Property 35: Marks storage completeness**
    - **Validates: Requirements 10.2**
  
  - [ ]* 19.4 Write property test for marks update triggers recalculation
    - **Property 36: Marks update triggers recalculation**
    - **Validates: Requirements 10.3**
  
  - [ ]* 19.5 Write property test for points range validation
    - **Property 38: Points range validation**
    - **Validates: Requirements 10.5**

- [ ] 20. Create templates for enhanced admin functionality
  - [ ] 20.1 Create item_participants.html template
    - Design table showing all participants for an item
    - Add buttons to add/remove participants
    - _Requirements: 8.3_
  
  - [ ] 20.2 Create item_participants_add.html template
    - Design form to add students to item
    - Include student selection dropdown
    - _Requirements: 8.2_
  
  - [ ] 20.3 Create item_marks_entry.html template
    - Design form for entering marks for all participants
    - Include fields for points, grade, remarks
    - Show automatic position calculation
    - _Requirements: 10.2, 10.4_

- [ ] 21. Implement admin student management views
  - [ ] 21.1 Create student_list view
    - Query all students and display in table
    - Add links to create, edit, delete
    - Apply admin_required decorator
    - _Requirements: 9.1_
  
  - [ ] 21.2 Create student_create view
    - Implement form to create new student
    - Include team selection dropdown
    - Validate and save student data
    - _Requirements: 9.1_
  
  - [ ] 21.3 Create student_update view
    - Load existing student data into form
    - Track old team for recalculation
    - Validate and save changes
    - _Requirements: 9.2, 9.4_
  
  - [ ] 21.4 Create student_delete view
    - Confirm deletion
    - Delete student (cascades to results)
    - _Requirements: 9.3_
  
  - [ ]* 21.5 Write property test for student CRUD persistence
    - **Property 14: Student CRUD persistence**
    - **Validates: Requirements 9.1, 9.2, 13.1**
  
  - [ ]* 21.6 Write property test for student deletion cascade
    - **Property 15: Student deletion cascade**
    - **Validates: Requirements 9.3, 13.2**
  
  - [ ]* 21.7 Write property test for team assignment recalculation
    - **Property 16: Team assignment recalculation**
    - **Validates: Requirements 9.4**

- [ ] 22. Create admin student management templates
  - [ ] 22.1 Create student_list.html template
    - Design table with student details and action buttons
    - _Requirements: 9.1_
  
  - [ ] 22.2 Create student_form.html template
    - Design form for creating/editing students
    - Include fields for name, email, phone, team
    - _Requirements: 9.1, 9.2_
  
  - [ ] 22.3 Create student_confirm_delete.html template
    - Design confirmation page for student deletion
    - _Requirements: 9.3_

- [ ] 23. Implement admin results management views
  - [ ] 23.1 Create result_create view
    - Implement form to create new result
    - Include student and item selection dropdowns
    - Validate points are non-negative
    - Enforce unique constraint on (student, item)
    - _Requirements: 11.1, 11.3, 11.5_
  
  - [ ] 23.2 Create result_update view
    - Load existing result data into form
    - Validate and save changes
    - _Requirements: 11.2_
  
  - [ ] 23.3 Create result_delete view
    - Confirm deletion
    - Delete result (triggers recalculation)
    - _Requirements: 11.2_
  
  - [ ]* 23.4 Write property test for non-negative points validation
  n-negative points validation**
    - **Validates: Requirements 11.5**
  
  - [ ]* 23.5 Write property test for result-item association
    - **Property 18: Result-item association**
    - **Validates: Requirements 11.3**
  
  - [ ]* 23.6 Write unit tests for validation errors
    - Test negative points rejection
    - Test duplicate result rejection
    - _Requirements: 11.5, 13.4_

- [ ] 24. Create admin results management templates
  - [ ] 24.1 Create result_form.html template
    - Design form for creating/editing results
    - Include fields for student, item, points, rank, grade, remarks
    - _Requirements: 11.1, 11.3_
  
  - [ ] 24.2 Create result_confirm_delete.html template
    - Design confirmation page for result deletion
    - _Requirements: 11.2_

- [ ] 25. Implement admin dashboard and leaderboard management
  - [ ] 25.1 Create admin_dashboard view
    - Display system statistics (total students, teams, events)
    - Add quick links to management pages
    - Apply admin_required decorator
    - _Requirements: 12.1_
  
  - [ ] 25.2 Create admin_leaderboard view
    - Display leaderboards with management options
    - Add refresh button to trigger recalculate_all
    - _Requirements: 12.1, 12.3_
  
  - [ ] 25.3 Create admin_dashboard.html template
    - Design dashboard with statistics and navigation
    - _Requirements: 12.1_
  
  - [ ]* 25.4 Write property test for manual leaderboard refresh
    - **Property 22: Manual leaderboard refresh**
    - **Validates: Requirements 12.3**

- [ ] 26. Checkpoint - Ensure admin module tests pass
  - Run all admin module tests
  - Test enhanced participant management
  - Test marks entry system
  - Manually test admin flows in browser
  - Ask the user if questions arise

- [ ] 27. Configure enhanced URL routing
  - [ ] 27.1 Create main urls.py configuration
    - Set up URL patterns for all views including new enhanced views
    - Configure static and media file serving
    - _Requirements: All_
  
  - [ ] 27.2 Create app-level urls.py
    - Define URL patterns for user, admin, and public views
    - Include new URLs for item results, participant management, marks entry
    - Use meaningful URL names for reverse lookups
    - _Requirements: All_

- [ ] 28. Implement responsive CSS styling
  - [ ] 28.1 Create base.html template
    - Set up base template with Bootstrap 5
    - Include navigation bar with role-based menu items
    - Add responsive meta tags
    - _Requirements: 14.1, 14.2_
  
  - [ ] 28.2 Create custom CSS file
    - Add custom styles for tables, forms, and buttons
    - Style enhanced views (team breakdown, item results, marks entry)
    - Ensure mobile responsiveness
    - _Requirements: 14.1, 14.2_
  
  - [ ] 28.3 Add loading indicators
    - Implement loading spinners for form submissions
    - Add visual feedback for navigation
    - _Requirements: 14.4_

- [ ] 29. Create management commands
  - [ ] 29.1 Create seed_data management command
    - Generate sample events, students, teams, and results
    - Include ItemParticipant associations
    - Useful for development and testing
    - _Requirements: All (development support)_
  
  - [ ] 29.2 Create recalculate_scores management command
    - Call ScoreCalculator.recalculate_all()
    - Useful for data maintenance
    - _Requirements: 12.3_

- [ ] 30. Write comprehensive integration tests
  - [ ]* 30.1 Write integration test for complete user flow
    - Test login, view results, view team, view leaderboard, view item results
    - _Requirements: 1.1, 2.1, 3.1, 4.1, 5.1_
  
  admin flow
    - Test login, create event, create student, manage participants, enter marks, view leaderboard
    - _Requirements: 1.1, 7.1, 9.1, 8.2, 10.2, 12.1_
  
  - [ ]* 30.3 Write integration test for enhanced score recalculation flow
    - Test creating results, updating marks, verifying cascading recalculation
    - Test participant management effects on scoring
    - _Requirements: 11.1, 11.2, 9.4, 10.3_
  
  - [ ]* 30.4 Write integration test for item-specific functionality
    - Test adding participants to items, entering marks, viewing item results
    - _Requirements: 8.2, 10.2, 4.1_

- [ ] 31. Final checkpoint - Run full enhanced test suite
  - Run all unit tests
  - Run all property tests (100 iterations each) including new properties
  - Generate coverage report
  - Verify coverage is above 85%
  - Test all enhanced functionality
  - Ask the user if questions arise

- [ ] 32. Create comprehensive documentation
  - [ ] 32.1 Write enhanced README.md
    - Document installation instructions
    - Explain how to run the application
    - List available management commands
    - Document new features (item results, participant management, marks entry)
    - _Requirements: All (documentation)_
  
  - [ ] 32.2 Document enhanced API endpoints
    - List all URL patterns with descriptions including new endpoints
    - Document required permissions for each endpoint
    - Include examples for new functionality
tailed team breakdowns, participant management, and comprehensive marks entry
- New services (ItemParticipantService, MarksEntryService, TeamPointsService) provide clean separation of concerns
- All new features maintain data integrity and automatic score recalculation
be skipped for faster MVP
- Each task references specific requirements for traceability
- Checkpoints ensure incremental validation at key milestones
- Property tests validate universal correctness properties using Hypothesis
- Unit tests validate specific examples, edge cases, and error conditions
- Signal handlers ensure automatic recalculation of scores throughout the system
- The implementation follows Django best practices with MVT architecture
- Enhanced functionality includes item-specific results, de    - _Requirements: All (documentation)_

## Notes

- Tasks marked with `*` are optional and can 