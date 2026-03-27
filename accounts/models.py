from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone
import uuid

class User(AbstractUser):
    is_seller = models.BooleanField(default=False)
    seller_approved = models.BooleanField(default=False)
    is_blocked = models.BooleanField(default=False)
    
    # Verification fields
    email_verified = models.BooleanField(default=False)
    email_verification_token = models.CharField(max_length=255, blank=True, null=True)
    
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    phone_verified = models.BooleanField(default=False)
    
    # User relationships
    blocked_users = models.ManyToManyField('self', symmetrical=False, related_name='blocked_by', blank=True)
    
    # Reputation
    trust_score = models.IntegerField(default=100)  # starts at 100, goes down with violations
    
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.username
    
    def generate_email_verification_token(self):
        """Generate a unique token for email verification"""
        self.email_verification_token = str(uuid.uuid4())
        self.save()
        return self.email_verification_token
    
    def is_trusted(self):
        """Check if user is trusted (verified + good reputation)"""
        return self.email_verified and self.trust_score >= 80


class UserReport(models.Model):
    REASON_CHOICES = [
        ('fraud', 'Fraudulent Activity'),
        ('harassment', 'Harassment/Abuse'),
        ('inappropriate', 'Inappropriate Content'),
        ('spam', 'Spam'),
        ('other', 'Other'),
    ]
    
    reporter = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reports_made')
    reported_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reports_received')
    reason = models.CharField(max_length=50, choices=REASON_CHOICES)
    description = models.TextField()
    is_resolved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('reporter', 'reported_user', 'reason')  # prevent duplicate reports
    
    def __str__(self):
        return f"{self.reporter} reported {self.reported_user} for {self.reason}"