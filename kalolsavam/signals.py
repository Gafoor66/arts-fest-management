"""
Signal handlers for automatic recalculation of scores in the Kalolsavam management system.
"""

import logging
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from kalolsavam.models import Result, Student, ItemParticipant
from kalolsavam.services import ScoreCalculator

logger = logging.getLogger(__name__)


@receiver(post_save, sender=Result)
def recalculate_on_result_save(sender, instance, **kwargs):
    """
    Recalculate student and team totals when result is saved.
    
    Args:
        sender: The Result model class
        instance: The Result instance that was saved
        **kwargs: Additional keyword arguments from the signal
    """
    try:
        ScoreCalculator.recalculate_student_total(instance.student.id)
        if instance.student.team:
            ScoreCalculator.recalculate_team_total(instance.student.team.id)
        
        logger.info(f"Recalculated scores after saving result for {instance.student.name} in {instance.item.name}")
    except Exception as e:
        logger.error(f"Error recalculating scores after result save: {e}")


@receiver(post_delete, sender=Result)
def recalculate_on_result_delete(sender, instance, **kwargs):
    """
    Recalculate student and team totals when result is deleted.
    
    Args:
        sender: The Result model class
        instance: The Result instance that was deleted
        **kwargs: Additional keyword arguments from the signal
    """
    try:
        ScoreCalculator.recalculate_student_total(instance.student.id)
        if instance.student.team:
            ScoreCalculator.recalculate_team_total(instance.student.team.id)
        
        logger.info(f"Recalculated scores after deleting result for {instance.student.name} in {instance.item.name}")
    except Exception as e:
        logger.error(f"Error recalculating scores after result delete: {e}")


@receiver(post_save, sender=Student)
def recalculate_on_team_change(sender, instance, created, **kwargs):
    """
    Recalculate team totals when student's team changes.
    
    Args:
        sender: The Student model class
        instance: The Student instance that was saved
        created: Boolean indicating if this is a new student
        **kwargs: Additional keyword arguments from the signal
    """
    if not created:  # Only for updates, not new students
        try:
            # Recalculate current team
            if instance.team:
                ScoreCalculator.recalculate_team_total(instance.team.id)
            
            # Recalculate old team if team was changed
            if hasattr(instance, '_old_team_id') and instance._old_team_id:
                ScoreCalculator.recalculate_team_total(instance._old_team_id)
            
            logger.info(f"Recalculated team scores after updating student {instance.name}")
        except Exception as e:
            logger.error(f"Error recalculating team scores after student update: {e}")


@receiver(post_save, sender=ItemParticipant)
def log_participant_addition(sender, instance, created, **kwargs):
    """
    Log when a participant is added to an item.
    
    Args:
        sender: The ItemParticipant model class
        instance: The ItemParticipant instance that was saved
        created: Boolean indicating if this is a new participant
        **kwargs: Additional keyword arguments from the signal
    """
    if created:
        logger.info(f"Student {instance.student.name} added to item {instance.item.name}")


@receiver(post_delete, sender=ItemParticipant)
def log_participant_removal(sender, instance, **kwargs):
    """
    Log when a participant is removed from an item.
    
    Args:
        sender: The ItemParticipant model class
        instance: The ItemParticipant instance that was deleted
        **kwargs: Additional keyword arguments from the signal
    """
    logger.info(f"Student {instance.student.name} removed from item {instance.item.name}")