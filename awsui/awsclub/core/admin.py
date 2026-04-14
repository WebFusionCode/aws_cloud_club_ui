import csv
from django.http import HttpResponse
from django.contrib import admin
from .models import TeamMember, Event, EventRegistration
from .models import UserProfile


# =========================
# TEAM MEMBER ADMIN
# =========================
@admin.register(TeamMember)
class TeamMemberAdmin(admin.ModelAdmin):
    list_display = ('name', 'role', 'team', 'batch')
    list_filter = ('team', 'batch')
    search_fields = ('name', 'role')


# =========================
# EVENT REGISTRATION INLINE
# =========================
class EventRegistrationInline(admin.TabularInline):
    model = EventRegistration
    extra = 0
    readonly_fields = ('name', 'email', 'branch', 'year', 'registered_at')


# =========================
# EVENT ADMIN
# =========================
@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'date',
        'location',
        'capacity',
        'registrations_count',
        'seats_left',
    )
    search_fields = ('title', 'location')
    list_filter = ('date',)
    inlines = [EventRegistrationInline]

    def registrations_count(self, obj):
        return obj.registrations.count()

    registrations_count.short_description = "Registrations"

    def seats_left(self, obj):
        return obj.capacity - obj.registrations.count()

    seats_left.short_description = "Seats Left"


# =========================
# CSV EXPORT FUNCTION
# =========================
def export_registrations_csv(modeladmin, request, queryset):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="event_registrations.csv"'

    writer = csv.writer(response)
    writer.writerow([
        'Event',
        'Name',
        'Email',
        'Branch',
        'Year',
        'Registered At'
    ])

    for reg in queryset:
        writer.writerow([
            reg.event.title,
            reg.name,
            reg.email,
            reg.branch,
            reg.year,
            reg.registered_at,
        ])

    return response


export_registrations_csv.short_description = "Download selected registrations as CSV"


# =========================
# EVENT REGISTRATION ADMIN
# =========================
@admin.register(EventRegistration)
class EventRegistrationAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'event', 'branch', 'year', 'registered_at')
    list_filter = ('event', 'year')
    search_fields = ('name', 'email')
    actions = [export_registrations_csv]
    
@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'branch', 'year')
    search_fields = ('user__username', 'user__email')