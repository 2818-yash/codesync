# 



import json
import os
import shutil
from django.utils import timezone

from datetime import timedelta

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from django.core.exceptions import ValidationError

from .models import (
    Room, User, UserRoomHistory, PhotoShare,
    validate_file_extension, validate_file_size, file_lifetime_label,
)
from .utils import send_signup_email, send_login_email, send_share_email
from django.core.cache import cache
from django.core.validators import validate_email
import re


# ── Home ─────────────────────────────────────────────────────────────────────

def home(request):
    return render(request, 'home.html')


# ── Room ─────────────────────────────────────────────────────────────────────

def create_room(request):
    """Creates a new room and redirects to it."""
    room = Room.objects.create()
    return redirect('editor', room_code=room.room_code)


def open_code(request, room_code):
    """
    Single entry point for every share link: domain/ABC-123/
    Works for code rooms AND shared files (image, pdf, zip, ...).
    Accepts lowercase or missing dash too (abc123 -> ABC-123).
    """
    raw  = room_code.upper().replace('-', '')
    code = f"{raw[:3]}-{raw[3:]}"

    if Room.objects.filter(room_code=code).exists():
        return editor_view(request, code)
    if PhotoShare.objects.filter(photo_code=code).exists():
        return photo_view(request, code)
    return render(request, '404.html', status=404)


def editor_view(request, room_code):
    """Main editor page. Records history if user is logged in."""
    room = get_object_or_404(Room, room_code=room_code)

    # Save to history for logged-in users
    if request.user.is_authenticated:
        UserRoomHistory.record(request.user, room)

    context = {
        'room': room,
        'language_choices': Room.LANGUAGE_CHOICES,
        'room_url': request.build_absolute_uri(),
        'user_authenticated': request.user.is_authenticated,
        'username': request.user.username if request.user.is_authenticated else '',
    }
    return render(request, 'editor.html', context)


# ── Auth — Signup ─────────────────────────────────────────────────────────────

@require_POST
def signup_view(request):
    try:
        data     = json.loads(request.body)
        email    = data.get('email', '').strip().lower()
        username = data.get('username', '').strip()
        password = data.get('password', '')

        if not email or not username or not password:
            return JsonResponse({'success': False, 'error': 'All fields are required.'}, status=400)

        if len(password) < 6:
            return JsonResponse({'success': False, 'error': 'Password must be at least 6 characters.'}, status=400)

        if User.objects.filter(email=email).exists():
            return JsonResponse({'success': False, 'error': 'Email already registered.'}, status=400)

        if User.objects.filter(username=username).exists():
            return JsonResponse({'success': False, 'error': 'Username already taken.'}, status=400)

        user = User.objects.create_user(email=email, username=username, password=password)
        login(request, user)

        try:
            send_signup_email(user)
        except Exception as e:
            print("Signup Email Error:", e)

        return JsonResponse({
            'success': True,
            'username': user.username
        })

    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


# ── Auth — Login ──────────────────────────────────────────────────────────────

@require_POST
def login_view(request):
    try:
        data     = json.loads(request.body)
        email    = data.get('email', '').strip().lower()
        password = data.get('password', '')

        if not email or not password:
            return JsonResponse({'success': False, 'error': 'Email and password are required.'}, status=400)

        user = authenticate(request, username=email, password=password)
        if user is None:
            return JsonResponse({'success': False, 'error': 'Invalid email or password.'}, status=401)

        login(request, user)

        try:
            send_login_email(user)
        except Exception as e:
            print("Login Email Error:", e)

        return JsonResponse({
            "success": True,
            "username": user.username
        })

    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


# ── Auth — Logout ─────────────────────────────────────────────────────────────

def logout_view(request):
    logout(request)
    return JsonResponse({'success': True})


# ── History API ───────────────────────────────────────────────────────────────

def history_view(request):
    """Returns logged-in user's last 5 room sessions as JSON."""
    if not request.user.is_authenticated:
        return JsonResponse({'success': False, 'error': 'Not logged in.'}, status=401)

    entries = UserRoomHistory.objects.filter(user=request.user).order_by('-visited_at')[:5]

    data = [
        {
            'room_code':       e.room_code,
            'language':        e.language,
            'content_snippet': e.content_snippet,
            'visited_at':      e.visited_at.strftime('%d %b %Y, %H:%M'),
        }
        for e in entries
    ]

    return JsonResponse({'success': True, 'history': data})


def error_404(request, exception):
    return render(request, '404.html', status=404)

# ── File / Photo sharing ──────────────────────────────────────────────────────
# Originally images-only ("share_photo" / "upload_photo" / "photo_view").
# Now supports images, PDF, Word, Excel, and ZIP — same upload -> code -> link flow.

def share_photo(request):
    """Renders the upload page. Template now shows allowed types: images, pdf, docx, xlsx, zip."""
    return render(request, "share_photo.html", {
        "max_upload_mb": 250,
        "allowed_extensions": ".jpg, .jpeg, .png, .gif, .webp, .pdf, .doc, .docx, .xls, .xlsx, .zip",
    })
def photo_view(request, photo_code):
    photo = get_object_or_404(PhotoShare, photo_code=photo_code)

    # Expiry counts from upload time (not from first open)
    expiry_time = photo.expires_at

    if timezone.now() >= expiry_time:
        try:
            if photo.image:
                photo.image.delete(save=False)
        except Exception:
            pass

        photo.delete()

        return render(request, "expired.html")

    remaining = int((expiry_time - timezone.now()).total_seconds())

    return render(
        request,
        "photo_view.html",
        {
            "photo": photo,
            "remaining": remaining,
            "expiry_time": expiry_time,
        },
    )
@csrf_exempt
@require_POST
def upload_photo(request):
    """
    Handles upload for images AND documents (pdf/doc/docx/xls/xlsx/zip).
    Validation (extension + 250MB size limit) happens on the model field,
    so we just need to catch ValidationError here and return a clean message.
    """
    try:
        uploaded_file = request.FILES.get("image")  # field name kept as "image" for frontend compatibility

        if not uploaded_file:
            return JsonResponse({
                "success": False,
                "error": "No file selected."
            }, status=400)

        # Run validators explicitly so we get a clean error message before hitting the DB
        try:
            validate_file_extension(uploaded_file)
            validate_file_size(uploaded_file)
        except ValidationError as ve:
            return JsonResponse({
                "success": False,
                "error": ve.messages[0] if hasattr(ve, 'messages') else str(ve)
            }, status=400)

        # Free hosting has no scheduled jobs, so clear out expired files whenever someone uploads
        try:
            PhotoShare.delete_expired()
        except Exception as e:
            print("Cleanup Error:", e)

        photo = PhotoShare.objects.create(image=uploaded_file)

        return JsonResponse({
            "success": True,
            "url": request.build_absolute_uri(f"/{photo.photo_code}/"),
            "filename": photo.original_filename,
            "kind": photo.file_kind,
        })

    except Exception as e:
        import traceback
        traceback.print_exc()

        return JsonResponse({
            "success": False,
            "error": str(e)
        }, status=500)


from django.utils import timezone
from datetime import timedelta

def cleanup_files_view(request):
    """
    Delete only expired shared files.
    """

    if request.method == "POST":

        from .models import file_lifetime
        expired = PhotoShare.objects.filter(
            created_at__lt=timezone.now() - file_lifetime()
        )

        deleted_count = 0
        freed_bytes = 0
        errors = []

        for entry in expired:

            freed_bytes += entry.file_size or 0

            try:
                if entry.image:
                    entry.image.delete(save=False)
            except Exception as e:
                errors.append(f"{entry.photo_code}: {e}")

            entry.delete()
            deleted_count += 1

        return JsonResponse({
            "success": True,
            "deleted_count": deleted_count,
            "freed_mb": round(freed_bytes / (1024 * 1024), 2),
            "errors": errors,
        })

    total_count = PhotoShare.objects.count()
    total_bytes = sum(p.file_size or 0 for p in PhotoShare.objects.all())

    return render(request, "cleanup_files.html", {
        "total_count": total_count,
        "total_mb": round(total_bytes / (1024 * 1024), 2),
    })



# ── Share by Email ────────────────────────────────────────────────────────────
# One endpoint for both: shared files (image/pdf/zip...) and live code rooms.

MAX_RECIPIENTS      = 5
MAX_SENDS_PER_HOUR  = 10   # per IP address, to stop people using this to spam


def _human_size(n):
    if n < 1024 * 1024:
        return f"{max(1, round(n / 1024))} KB"
    return f"{n / (1024 * 1024):.1f} MB"


@require_POST
def send_share_email_view(request):
    try:
        data = json.loads(request.body or '{}')
    except ValueError:
        return JsonResponse({'success': False, 'error': 'Bad request.'}, status=400)

    # ── Rate limit ──
    ip = (request.META.get('HTTP_X_FORWARDED_FOR', '').split(',')[0].strip()
          or request.META.get('REMOTE_ADDR', ''))
    rl_key = f'share_email_{ip}'
    sent_count = cache.get(rl_key, 0)
    if sent_count >= MAX_SENDS_PER_HOUR:
        return JsonResponse({'success': False, 'error': 'Too many emails sent. Try again in an hour.'}, status=429)

    # ── Recipients ──
    emails = [e.strip().lower() for e in re.split(r'[,\s;]+', data.get('emails', '')) if e.strip()]
    emails = list(dict.fromkeys(emails))  # remove duplicates, keep order
    if not emails:
        return JsonResponse({'success': False, 'error': 'Type at least one email address.'}, status=400)
    if len(emails) > MAX_RECIPIENTS:
        return JsonResponse({'success': False, 'error': f'You can send to {MAX_RECIPIENTS} people at a time.'}, status=400)
    for e in emails:
        try:
            validate_email(e)
        except ValidationError:
            return JsonResponse({'success': False, 'error': f'"{e}" is not a valid email address.'}, status=400)

    sender_name = (data.get('name') or '').strip()[:60]
    message     = (data.get('message') or '').strip()[:500]
    reply_to, confirm_to = None, None
    if request.user.is_authenticated:
        sender_name = sender_name or request.user.username
        reply_to    = [request.user.email]
        confirm_to  = request.user.email

    # ── What is being shared? ──
    raw  = (data.get('code') or '').upper().replace('-', '').strip()
    code = f"{raw[:3]}-{raw[3:]}"
    link = request.build_absolute_uri(f'/{code}/')

    room  = Room.objects.filter(room_code=code).first()
    photo = None if room else PhotoShare.objects.filter(photo_code=code).first()

    if room:
        title   = 'a live code room'
        details = [('Type', 'Live code editor'), ('Language', room.get_language_display())]
        expiry_text = 'Anyone with this code can view and edit the code in real time.'
    elif photo:
        expires_at = photo.expires_at
        if timezone.now() >= expires_at:
            return JsonResponse({'success': False, 'error': 'This file has expired.'}, status=410)
        title   = 'a file'
        details = [('File', photo.original_filename or 'file'),
                   ('Size', _human_size(photo.file_size or 0))]
        expiry_text = ('Available until '
                       + timezone.localtime(expires_at).strftime('%A %d %B %Y, %I:%M %p')
                       + f' (IST). Files are deleted automatically {file_lifetime_label()} after upload.')
    else:
        return JsonResponse({'success': False, 'error': 'Code not found.'}, status=404)

    try:
        send_share_email(
            recipients=emails, code=code, link=link, title=title, details=details,
            sender_name=sender_name, message=message, expiry_text=expiry_text,
            reply_to=reply_to, confirm_to_email=confirm_to,
        )
    except Exception as e:
        print('Share Email Error:', e)
        return JsonResponse({'success': False, 'error': 'Could not send the email right now. Try again.'}, status=502)

    cache.set(rl_key, sent_count + 1, 60 * 60)
    return JsonResponse({'success': True, 'sent_to': emails, 'confirmation': bool(confirm_to)})


# ── Health check ──────────────────────────────────────────────────────────────
# GET /health/  ->  200 {"status": "ok", ...} when the app and database work,
#                   503 {"status": "error", ...} when the database is down.
# Use it as Render's "Health Check Path" or with an uptime monitor.

from django.db import connection
from django.views.decorators.http import require_GET
from django.views.decorators.cache import never_cache
import time


@never_cache
@require_GET
def health_view(request):
    started = time.monotonic()
    checks = {}

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
        checks["database"] = "ok"
    except Exception:
        checks["database"] = "error"

    healthy = all(v == "ok" for v in checks.values())
    return JsonResponse(
        {
            "status": "ok" if healthy else "error",
            "checks": checks,
            "time": timezone.now().isoformat(),
            "response_ms": round((time.monotonic() - started) * 1000, 1),
        },
        status=200 if healthy else 503,
    )


# ── Serve shared files (download + image preview) ─────────────────────────────
# Render has no Nginx and Django doesn't serve /media/ when DEBUG=False,
# so files are sent through these views instead:
#   /ABC-123/download/  -> download with the original file name
#   /ABC-123/raw/       -> image shown inside the page (images only)
# On cloud storage (Backblaze B2) they just redirect to a short-lived signed link.

from django.http import FileResponse, Http404


def _normalize_code(code):
    raw = code.replace('-', '')
    if re.fullmatch(r'[A-Za-z]{3}\d{3}', raw):
        return f"{raw[:3].upper()}-{raw[3:]}"
    return code.lower()          # old 8-character file codes


def _live_photo_or_none(code):
    """Return the PhotoShare if it exists, isn't expired and its file is still there."""
    photo = get_object_or_404(PhotoShare, photo_code=_normalize_code(code))
    if timezone.now() >= photo.expires_at:
        try:
            if photo.image:
                photo.image.delete(save=False)
        except Exception:
            pass
        photo.delete()
        return None
    try:
        if not photo.image or not photo.image.storage.exists(photo.image.name):
            return None
    except Exception:
        return None
    return photo


def _is_cloud_storage(storage):
    return hasattr(storage, 'bucket_name')


def shared_file_download(request, code):
    photo = _live_photo_or_none(code)
    if photo is None:
        return render(request, 'expired.html', status=410)
    if _is_cloud_storage(photo.image.storage):
        return redirect(photo.download_url)
    return FileResponse(
        photo.image.open('rb'),
        as_attachment=True,
        filename=photo.original_filename or os.path.basename(photo.image.name),
    )


def shared_file_raw(request, code):
    photo = _live_photo_or_none(code)
    if photo is None or not photo.is_image:
        raise Http404
    if _is_cloud_storage(photo.image.storage):
        return redirect(photo.image.url)
    return FileResponse(photo.image.open('rb'))