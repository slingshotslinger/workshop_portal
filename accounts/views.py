from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import redirect, render

from .forms import ProfileUpdateForm, SignupForm, StyledAuthenticationForm, UserUpdateForm
from .models import UserProfile


def signup_view(request):
    """Register a new user account with an optional validated profile image."""
    if request.user.is_authenticated:
        return redirect('workshops:workshop_list')

    if request.method == 'POST':
        form = SignupForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save(commit=False)
            user.email = form.cleaned_data['email']
            user.first_name = form.cleaned_data['first_name']
            user.last_name = form.cleaned_data['last_name']
            user.save()

            UserProfile.objects.create(
                user=user,
                department=form.cleaned_data['department'],
                profile_image=form.cleaned_data.get('profile_image'),
            )
            login(request, user)
            messages.success(request, 'Account created successfully. Welcome to the Workshop Portal!')
            return redirect('workshops:workshop_list')
    else:
        form = SignupForm()

    feature_points = [
        'Manage workshops',
        'Submit proposals',
        'Upload profile photo',
        'Track sessions',
    ]
    return render(request, 'accounts/signup.html', {'form': form, 'feature_points': feature_points})


class PortalLoginView(LoginView):
    """Authenticate an existing user."""

    template_name = 'accounts/login.html'
    authentication_form = StyledAuthenticationForm
    redirect_authenticated_user = True

    def form_valid(self, form):
        messages.success(self.request, f'Welcome back, {form.get_user().username}!')
        return super().form_valid(form)


class PortalLogoutView(LogoutView):
    """Log out the current user via POST."""

    def dispatch(self, request, *args, **kwargs):
        if request.method == 'POST' and request.user.is_authenticated:
            messages.info(request, 'You have been logged out.')
        return super().dispatch(request, *args, **kwargs)


@login_required
def profile_view(request):
    """Allow authenticated users to view and update only their own profile and image."""
    profile, _ = UserProfile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Your profile has been updated.')
            return redirect('accounts:profile')
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileUpdateForm(instance=profile)

    return render(
        request,
        'accounts/profile.html',
        {
            'user_form': user_form,
            'profile_form': profile_form,
            'profile': profile,
        },
    )
