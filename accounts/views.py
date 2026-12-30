from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required

from .forms import SignUpForm, ProfileEditForm


# Handle user registration
def register_view(request):

    # Process submitted registration data
    if request.method == 'POST':
        form = SignUpForm(request.POST)

        # Validate and save the new user
        if form.is_valid():
            user = form.save()

            # Log in the user after successful registration
            login(request, user)

            # Redirect to the user's profile
            return redirect('accounts:profile')

    else:
        # Display an empty registration form
        form = SignUpForm()

    # Render the registration page
    return render(
        request,
        'accounts/register.html',
        {'form': form}
    )


# Display the authenticated user's profile
@login_required
def profile_view(request):
    return render(
        request,
        'accounts/profile.html',
        {'user': request.user}
    )

# Allow users to edit their own profile
@login_required
def profile_edit_view(request):
    if request.method == 'POST':
        form = ProfileEditForm(
            request.POST,
            instance=request.user
        )

        if form.is_valid():
            form.save()
            return redirect('accounts:profile')

    else:
        form = ProfileEditForm(instance=request.user)

    return render(
        request,
        'accounts/profile_edit.html',
        {'form': form}
    )