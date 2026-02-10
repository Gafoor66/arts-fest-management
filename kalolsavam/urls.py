from django.urls import path
from . import views

urlpatterns = [
    # Public views
    path('', views.home, name='home'),
    path('leaderboard/', views.leaderboard_view, name='leaderboard_view'),
    path('item/<int:item_id>/results/', views.item_results_view, name='item_results_view'),
    
    # Admin authentication
    path('login/', views.login_view, name='login_view'),
    path('logout/', views.logout_view, name='logout_view'),
    
    # Admin views
    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/events/', views.event_list, name='event_list'),
    path('admin/students/', views.student_list, name='student_list'),
    path('admin/participation/', views.student_participation, name='student_participation'),
    path('admin/items/', views.items_list, name='items_list'),
    path('admin/items/<int:item_id>/calling-list/', views.item_calling_list, name='item_calling_list'),
    path('admin/database/', views.view_database, name='view_database'),
    
    # Enhanced admin views for participant management and marks entry
    path('admin/items/<int:item_id>/participants/', views.item_participants_view, name='item_participants_view'),
    path('admin/items/<int:item_id>/participants/add/', views.item_participants_add, name='item_participants_add'),
    path('admin/items/<int:item_id>/participants/remove/<int:student_id>/', views.item_participants_remove, name='item_participants_remove'),
    path('admin/items/<int:item_id>/marks/', views.item_marks_entry, name='item_marks_entry'),
    path('admin/items/<int:item_id>/judge-marks/', views.item_judge_marks_entry, name='item_judge_marks_entry'),
    path('admin/leaderboard/', views.admin_leaderboard, name='admin_leaderboard'),
]
