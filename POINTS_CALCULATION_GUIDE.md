# Points Calculation System - Arts Fest

## Overview
The new points calculation system awards points based on **both grade AND rank position**, with special handling for team events.

## Key Features

### 1. **Rank-Based Points Within Same Grade**
- If multiple participants get the same grade, points vary by rank
- Better rank = more points within the same grade
- Example: Two students with grade A (80-89 marks):
  - Rank 1 with 89 marks: 9.0 points
  - Rank 2 with 85 marks: 8.5 points

### 2. **Team Events Get Double Points**
- Individual events: Max 10 points
- Team events: Max 20 points
- All calculations are doubled for team events

### 3. **Grade-Based Base Points**

| Grade | Marks Range | Base Points | Min Points | Team Event Points |
|-------|-------------|-------------|------------|-------------------|
| A+    | 90-100      | 10          | 9          | 20 (18-20)       |
| A     | 80-89       | 9           | 8          | 18 (16-18)       |
| B+    | 70-79       | 8           | 7          | 16 (14-16)       |
| B     | 60-69       | 7           | 6          | 14 (12-14)       |
| C     | 50-59       | 6           | 5          | 12 (10-12)       |
| D     | 40-49       | 5           | 4          | 10 (8-10)        |
| E     | 30-39       | 4           | 3          | 8 (6-8)          |
| F     | 0-29        | 0           | 0          | 0                |

## How Points Are Calculated

### Step 1: Determine Grade from Marks
```
Marks 85 → Grade A (80-89 range)
```

### Step 2: Assign Rank Based on Marks
```
All participants sorted by marks (highest first)
Same marks = same rank
```

### Step 3: Calculate Points Within Grade
```
If multiple people have same grade:
- Find position within that grade group
- Distribute points between min and max for that grade
- Better rank gets more points

Example with 3 people having grade A:
- Rank 1 (89 marks): 9.0 points
- Rank 2 (85 marks): 8.5 points  
- Rank 3 (82 marks): 8.0 points
```

### Step 4: Double for Team Events
```
If item.is_team_event = True:
  final_points = calculated_points × 2
```

## Examples

### Example 1: Individual Event (Solo Singing)
```
Participant A: 92 marks → Grade A+, Rank 1 → 10 points
Participant B: 88 marks → Grade A, Rank 2 → 9 points
Participant C: 85 marks → Grade A, Rank 3 → 8.5 points
Participant D: 82 marks → Grade A, Rank 4 → 8 points
```

### Example 2: Team Event (Group Dance)
```
Team A: 95 marks → Grade A+, Rank 1 → 10 × 2 = 20 points
Team B: 90 marks → Grade A+, Rank 2 → 9.5 × 2 = 19 points
Team C: 87 marks → Grade A, Rank 3 → 9 × 2 = 18 points
Team D: 84 marks → Grade A, Rank 4 → 8.5 × 2 = 17 points
```

### Example 3: Same Grade, Different Ranks
```
Individual Event - 4 participants with grade B+:
- Rank 1 (79 marks): 8.0 points
- Rank 2 (76 marks): 7.67 points
- Rank 3 (73 marks): 7.33 points
- Rank 4 (71 marks): 7.0 points
```

## Setting Up Team Events

### In Django Admin:
1. Go to Items
2. Edit an item
3. Check the "Is team event" checkbox
4. Save

### Programmatically:
```python
item = Item.objects.get(name="Group Dance")
item.is_team_event = True
item.save()
```

## Benefits

### ✅ Fair Competition
- Rewards both grade achievement AND competitive ranking
- No two participants with different ranks get exactly the same points

### ✅ Team Recognition
- Team events get double points (max 20)
- Encourages team participation

### ✅ Automatic Calculation
- System automatically calculates everything
- No manual point assignment needed

### ✅ Transparent
- Clear formula based on marks and rank
- Easy to understand and verify

## Technical Details

### Calculation Formula
```python
# For each grade range (e.g., A = 80-89):
base_points = 9  # Maximum for grade A
min_points = 8   # Minimum for grade A

# Find position within same grade group
position_in_grade = count of people with same grade and better rank

# Calculate points
points_range = base_points - min_points
points_decrement = points_range / total_with_same_grade
calculated_points = base_points - (points_decrement × (position_in_grade - 1))

# Double for team events
if is_team_event:
    final_points = calculated_points × 2
```

### Database Fields
- `Item.is_team_event` (Boolean): Marks if item is a team event
- `Result.marks` (Decimal): Marks out of 100
- `Result.grade` (String): Calculated grade (A+, A, B+, etc.)
- `Result.rank` (Integer): Position based on marks
- `Result.points` (Decimal): Final calculated points

## Migration Applied
```
Migration: 0006_item_is_team_event
- Added is_team_event field to Item model
- Default: False (individual events)
```

## Usage in System

### Marks Entry
1. Admin enters marks for all participants
2. System automatically:
   - Assigns ranks based on marks
   - Calculates grades from marks
   - Calculates points from grade + rank
   - Doubles points if team event
   - Updates student and team totals

### Leaderboard
- Student points = sum of all their result points
- Team points = sum of all member points
- Rankings updated automatically

---

**System Status**: ✅ Active and Running
**Server**: http://127.0.0.1:8000/
**Admin Login**: `admin` / `admin123`
