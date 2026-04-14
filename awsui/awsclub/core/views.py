from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.conf import settings
from django.core.mail import send_mail
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from .models import UserProfile, EventRegistration
from .forms import UserProfileForm

from .models import (
    TeamMember,
    Event,
    EventRegistration,
)

# ======================================================
# HOME
# ======================================================
def home(request):
    events = Event.objects.order_by('date')[:6]  # show latest 6 events
    return render(request, 'core/home.html', {
        'events': events
    })


# ======================================================
# TEAM PAGE
# ======================================================
def team_page(request, team_type):
    members = TeamMember.objects.filter(team=team_type)
    return render(request, 'core/team.html', {
        'members': members,
        'team_type': team_type
    })


# ======================================================
# EVENTS LIST
# ======================================================
def events_page(request):
    events = Event.objects.all().order_by('date')

    registered_event_ids = []
    if request.user.is_authenticated:
        registered_event_ids = EventRegistration.objects.filter(
            email=request.user.email
        ).values_list('event_id', flat=True)

    return render(request, 'core/events.html', {
        'events': events,
        'registered_event_ids': registered_event_ids
    })


# ======================================================
# EVENT REGISTRATION (LOGIN REQUIRED)
# ======================================================
@login_required(login_url='login')
def event_register(request, event_id):
    event = get_object_or_404(Event, id=event_id)

    # ❌ Registration closed or full
    if not event.is_registration_open():
        messages.error(
            request,
            "Registrations for this event are closed or seats are full."
        )
        return redirect('events')

    if request.method == "POST":
        name = request.POST.get('name')
        email = request.POST.get('email')
        branch = request.POST.get('branch')
        year = request.POST.get('year')

        # ❌ Duplicate registration check
        if EventRegistration.objects.filter(event=event, email=email).exists():
            messages.warning(
                request,
                "You have already registered for this event."
            )
            return redirect('events')

        # ✅ Save registration
        EventRegistration.objects.create(
            event=event,
            name=name,
            email=email,
            branch=branch,
            year=year
        )

        # ================= EMAIL CONFIRMATION =================
        # SMTP can be enabled later safely
        try:
            subject = f"Registration Confirmed – {event.title}"

            message = f"""
Hi {name},

🎉 Your registration is confirmed!

Event Details:
📌 Event: {event.title}
📅 Date: {event.date}
📍 Location: {event.location}

We’re excited to have you with us.

Regards,
AWS Cloud Club
"""

            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [email],
                fail_silently=True,  # prevents crash if SMTP not ready
            )
        except Exception:
            pass
        # =====================================================

        messages.success(
            request,
            f"You have successfully registered for {event.title} 🎉"
        )
        return redirect('events')

    return render(request, 'core/event_register.html', {
        'event': event
    })


# ======================================================
# USER PROFILE (STEP 4)
# ======================================================

@login_required(login_url='login')
def profile_view(request):
    profile = request.user.profile

    registrations = EventRegistration.objects.filter(
        email=request.user.email
    ).select_related('event')

    if request.method == "POST":
        form = UserProfileForm(
            request.POST,
            request.FILES,
            instance=profile
        )

        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully.")
            return redirect('profile')
    else:
        form = UserProfileForm(instance=profile)

    return render(request, 'core/profile.html', {
        'profile': profile,
        'form': form,
        'registrations': registrations
    })


# ======================================================
# SIGNUP
# ======================================================
from .forms import CustomUserCreationForm


def signup(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(
                request,
                "Account created successfully. Please login."
            )
            return redirect('login')

    else:
        form = CustomUserCreationForm()

    return render(request, 'core/auth/signup.html', {
        'form': form
    })