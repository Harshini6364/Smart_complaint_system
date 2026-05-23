from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .forms import ComplaintForm
from .models import Complaint
from django.contrib.admin.views.decorators import staff_member_required
from django.core.mail import send_mail
from django.contrib.auth.models import User
from django.conf import settings

@login_required
def dashboard(request):
    return render(request, 'complaints/dashboard.html')

@login_required
def raise_complaint(request):
    if request.method == 'POST':
        form = ComplaintForm(request.POST)
        if form.is_valid():
            complaint = form.save(commit=False)
            complaint.user = request.user
            complaint.save()

            # Get cleaned data
            title = form.cleaned_data['title']
            description = form.cleaned_data['description']
            address = form.cleaned_data['address']
            category = form.cleaned_data['category']
            priority = form.cleaned_data['priority']

            # 📧 Get all admin users
            admins = User.objects.filter(is_staff=True)
            admin_emails = [admin.email for admin in admins if admin.email]

            # 📧 Send email to admins
            if admin_emails:
                send_mail(
                    subject='New Complaint Raised',
                    message=f'''
A new complaint has been raised.

Title: {title}
Description: {description}
Address: {address}
Category: {category}
Priority: {priority}

Raised By: {request.user.username}
                    ''',
                    from_email=settings.EMAIL_HOST_USER,
                    recipient_list=admin_emails,
                    fail_silently=False,
                )

            return redirect('dashboard')
    else:
        form = ComplaintForm()

    return render(request, 'complaints/raise_complaint.html', {'form': form})

@login_required
def my_complaints(request):
    complaints = Complaint.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'complaints/my_complaints.html', {'complaints': complaints})

@login_required
def delete_complaint(request, id):
    complaint = get_object_or_404(Complaint, id=id, user=request.user)

    # Allow delete only if not resolved
    if complaint.status != 'Resolved':
        complaint.delete()

    return redirect('my_complaints')

@staff_member_required
def admin_complaints(request):
    complaints = Complaint.objects.all().order_by('-created_at')
    return render(request, 'complaints/admin_complaints.html', {'complaints': complaints})

@staff_member_required
def update_status(request, id):
    complaint = Complaint.objects.get(id=id)

    if request.method == 'POST':
        status = request.POST['status']
        complaint.status = status
        complaint.save()

        # If complaint is resolved → notify user
        if status == 'Resolved':
            # 2️⃣ Email Notification
            if complaint.user.email:  # check if email exists
                send_mail(
                    subject='Complaint Resolved',
                    message=f'Hello {complaint.user.username},\n\n'
                            f'Your complaint "{complaint.title}" has been resolved successfully.\n\n'
                            f'Thank you for using our Complaint Management System.',
                    from_email=settings.EMAIL_HOST_USER,
                    recipient_list=[complaint.user.email],
                    fail_silently=False,
                )

        return redirect('admin_complaints')

    return render(request, 'complaints/update_status.html', {'complaint': complaint})
