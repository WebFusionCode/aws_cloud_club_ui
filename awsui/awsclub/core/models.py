from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User


class TeamMember(models.Model):
    TEAM_CHOICES = [
        ('aws', 'AWS Team'),
        ('tech', 'Tech Team'),
        ('event', 'Event Team'),
    ]

    BATCH_CHOICES = [
        ('2026', '2026'),
        ('2025', '2025'),
    ]

    name = models.CharField(max_length=100)
    role = models.CharField(max_length=100)
    quote = models.TextField()
    image = models.ImageField(upload_to='team/')
    team = models.CharField(max_length=10, choices=TEAM_CHOICES)
    batch = models.CharField(max_length=4, choices=BATCH_CHOICES)

    def __str__(self):
        return f"{self.name} ({self.team})"


from django.db import models
from django.utils import timezone


from django.db import models
from django.utils import timezone


from django.db import models
from django.utils import timezone


class Event(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    date = models.DateField()
    location = models.CharField(max_length=200)
    image = models.ImageField(upload_to='events/', blank=True, null=True)

    capacity = models.PositiveIntegerField(help_text="Maximum number of participants")
    registration_close_date = models.DateTimeField(
        help_text="Registrations close after this date & time"
    )

    # ================= HELPERS =================

    def seats_filled(self):
        """Total registrations"""
        return self.registrations.count()

    def seats_left(self):
        """Remaining seats"""
        remaining = self.capacity - self.seats_filled()
        return max(remaining, 0)

    def seats_filled_percentage(self):
        """Used for progress bars / analytics"""
        if self.capacity == 0:
            return 0
        return int((self.seats_filled() / self.capacity) * 100)

    def is_full(self):
        """Check if event is full"""
        return self.seats_left() == 0

    def is_registration_open(self):
        """Registration allowed only if seats available & before close date"""
        return (
            timezone.now() <= self.registration_close_date
            and not self.is_full()
        )

    def is_user_registered(self, user):
        """Check if logged-in user is already registered"""
        if not user.is_authenticated:
            return False
        return self.registrations.filter(email=user.email).exists()

    def __str__(self):
        return self.title


class EventRegistration(models.Model):
    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name="registrations"
    )
    name = models.CharField(max_length=100)
    email = models.EmailField()
    branch = models.CharField(max_length=100)
    year = models.CharField(max_length=10)
    registered_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.event.title}"
    


from django.db import models
from django.contrib.auth.models import User

class UserProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="profile"
    )

    # ---------- BASIC DETAILS ----------
    full_name = models.CharField(max_length=150, blank=True)
    enrollment_no = models.CharField(max_length=50, blank=True)   # ✅ NEW
    branch = models.CharField(max_length=100, blank=True)
    year = models.CharField(max_length=10, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    bio = models.TextField(blank=True)

    # ---------- PROFILE IMAGE ----------
    profile_image = models.ImageField(
        upload_to="profiles/",
        blank=True,
        null=True
    )

    # ---------- TIMESTAMPS ----------
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.user.username