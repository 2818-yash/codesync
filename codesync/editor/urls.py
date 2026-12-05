from django.urls import path, re_path
from . import views
from django.conf.urls.static import static

handler404 = 'editor.views.error_404'

urlpatterns = [
    # ── App ──
    path('',                        views.home,         name='home'),
    path('health/',                 views.health_view,  name='health'),
    path('new/',                    views.create_room,  name='create_room'),

    # ── Auth ──
    path('auth/signup/',            views.signup_view,  name='signup'),
    path('auth/login/',             views.login_view,   name='login'),
    path('auth/logout/',            views.logout_view,  name='logout'),

    # ── History ──
    path('api/history/',            views.history_view, name='history'),

    # ── File sharing ──
    path('share-photo/', views.share_photo, name='share_photo'),
    path('share/', views.share_photo, name='share_photo'),
    path('api/upload-photo/', views.upload_photo, name='upload_photo'),
    path('api/send-share-email/', views.send_share_email_view, name='send_share_email'),

    # ── Admin ──
    path('admin-tools/cleanup-files/', views.cleanup_files_view, name='cleanup_files'),

    # ── File download / image preview (works on Render without Nginx) ──
    re_path(r'^(?P<code>[A-Za-z]{3}-?\d{3}|[0-9a-f]{8})/download/$', views.shared_file_download, name='file_download'),
    re_path(r'^(?P<code>[A-Za-z]{3}-?\d{3}|[0-9a-f]{8})/raw/$',      views.shared_file_raw,      name='file_raw'),

    # ── ONE link format for everything: domain/ABC-123/ ──
    # Code room, image, pdf, zip... views.open_code figures out which one it is.
    re_path(r'^(?P<room_code>[A-Za-z]{3}-?\d{3})/$', views.open_code, name='editor'),

    # ── Old file links (a1b2c3d4) made before this change — keep them working ──
    re_path(r'^(?P<photo_code>[0-9a-f]{8})/$', views.photo_view, name='photo_view'),

    # ── Old room links (/editor/g21apa1msj/) made before this change ──
    path('editor/<str:room_code>/', views.editor_view, name='editor_legacy'),
]