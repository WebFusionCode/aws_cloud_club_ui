from django.urls import path
from django.contrib.auth import views as auth_views


from .views import (
    team_page,
    events_page,
    event_register,
    signup,
    profile_view,
)

urlpatterns = [

    # ================= TEAM =================
    path('team/<str:team_type>/', team_page, name='team'),

    # ================= EVENTS =================
    path('events/', events_page, name='events'),
    path('events/register/<int:event_id>/', event_register, name='event_register'),

    # ================= AUTH =================
    path(
        'login/',
        auth_views.LoginView.as_view(
            template_name='core/auth/login.html',
            redirect_authenticated_user=True
        ),
        name='login'
    ),

    path(
        'logout/',
        auth_views.LogoutView.as_view(
            next_page='home'
        ),
        name='logout'
    ),

    path('signup/', signup, name='signup'),

    # ================= PASSWORD RESET =================
    path(
        'password-reset/',
        auth_views.PasswordResetView.as_view(
            template_name='core/auth/password_reset.html'
        ),
        name='password_reset'
    ),

    path(
        'password-reset/done/',
        auth_views.PasswordResetDoneView.as_view(
            template_name='core/auth/password_reset_done.html'
        ),
        name='password_reset_done'
    ),

    path(
        'reset/<uidb64>/<token>/',
        auth_views.PasswordResetConfirmView.as_view(
            template_name='core/auth/password_reset_confirm.html'
        ),
        name='password_reset_confirm'
    ),

    path(
        'reset/done/',
        auth_views.PasswordResetCompleteView.as_view(
            template_name='core/auth/password_reset_complete.html'
        ),
        name='password_reset_complete'
    ),

    path('profile/', profile_view, name='profile'),
]