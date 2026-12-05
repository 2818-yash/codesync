# # from django.db import models
# # from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
# # import random
# # import string
# # import uuid


# # # ── Room code generator ──────────────────────────────────────────────────────

# # def generate_room_code():
# #     return ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))


# # # ── Custom User ──────────────────────────────────────────────────────────────

# # class UserManager(BaseUserManager):
# #     def create_user(self, email, username, password=None):
# #         if not email:
# #             raise ValueError('Email is required')
# #         if not username:
# #             raise ValueError('Username is required')
# #         user = self.model(
# #             email=self.normalize_email(email),
# #             username=username,
# #         )
# #         user.set_password(password)
# #         user.save(using=self._db)
# #         return user

# #     def create_superuser(self, email, username, password=None):
# #         user = self.create_user(email, username, password)
# #         user.is_staff = True
# #         user.is_superuser = True
# #         user.save(using=self._db)
# #         return user


# # class User(AbstractBaseUser, PermissionsMixin):
# #     email       = models.EmailField(unique=True)
# #     username    = models.CharField(max_length=50, unique=True)
# #     is_active   = models.BooleanField(default=True)
# #     is_staff    = models.BooleanField(default=False)
# #     created_at  = models.DateTimeField(auto_now_add=True)

# #     objects = UserManager()

# #     USERNAME_FIELD  = 'email'
# #     REQUIRED_FIELDS = ['username']

# #     def __str__(self):
# #         return self.username


# # # ── Room ─────────────────────────────────────────────────────────────────────

# # class Room(models.Model):
# #     LANGUAGE_CHOICES = [
# #         ('python',      'Python'),
# #         ('javascript',  'JavaScript'),
# #         ('java',        'Java'),
# #         ('cpp',         'C++'),
# #         ('c',           'C'),
# #         ('typescript',  'TypeScript'),
# #         ('html',        'HTML'),
# #         ('css',         'CSS'),
# #         ('php',         'PHP'),
# #         ('ruby',        'Ruby'),
# #         ('go',          'Go'),
# #         ('rust',        'Rust'),
# #         ('sql',         'SQL'),
# #         ('bash',        'Bash'),
# #         ('plaintext',   'Plain Text'),
# #     ]

# #     room_code    = models.CharField(max_length=20, unique=True, default=generate_room_code)
# #     title        = models.CharField(max_length=200, default='Untitled')
# #     language     = models.CharField(max_length=50, choices=LANGUAGE_CHOICES, default='javascript')
# #     content      = models.TextField(blank=True, default='')
# #     created_at   = models.DateTimeField(auto_now_add=True)
# #     updated_at   = models.DateTimeField(auto_now=True)
# #     active_users = models.IntegerField(default=0)

# #     def __str__(self):
# #         return f"{self.room_code} ({self.language})"


# # # ── User Room History (last 5 per user) ──────────────────────────────────────

# # class UserRoomHistory(models.Model):
# #     user         = models.ForeignKey(User, on_delete=models.CASCADE, related_name='history')
# #     room_code    = models.CharField(max_length=20)
# #     language     = models.CharField(max_length=50, default='javascript')
# #     # Store only first 300 chars as a snippet preview
# #     content_snippet = models.TextField(blank=True, default='')
# #     visited_at   = models.DateTimeField(auto_now=True)

# #     class Meta:
# #         ordering = ['-visited_at']
# #         unique_together = ('user', 'room_code')   # one row per user+room, updated on revisit

# #     def __str__(self):
# #         return f"{self.user.username} → {self.room_code}"

# #     @classmethod
# #     def record(cls, user, room):
# #         """
# #         Upsert history entry for this user+room.
# #         After saving, delete any entries beyond the 5 most recent.
# #         """
# #         snippet = (room.content or '')[:300]

# #         obj, _ = cls.objects.update_or_create(
# #             user=user,
# #             room_code=room.room_code,
# #             defaults={
# #                 'language': room.language,
# #                 'content_snippet': snippet,
# #             }
# #         )

# #         # Keep only 5 most recent — delete the rest
# #         recent_ids = (
# #             cls.objects
# #             .filter(user=user)
# #             .order_by('-visited_at')
# #             .values_list('id', flat=True)[:5]
# #         )
# #         cls.objects.filter(user=user).exclude(id__in=list(recent_ids)).delete()
        
        
        
# # class PhotoShare(models.Model):

# #     photo_code = models.CharField(
# #         max_length=8,
# #         unique=True,
# #         editable=False
# #     )

# #     image = models.ImageField(upload_to="photos/")

# #     created_at = models.DateTimeField(auto_now_add=True)

# #     def save(self,*args,**kwargs):

# #         if not self.photo_code:
# #             self.photo_code=str(uuid.uuid4())[:8]

# #         super().save(*args,**kwargs)



# from django.db import models
# from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
# from django.core.exceptions import ValidationError
# import random
# import string
# import uuid
# import os


# # ── Room code generator ──────────────────────────────────────────────────────

# def generate_room_code():
#     """
#     One simple code format for everything (code rooms AND shared files): ABC-123.
#     Checks both tables so a room and a file never get the same code.
#     (Name kept as generate_room_code because migration 0001 points to it.)
#     """
#     while True:
#         letters = ''.join(random.choices(string.ascii_uppercase, k=3))
#         digits  = ''.join(random.choices(string.digits, k=3))
#         code = f"{letters}-{digits}"
#         if not Room.objects.filter(room_code=code).exists() and \
#            not PhotoShare.objects.filter(photo_code=code).exists():
#             return code


# # ── Custom User ──────────────────────────────────────────────────────────────

# class UserManager(BaseUserManager):
#     def create_user(self, email, username, password=None):
#         if not email:
#             raise ValueError('Email is required')
#         if not username:
#             raise ValueError('Username is required')
#         user = self.model(
#             email=self.normalize_email(email),
#             username=username,
#         )
#         user.set_password(password)
#         user.save(using=self._db)
#         return user

#     def create_superuser(self, email, username, password=None):
#         user = self.create_user(email, username, password)
#         user.is_staff = True
#         user.is_superuser = True
#         user.save(using=self._db)
#         return user


# class User(AbstractBaseUser, PermissionsMixin):
#     email       = models.EmailField(unique=True)
#     username    = models.CharField(max_length=50, unique=True)
#     is_active   = models.BooleanField(default=True)
#     is_staff    = models.BooleanField(default=False)
#     created_at  = models.DateTimeField(auto_now_add=True)

#     objects = UserManager()

#     USERNAME_FIELD  = 'email'
#     REQUIRED_FIELDS = ['username']

#     def __str__(self):
#         return self.username


# # ── Room ─────────────────────────────────────────────────────────────────────

# class Room(models.Model):
#     LANGUAGE_CHOICES = [
#         ('python',      'Python'),
#         ('javascript',  'JavaScript'),
#         ('java',        'Java'),
#         ('cpp',         'C++'),
#         ('c',           'C'),
#         ('typescript',  'TypeScript'),
#         ('html',        'HTML'),
#         ('css',         'CSS'),
#         ('php',         'PHP'),
#         ('ruby',        'Ruby'),
#         ('go',          'Go'),
#         ('rust',        'Rust'),
#         ('sql',         'SQL'),
#         ('bash',        'Bash'),
#         ('plaintext',   'Plain Text'),
#     ]

#     room_code    = models.CharField(max_length=20, unique=True, default=generate_room_code)
#     title        = models.CharField(max_length=200, default='Untitled')
#     language     = models.CharField(max_length=50, choices=LANGUAGE_CHOICES, default='javascript')
#     content      = models.TextField(blank=True, default='')
#     created_at   = models.DateTimeField(auto_now_add=True)
#     updated_at   = models.DateTimeField(auto_now=True)
#     active_users = models.IntegerField(default=0)

#     def __str__(self):
#         return f"{self.room_code} ({self.language})"


# # ── User Room History (last 5 per user) ──────────────────────────────────────

# class UserRoomHistory(models.Model):
#     user         = models.ForeignKey(User, on_delete=models.CASCADE, related_name='history')
#     room_code    = models.CharField(max_length=20)
#     language     = models.CharField(max_length=50, default='javascript')
#     # Store only first 300 chars as a snippet preview
#     content_snippet = models.TextField(blank=True, default='')
#     visited_at   = models.DateTimeField(auto_now=True)

#     class Meta:
#         ordering = ['-visited_at']
#         unique_together = ('user', 'room_code')   # one row per user+room, updated on revisit

#     def __str__(self):
#         return f"{self.user.username} → {self.room_code}"

#     @classmethod
#     def record(cls, user, room):
#         """
#         Upsert history entry for this user+room.
#         After saving, delete any entries beyond the 5 most recent.
#         """
#         snippet = (room.content or '')[:300]

#         obj, _ = cls.objects.update_or_create(
#             user=user,
#             room_code=room.room_code,
#             defaults={
#                 'language': room.language,
#                 'content_snippet': snippet,
#             }
#         )

#         # Keep only 5 most recent — delete the rest
#         recent_ids = (
#             cls.objects
#             .filter(user=user)
#             .order_by('-visited_at')
#             .values_list('id', flat=True)[:5]
#         )
#         cls.objects.filter(user=user).exclude(id__in=list(recent_ids)).delete()


# # ── PhotoShare (now generic FileShare: images, zip, docx, xlsx, pdf) ─────────

# # Allowed extensions -> rough "kind" bucket, used for icon/preview logic in templates
# ALLOWED_EXTENSIONS = {
#     # images
#     '.jpg':  'image',
#     '.jpeg': 'image',
#     '.png':  'image',
#     '.gif':  'image',
#     '.webp': 'image',
#     # documents
#     '.pdf':  'pdf',
#     '.doc':  'doc',
#     '.docx': 'doc',
#     '.xls':  'excel',
#     '.xlsx': 'excel',
#     # archives
#     '.zip':  'zip',
# }

# MAX_UPLOAD_SIZE_BYTES = 250 * 1024 * 1024  # 250 MB


# def validate_file_extension(value):
#     ext = os.path.splitext(value.name)[1].lower()
#     if ext not in ALLOWED_EXTENSIONS:
#         allowed = ', '.join(sorted(ALLOWED_EXTENSIONS.keys()))
#         raise ValidationError(f'Unsupported file type "{ext}". Allowed: {allowed}')


# def validate_file_size(value):
#     if value.size > MAX_UPLOAD_SIZE_BYTES:
#         raise ValidationError(
#             f'File too large ({value.size / (1024*1024):.1f} MB). Max allowed is 250 MB.'
#         )


# def upload_to_path(instance, filename):
#     # keep original filename but namespace under photos/<photo_code-ish>/ to avoid collisions
#     return f"shared_files/{uuid.uuid4().hex[:12]}_{filename}"


# class PhotoShare(models.Model):
#     """
#     Originally images-only. Extended to support general file sharing:
#     images, PDF, Word (.doc/.docx), Excel (.xls/.xlsx), and .zip archives.
#     Same "upload → get code → share link" flow as before.
    
    
    
#     """
    
    
#     first_opened_at = models.DateTimeField(null=True, blank=True)

#     photo_code = models.CharField(
#         max_length=8,
#         unique=True,
#         editable=False
#     )

#     image = models.FileField(
#         upload_to=upload_to_path,
#         validators=[validate_file_extension, validate_file_size],
#     )

#     # Cached metadata so we don't need to hit the filesystem on every render
#     original_filename = models.CharField(max_length=255, blank=True, default='')
#     file_kind         = models.CharField(max_length=20, blank=True, default='')  # image/pdf/doc/excel/zip
#     file_size         = models.BigIntegerField(default=0)

#     created_at = models.DateTimeField(auto_now_add=True)

#     def save(self, *args, **kwargs):
#         if not self.photo_code:
#             self.photo_code = generate_room_code()   # same ABC-123 format as rooms

#         if self.image and not self.original_filename:
#             self.original_filename = os.path.basename(self.image.name)
#             ext = os.path.splitext(self.original_filename)[1].lower()
#             self.file_kind = ALLOWED_EXTENSIONS.get(ext, 'other')
#             self.file_size = self.image.size

#         super().save(*args, **kwargs)

#     @property
#     def is_image(self):
#         return self.file_kind == 'image'

#     def __str__(self):
#         return f"{self.photo_code} ({self.original_filename or 'file'})"


# from django.db import models
# from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
# import random
# import string
# import uuid


# # ── Room code generator ──────────────────────────────────────────────────────

# def generate_room_code():
#     return ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))


# # ── Custom User ──────────────────────────────────────────────────────────────

# class UserManager(BaseUserManager):
#     def create_user(self, email, username, password=None):
#         if not email:
#             raise ValueError('Email is required')
#         if not username:
#             raise ValueError('Username is required')
#         user = self.model(
#             email=self.normalize_email(email),
#             username=username,
#         )
#         user.set_password(password)
#         user.save(using=self._db)
#         return user

#     def create_superuser(self, email, username, password=None):
#         user = self.create_user(email, username, password)
#         user.is_staff = True
#         user.is_superuser = True
#         user.save(using=self._db)
#         return user


# class User(AbstractBaseUser, PermissionsMixin):
#     email       = models.EmailField(unique=True)
#     username    = models.CharField(max_length=50, unique=True)
#     is_active   = models.BooleanField(default=True)
#     is_staff    = models.BooleanField(default=False)
#     created_at  = models.DateTimeField(auto_now_add=True)

#     objects = UserManager()

#     USERNAME_FIELD  = 'email'
#     REQUIRED_FIELDS = ['username']

#     def __str__(self):
#         return self.username


# # ── Room ─────────────────────────────────────────────────────────────────────

# class Room(models.Model):
#     LANGUAGE_CHOICES = [
#         ('python',      'Python'),
#         ('javascript',  'JavaScript'),
#         ('java',        'Java'),
#         ('cpp',         'C++'),
#         ('c',           'C'),
#         ('typescript',  'TypeScript'),
#         ('html',        'HTML'),
#         ('css',         'CSS'),
#         ('php',         'PHP'),
#         ('ruby',        'Ruby'),
#         ('go',          'Go'),
#         ('rust',        'Rust'),
#         ('sql',         'SQL'),
#         ('bash',        'Bash'),
#         ('plaintext',   'Plain Text'),
#     ]

#     room_code    = models.CharField(max_length=20, unique=True, default=generate_room_code)
#     title        = models.CharField(max_length=200, default='Untitled')
#     language     = models.CharField(max_length=50, choices=LANGUAGE_CHOICES, default='javascript')
#     content      = models.TextField(blank=True, default='')
#     created_at   = models.DateTimeField(auto_now_add=True)
#     updated_at   = models.DateTimeField(auto_now=True)
#     active_users = models.IntegerField(default=0)

#     def __str__(self):
#         return f"{self.room_code} ({self.language})"


# # ── User Room History (last 5 per user) ──────────────────────────────────────

# class UserRoomHistory(models.Model):
#     user         = models.ForeignKey(User, on_delete=models.CASCADE, related_name='history')
#     room_code    = models.CharField(max_length=20)
#     language     = models.CharField(max_length=50, default='javascript')
#     # Store only first 300 chars as a snippet preview
#     content_snippet = models.TextField(blank=True, default='')
#     visited_at   = models.DateTimeField(auto_now=True)

#     class Meta:
#         ordering = ['-visited_at']
#         unique_together = ('user', 'room_code')   # one row per user+room, updated on revisit

#     def __str__(self):
#         return f"{self.user.username} → {self.room_code}"

#     @classmethod
#     def record(cls, user, room):
#         """
#         Upsert history entry for this user+room.
#         After saving, delete any entries beyond the 5 most recent.
#         """
#         snippet = (room.content or '')[:300]

#         obj, _ = cls.objects.update_or_create(
#             user=user,
#             room_code=room.room_code,
#             defaults={
#                 'language': room.language,
#                 'content_snippet': snippet,
#             }
#         )

#         # Keep only 5 most recent — delete the rest
#         recent_ids = (
#             cls.objects
#             .filter(user=user)
#             .order_by('-visited_at')
#             .values_list('id', flat=True)[:5]
#         )
#         cls.objects.filter(user=user).exclude(id__in=list(recent_ids)).delete()
        
        
        
# class PhotoShare(models.Model):

#     photo_code = models.CharField(
#         max_length=8,
#         unique=True,
#         editable=False
#     )

#     image = models.ImageField(upload_to="photos/")

#     created_at = models.DateTimeField(auto_now_add=True)

#     def save(self,*args,**kwargs):

#         if not self.photo_code:
#             self.photo_code=str(uuid.uuid4())[:8]

#         super().save(*args,**kwargs)



from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.core.exceptions import ValidationError
import random
import string
import uuid
import os


# ── Room code generator ──────────────────────────────────────────────────────

def generate_room_code():
    """
    One simple code format for everything (code rooms AND shared files): ABC-123.
    Checks both tables so a room and a file never get the same code.
    (Name kept as generate_room_code because migration 0001 points to it.)
    """
    while True:
        letters = ''.join(random.choices(string.ascii_uppercase, k=3))
        digits  = ''.join(random.choices(string.digits, k=3))
        code = f"{letters}-{digits}"
        if not Room.objects.filter(room_code=code).exists() and \
           not PhotoShare.objects.filter(photo_code=code).exists():
            return code


# ── Custom User ──────────────────────────────────────────────────────────────

class UserManager(BaseUserManager):
    def create_user(self, email, username, password=None):
        if not email:
            raise ValueError('Email is required')
        if not username:
            raise ValueError('Username is required')
        user = self.model(
            email=self.normalize_email(email),
            username=username,
        )
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, username, password=None):
        user = self.create_user(email, username, password)
        user.is_staff = True
        user.is_superuser = True
        user.save(using=self._db)
        return user


class User(AbstractBaseUser, PermissionsMixin):
    email       = models.EmailField(unique=True)
    username    = models.CharField(max_length=50, unique=True)
    is_active   = models.BooleanField(default=True)
    is_staff    = models.BooleanField(default=False)
    created_at  = models.DateTimeField(auto_now_add=True)

    objects = UserManager()

    USERNAME_FIELD  = 'email'
    REQUIRED_FIELDS = ['username']

    def __str__(self):
        return self.username


# ── Room ─────────────────────────────────────────────────────────────────────

class Room(models.Model):
    LANGUAGE_CHOICES = [
        ('python',      'Python'),
        ('javascript',  'JavaScript'),
        ('java',        'Java'),
        ('cpp',         'C++'),
        ('c',           'C'),
        ('typescript',  'TypeScript'),
        ('html',        'HTML'),
        ('css',         'CSS'),
        ('php',         'PHP'),
        ('ruby',        'Ruby'),
        ('go',          'Go'),
        ('rust',        'Rust'),
        ('sql',         'SQL'),
        ('bash',        'Bash'),
        ('plaintext',   'Plain Text'),
    ]

    room_code    = models.CharField(max_length=20, unique=True, default=generate_room_code)
    title        = models.CharField(max_length=200, default='Untitled')
    language     = models.CharField(max_length=50, choices=LANGUAGE_CHOICES, default='javascript')
    content      = models.TextField(blank=True, default='')
    created_at   = models.DateTimeField(auto_now_add=True)
    updated_at   = models.DateTimeField(auto_now=True)
    active_users = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.room_code} ({self.language})"


# ── User Room History (last 5 per user) ──────────────────────────────────────

class UserRoomHistory(models.Model):
    user         = models.ForeignKey(User, on_delete=models.CASCADE, related_name='history')
    room_code    = models.CharField(max_length=20)
    language     = models.CharField(max_length=50, default='javascript')
    # Store only first 300 chars as a snippet preview
    content_snippet = models.TextField(blank=True, default='')
    visited_at   = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-visited_at']
        unique_together = ('user', 'room_code')   # one row per user+room, updated on revisit

    def __str__(self):
        return f"{self.user.username} → {self.room_code}"

    @classmethod
    def record(cls, user, room):
        """
        Upsert history entry for this user+room.
        After saving, delete any entries beyond the 5 most recent.
        """
        snippet = (room.content or '')[:300]

        obj, _ = cls.objects.update_or_create(
            user=user,
            room_code=room.room_code,
            defaults={
                'language': room.language,
                'content_snippet': snippet,
            }
        )

        # Keep only 5 most recent — delete the rest
        recent_ids = (
            cls.objects
            .filter(user=user)
            .order_by('-visited_at')
            .values_list('id', flat=True)[:5]
        )
        cls.objects.filter(user=user).exclude(id__in=list(recent_ids)).delete()


# ── PhotoShare (now generic FileShare: images, zip, docx, xlsx, pdf) ─────────

# Allowed extensions -> rough "kind" bucket, used for icon/preview logic in templates
ALLOWED_EXTENSIONS = {
    # images
    '.jpg':  'image',
    '.jpeg': 'image',
    '.png':  'image',
    '.gif':  'image',
    '.webp': 'image',
    # documents
    '.pdf':  'pdf',
    '.doc':  'doc',
    '.docx': 'doc',
    '.xls':  'excel',
    '.xlsx': 'excel',
    # archives
    '.zip':  'zip',
}

MAX_UPLOAD_SIZE_BYTES = 250 * 1024 * 1024  # 250 MB


def validate_file_extension(value):
    ext = os.path.splitext(value.name)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        allowed = ', '.join(sorted(ALLOWED_EXTENSIONS.keys()))
        raise ValidationError(f'Unsupported file type "{ext}". Allowed: {allowed}')


def validate_file_size(value):
    if value.size > MAX_UPLOAD_SIZE_BYTES:
        raise ValidationError(
            f'File too large ({value.size / (1024*1024):.1f} MB). Max allowed is 250 MB.'
        )


def upload_to_path(instance, filename):
    # keep original filename but namespace under photos/<photo_code-ish>/ to avoid collisions
    return f"shared_files/{uuid.uuid4().hex[:12]}_{filename}"


class PhotoShare(models.Model):
    """
    Originally images-only. Extended to support general file sharing:
    images, PDF, Word (.doc/.docx), Excel (.xls/.xlsx), and .zip archives.
    Same "upload → get code → share link" flow as before.
    
    
    
    """
    
    
    first_opened_at = models.DateTimeField(null=True, blank=True)

    photo_code = models.CharField(
        max_length=8,
        unique=True,
        editable=False
    )

    image = models.FileField(
        upload_to=upload_to_path,
        validators=[validate_file_extension, validate_file_size],
    )

    # Cached metadata so we don't need to hit the filesystem on every render
    original_filename = models.CharField(max_length=255, blank=True, default='')
    file_kind         = models.CharField(max_length=20, blank=True, default='')  # image/pdf/doc/excel/zip
    file_size         = models.BigIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.photo_code:
            self.photo_code = generate_room_code()   # same ABC-123 format as rooms

        if self.image and not self.original_filename:
            self.original_filename = os.path.basename(self.image.name)
            ext = os.path.splitext(self.original_filename)[1].lower()
            self.file_kind = ALLOWED_EXTENSIONS.get(ext, 'other')
            self.file_size = self.image.size

        super().save(*args, **kwargs)

    @property
    def is_image(self):
        return self.file_kind == 'image'

    @property
    def download_url(self):
        """
        Link for the Download button. On cloud storage the browser would just open the file,
        so ask the storage to send it as a download with the original file name.
        """
        name = self.original_filename or os.path.basename(self.image.name)
        try:
            return self.image.storage.url(
                self.image.name,
                parameters={'ResponseContentDisposition': f'attachment; filename="{name}"'},
            )
        except TypeError:          # local disk storage doesn't take parameters
            return self.image.url

    @classmethod
    def delete_expired(cls, hours=24):
        """Delete files older than `hours` (file + database row). Returns (count, bytes freed)."""
        from django.utils import timezone
        from datetime import timedelta
        count, freed = 0, 0
        for entry in cls.objects.filter(created_at__lt=timezone.now() - timedelta(hours=hours)):
            freed += entry.file_size or 0
            try:
                if entry.image:
                    entry.image.delete(save=False)
            except Exception:
                pass
            entry.delete()
            count += 1
        return count, freed

    def __str__(self):
        return f"{self.photo_code} ({self.original_filename or 'file'})"