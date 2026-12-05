import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from .models import Room, UserRoomHistory

# Track users per room: {room_code: {channel_name: user_info}}
room_users = {}


class EditorConsumer(AsyncWebsocketConsumer):

    async def connect(self):
        self.room_code = self.scope['url_route']['kwargs']['room_code']
        self.room_group_name = f'editor_{self.room_code}'

        # Give this connection a random color and short ID
        import random
        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7',
                  '#DDA0DD', '#98D8C8', '#F7DC6F', '#BB8FCE', '#85C1E9']
        self.user_color = random.choice(colors)
        self.user_id    = self.channel_name[-8:]

        # Join room group
        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()

        # Track user
        if self.room_code not in room_users:
            room_users[self.room_code] = {}
        room_users[self.room_code][self.channel_name] = {
            'id':    self.user_id,
            'color': self.user_color,
        }

        # Send current room state to the new user
        room = await self.get_room()
        if room:
            await self.send(text_data=json.dumps({
                'type':     'init',
                'content':  room.content,
                'language': room.language,
            }))

            # ── Record history if Django session has an authenticated user ──
            django_user = self.scope.get('user')
            if django_user and django_user.is_authenticated:
                await self.record_history(django_user, room)

        # Notify everyone about new user count
        await self.channel_layer.group_send(self.room_group_name, {
            'type':       'user_joined',
            'user_id':    self.user_id,
            'color':      self.user_color,
            'user_count': len(room_users.get(self.room_code, {})),
        })

    async def disconnect(self, close_code):
        if self.room_code in room_users:
            room_users[self.room_code].pop(self.channel_name, None)

        await self.channel_layer.group_send(self.room_group_name, {
            'type':       'user_left',
            'user_id':    self.user_id,
            'user_count': len(room_users.get(self.room_code, {})),
        })

        await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

    async def receive(self, text_data):
        data     = json.loads(text_data)
        msg_type = data.get('type')

        if msg_type == 'code_change':
            await self.save_content(data['content'])
            await self.channel_layer.group_send(self.room_group_name, {
                'type':    'code_update',
                'content': data['content'],
                'sender':  self.channel_name,
            })

        elif msg_type == 'language_change':
            await self.save_language(data['language'])
            await self.channel_layer.group_send(self.room_group_name, {
                'type':     'language_update',
                'language': data['language'],
                'sender':   self.channel_name,
            })

        elif msg_type == 'cursor_move':
            await self.channel_layer.group_send(self.room_group_name, {
                'type':    'cursor_update',
                'line':    data.get('line'),
                'col':     data.get('col'),
                'user_id': self.user_id,
                'color':   self.user_color,
                'sender':  self.channel_name,
            })

    # ── Group message handlers ────────────────────────────────────────────────

    async def code_update(self, event):
        if event['sender'] != self.channel_name:
            await self.send(text_data=json.dumps({
                'type':    'code_change',
                'content': event['content'],
            }))

    async def language_update(self, event):
        if event['sender'] != self.channel_name:
            await self.send(text_data=json.dumps({
                'type':     'language_change',
                'language': event['language'],
            }))

    async def cursor_update(self, event):
        if event['sender'] != self.channel_name:
            await self.send(text_data=json.dumps({
                'type':    'cursor_move',
                'line':    event['line'],
                'col':     event['col'],
                'user_id': event['user_id'],
                'color':   event['color'],
            }))

    async def user_joined(self, event):
        await self.send(text_data=json.dumps({
            'type':       'user_joined',
            'user_id':    event['user_id'],
            'color':      event['color'],
            'user_count': event['user_count'],
        }))

    async def user_left(self, event):
        await self.send(text_data=json.dumps({
            'type':       'user_left',
            'user_id':    event['user_id'],
            'user_count': event['user_count'],
        }))

    # ── DB helpers ────────────────────────────────────────────────────────────

    @database_sync_to_async
    def get_room(self):
        try:
            return Room.objects.get(room_code=self.room_code)
        except Room.DoesNotExist:
            return None

    @database_sync_to_async
    def save_content(self, content):
        Room.objects.filter(room_code=self.room_code).update(content=content)

    @database_sync_to_async
    def save_language(self, language):
        Room.objects.filter(room_code=self.room_code).update(language=language)

    @database_sync_to_async
    def record_history(self, user, room):
        UserRoomHistory.record(user, room)