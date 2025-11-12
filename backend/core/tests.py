from django.test import TestCase
from django.contrib.auth.models import User, Group
from core.models import District, Task, Submission, Profile
from rest_framework.test import APIClient
from django.urls import reverse

class BasicFlowTests(TestCase):
    def setUp(self):
        # groups
        Group.objects.get_or_create(name='hq')
        Group.objects.get_or_create(name='district')
        # users
        self.hq = User.objects.create_user('hquser', password='hqpass')
        g = Group.objects.get(name='hq'); self.hq.groups.add(g)
        self.district = District.objects.create(code='district_01', name='District 1')
        self.duser = User.objects.create_user('district_01', password='districtpass')
        g2 = Group.objects.get(name='district'); self.duser.groups.add(g2)
        Profile.objects.create(user=self.duser, district=self.district)
        # client
        self.client = APIClient()

    def test_task_create_and_submit_validation(self):
        # HQ login
        self.client.login(username='hquser', password='hqpass')
        resp = self.client.post('/api/tasks/', {'title':'T1','schema':{'columns':[{'field':'year','type':'text','required':True},{'field':'x','type':'number'}],'rows':[{'year':2024}]}, 'status':'published'}, format='json')
        self.assertEqual(resp.status_code, 201)
        task_id = resp.data['id']
        self.client.logout()
        # district login
        self.client.login(username='district_01', password='districtpass')
        # submit invalid (x should be number)
        resp2 = self.client.post('/api/submissions/submit/', {'task':task_id, 'data':[{'year':2024, 'x':'not-number'}]}, format='json')
        self.assertEqual(resp2.status_code, 400)
        # submit valid
        resp3 = self.client.post('/api/submissions/submit/', {'task':task_id, 'data':[{'year':2024, 'x':12}]}, format='json')
        self.assertIn(resp3.status_code, (200,201))
