from django.urls import path
from django.contrib.auth import views as auth_views
from .views import login_view, logout_view, signup_view, verify_otp_view

urlpatterns = [
    # Custom auth
    path('login/', login_view, name='login'),
    path('signup/', signup_view, name='signup'),
    path('logout/', logout_view, name='logout'),
    path('verify-otp/', verify_otp_view, name='verify_otp'),

    # ---------------- PASSWORD RESET FLOW ----------------
    
    # Step 1: request reset
    path(
        'password_reset/',
        auth_views.PasswordResetView.as_view(
            template_name='registration/password_reset_form.html',
            email_template_name='registration/password_reset_email.html',
            html_email_template_name='registration/password_reset_email.html',
            extra_email_context={
                'domain': '127.0.0.1:8000',
                'protocol': 'http',
            },
            success_url='/accounts/password_reset/done/',
        ),
        name='password_reset'
    ),

    # Step 2: email sent confirmation
    path(
        'password_reset/done/',
        auth_views.PasswordResetDoneView.as_view(
            template_name='registration/password_reset_done.html'
        ),
        name='password_reset_done'
    ),

    # Step 3: password reset form
    path(
        'reset/<uidb64>/<token>/',
        auth_views.PasswordResetConfirmView.as_view(
            template_name='registration/password_reset_confirm.html',
            success_url='/accounts/reset/done/'  # redirect after password updated
        ),
        name='password_reset_confirm'
    ),

    # Step 4: password reset complete
    path(
        'reset/done/',
        auth_views.PasswordResetCompleteView.as_view(
            template_name='registration/password_reset_complete.html'
        ),
        name='password_reset_complete'
    ),
]