import json
from channels.generic.websocket import AsyncWebsocketConsumer

class NotificationConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.channel_layer.group_add('notifications', self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard('notifications', self.channel_name)

    async def submission_event(self, event):
        payload = event.get('payload')
        await self.send(text_data=json.dumps({'event':'submission','payload':payload}))

    async def receive(self, text_data):
        await self.send(text_data=json.dumps({'echo': text_data}))

class TaskStatusConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        # clients can subscribe to task updates; optionally use querystring to scope
        await self.channel_layer.group_add('task_status', self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard('task_status', self.channel_name)

    async def task_update(self, event):
        payload = event.get('payload')
        await self.send(text_data=json.dumps({'event':'task_update','payload':payload}))
