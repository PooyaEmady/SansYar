from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required

from .forms import SignUpForm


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
