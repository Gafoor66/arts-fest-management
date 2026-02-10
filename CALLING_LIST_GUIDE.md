# Calling List & Participant Management Guide

## 📋 Overview

The system now includes a **Calling List** feature that allows you to:
- View all participants for each item
- Print calling lists for competitions
- Track attendance with signature column
- See participant details (name, team, contact info)

---

## 🎯 Features

### 1. Items List
- View all competition items
- See participant count for each item
- Quick access to calling lists

### 2. Calling List (Printable)
- Complete list of participants for an item
- Student details (name, team, email, phone)
- Signature column for attendance
- Professional print layout
- Event and venue information

### 3. Print-Optimized
- Clean print layout
- Hides unnecessary elements when printing
- Includes signature lines for officials
- Shows only relevant information

---

## 🚀 How to Use

### View Items & Participants

1. **Login as Admin**
   - Go to: http://127.0.0.1:8000/login/
   - Use admin credentials

2. **Access Items List**
   - From Admin Dashboard, click "Items & Calling Lists"
   - Or go directly to: http://127.0.0.1:8000/admin/items/

3. **View Participant Count**
   - See how many students registered for each item
   - Items are organized by event

### Generate Calling List

1. **Select an Item**
   - From Items List, click "View Calling List" for any item

2. **Review Participant Details**
   - See complete list of participants
   - View student names, teams, and contact info
   - Check marks/grades if already entered

3. **Print the List**
   - Click "Print Calling List" button
   - Or use Ctrl+P (Windows) / Cmd+P (Mac)
   - Select your printer
   - Click Print

---

## 📄 Calling List Contents

### Header Information:
- Event name
- Item name
- Date and venue
- Maximum points
- Total participant count

### Participant Table:
| Column | Description |
|--------|-------------|
| **Sl. No.** | Serial number |
| **Student Name** | Full name of participant |
| **Team** | Team name |
| **Email** | Contact email |
| **Phone** | Contact phone |
| **Signature** | For attendance marking |

### Footer (Print Only):
- Signature lines for:
  - Coordinator
  - Judge
  - Organizer

---

## 🖨️ Print Features

### What's Included in Print:
✅ Event and item details
✅ Participant information
✅ Signature column
✅ Official signature lines
✅ Professional formatting

### What's Hidden in Print:
❌ Navigation buttons
❌ Marks/grades (for blank calling lists)
❌ Action buttons
❌ Instructions

---

## 💡 Use Cases

### 1. Before Competition
**Purpose:** Roll call and attendance

**Steps:**
1. Print calling list before the event
2. Use signature column for attendance
3. Verify all participants are present

### 2. During Competition
**Purpose:** Track participants

**Steps:**
1. Keep printed list with you
2. Mark attendance as students arrive
3. Call students in order

### 3. After Competition
**Purpose:** Enter results

**Steps:**
1. Use the list to enter marks for each student
2. Go to Django Admin → Results
3. Add marks for each participant
4. System calculates grades automatically

---

## 📊 Workflow Example

### Complete Competition Workflow:

**Before Event:**
1. Admin creates event and items
2. Students register and get assigned to items
3. Admin prints calling list

**During Event:**
4. Use calling list for roll call
5. Mark attendance in signature column
6. Conduct competition

**After Event:**
7. Admin enters marks (out of 100)
8. System calculates grades and points
9. Student and team totals update automatically
10. Leaderboard updates in real-time

---

## 🔗 Quick Access URLs

| Feature | URL |
|---------|-----|
| **Items List** | http://127.0.0.1:8000/admin/items/ |
| **Admin Dashboard** | http://127.0.0.1:8000/admin/dashboard/ |
| **Add Result** | http://127.0.0.1:8000/django-admin/kalolsavam/result/add/ |
| **Student Participation** | http://127.0.0.1:8000/admin/participation/ |

---

## 📝 Tips & Best Practices

### For Calling Lists:
1. **Print in advance** - Print lists before the event day
2. **Bring extras** - Print 2-3 copies for backup
3. **Use clipboard** - Attach to clipboard for easy handling
4. **Mark clearly** - Use checkmarks or signatures for attendance

### For Result Entry:
1. **Enter marks promptly** - Add results soon after competition
2. **Double-check** - Verify marks before saving
3. **Use decimal points** - System accepts decimal marks (e.g., 85.5)
4. **Let system calculate** - Don't manually enter grades/points

### For Organization:
1. **Group by event** - Print all items for an event together
2. **Label clearly** - Write event name on each printout
3. **Keep records** - File printed lists for reference
4. **Update regularly** - Check for new registrations before printing

---

## 🎓 Example Calling List

```
KALOLSAVAM MANAGEMENT SYSTEM
Calling List - Participants

Event: Annual Kalolsavam 2024
Item: Classical Dance
Date: 2024-03-15
Venue: Main Auditorium
Max Points: 100
Total Participants: 15

Sl. No. | Student Name    | Team      | Email              | Phone      | Signature
--------|-----------------|-----------|--------------------|-----------|-----------
1       | John Doe        | Red Team  | john@example.com   | 1234567890| __________
2       | Jane Smith      | Blue Team | jane@example.com   | 0987654321| __________
...

_______________________    _______________________    _______________________
     Coordinator                   Judge                    Organizer
```

---

## ✅ Features Summary

- ✅ View all items with participant counts
- ✅ Generate calling lists for any item
- ✅ Print-optimized layout
- ✅ Participant details included
- ✅ Signature column for attendance
- ✅ Official signature lines
- ✅ Professional formatting
- ✅ Easy navigation
- ✅ Quick access from dashboard

---

## 🆘 Troubleshooting

**Q: Calling list is empty?**
A: Make sure students have been assigned results for that item. Add results via Django Admin.

**Q: Print layout looks wrong?**
A: Use the "Print Calling List" button instead of browser's print. It applies special formatting.

**Q: Can't see marks/grades in print?**
A: This is intentional. Marks are hidden in print for blank calling lists. They're visible on screen.

**Q: How to add participants to an item?**
A: Go to Django Admin → Results → Add Result. Select student and item.

---

**Your Kalolsavam Management System now has complete calling list functionality!** 🎉

