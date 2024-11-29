from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.contrib.auth.tokens import default_token_generator
from django.contrib.sites.shortcuts import get_current_site
from django.utils.http import urlsafe_base64_encode
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import AccountDeleteForm, LoginForm, PasswordResetConfirmForm, PasswordResetForm, SignupForm
from django.contrib.auth.forms import PasswordResetForm
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.shortcuts import render, redirect
from django.contrib import messages
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.template.loader import render_to_string
from django.contrib.auth.models import User

# Helper function to send the password reset email
def send_password_reset_email(request, user):
    token = default_token_generator.make_token(user)
    uid = urlsafe_base64_encode(str(user.pk).encode('utf-8')).decode('utf-8')
    domain = get_current_site(request).domain
    protocol = "https" if request.is_secure() else "http"
    
    subject = "Password Reset Request"
    message = render_to_string('password_reset_email.html', {
        'user': user,
        'protocol': protocol,
        'domain': domain,
        'uid': uid,
        'token': token,
    })
    
    send_mail(subject, message, 'no-reply@example.com', [user.email])

# Home View
def home(request):
    return render(request, 'home.html')  # This should match the template you want to show

# Signup View
def signup(request):
    if request.method == 'POST':
        form = SignupForm(request.POST)
        try:
            if form.is_valid():
                # Save the new user
                user = form.save()
                messages.success(request, 'Signup successful! Please log in.')
                return redirect('login')
            else:
                raise ValueError("Invalid form submission. Please check your inputs.")
        except ValueError as e:
            messages.error(request, str(e))
    else:
        form = SignupForm()
    return render(request, 'signup.html', {'form': form})


# Login View

def user_login(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('home')  # or redirect to wherever you want
            else:
                form.add_error(None, 'Invalid login credentials')
    else:
        form = LoginForm()

    return render(request, 'login.html', {'form': form})
# Logout View
@login_required
def user_logout(request):
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('login')

# Password Reset View
def password_reset(request):
    if request.method == "POST":
        email = request.POST['email']
        
        try:
            user = User.objects.get(email=email)  # Fetch user by email
        except User.DoesNotExist:
            # Handle the case where the email does not exist in the system
            return render(request, 'password_reset_request.html', {'error': 'Email not found'})
        
        # Generate the uidb64 and token
        uidb64 = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)

        # Prepare email context
        context = {
            'user': user,
            'uid': uidb64,
            'token': token,
            'protocol': 'http',  # Change to 'https' if necessary
            'domain': '127.0.0.1:8000',  # Change to your actual domain
        }

        # Generate email message
        message = render_to_string('password_reset_email.html', context)
        
        # Send the email (you can replace this with the actual email sending logic)
        send_mail(
            'Password Reset Request',
            message,
            'noreply@example.com',  # From email
            [user.email],  # To email
            fail_silently=False,
        )

        return render(request, 'password_rese.html', {'message': 'We have sent you an email to reset your password.'})

    # For GET requests, render the password reset form
    return render(request, 'password_reset.html')

def password_reset_done(request):
    return render(request, 'password_reset_done.html')

# Password Reset Confirm View
def password_reset_confirm(request, uidb64, token):
    try:
        uid = urlsafe_base64_decode(uidb64).decode('utf-8')
        user = User.objects.get(pk=uid)
        if default_token_generator.check_token(user, token):
            if request.method == 'POST':
                form = PasswordResetConfirmForm(request.POST)
                if form.is_valid():
                    password = form.cleaned_data['new_password']
                    user.set_password(password)
                    user.save()
                    login(request, user)  # Log in the user after resetting the password
                    messages.success(request, 'Your password has been reset successfully.')
                    return redirect('login')
            else:
                form = PasswordResetConfirmForm()
        else:
            messages.error(request, 'The reset link is invalid or expired.')
            return redirect('password_reset')
    except (User.DoesNotExist, ValueError):
        messages.error(request, 'Invalid user or token.')
        return redirect('password_reset')

    return render(request, 'password_reset_confirm.html', {'form': form})
# Account Deletion View

@login_required
def account_delete(request):
    if request.method == 'POST':
        form = AccountDeleteForm(request.POST)
        if form.is_valid() and form.cleaned_data['confirm']:
            user = request.user
            logout(request)  # Log the user out before deleting
            user.delete()
            messages.success(request, 'Account deleted successfully.')
            return redirect('signup')
    else:
        form = AccountDeleteForm()
    return render(request, 'account_delete.html', {'form': form})
