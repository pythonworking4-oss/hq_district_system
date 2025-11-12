from django.core.management.base import BaseCommand
from django.contrib.auth.models import User, Group
from core.models import District, Task, Profile
from django.utils import timezone

class Command(BaseCommand):
    help = 'Seed demo data: admin user, HQ users, districts, district users, demo task with schema'

    def handle(self, *args, **options):
        # create groups
        for g in ['hq','district']:
            Group.objects.get_or_create(name=g)
        # create admin user
        if not User.objects.filter(username='admin').exists():
            admin = User.objects.create_superuser('admin','admin@example.com','adminpass')
            print('Created admin user (admin/adminpass)')
        # create HQ users
        if not User.objects.filter(username='hq_admin').exists():
            u = User.objects.create_user('hq_admin','hq_admin@example.com','hqpass', is_staff=True)
            g = Group.objects.get(name='hq'); u.groups.add(g)
            print('Created hq_admin')
        if not User.objects.filter(username='hq_user').exists():
            u = User.objects.create_user('hq_user','hq_user@example.com','hqpass', is_staff=True)
            g = Group.objects.get(name='hq'); u.groups.add(g)
            print('Created hq_user')
        # districts and district users
        district_names = [
            'Lahore','Sheikhupura','Nankana Sahib','Kasur','Gujranwala','Hafizabad','Gujrat','M.B. Din',
            'Sialkot','Narowal','Rawalpindi','Murree','Attock','Jhelum','Chakwal','Sargodha','Khushab',
            'Mianwali','Bhakkar','Faisalabad','Jhang','T.T Singh','Chiniot','Multan','Lodhran','Khanewal',
            'Vehari','Sahiwal','Okara','Pakpattan','D.G. Khan','Rajanpur','Muzaffargarh','Kot Addu','Layyah',
            'Bahawalpur','Bahawalnagar','R.Y. Khan'
        ]
        for i, name in enumerate(district_names, start=1):
            code = f'district_{i:02d}'
            district, _ = District.objects.get_or_create(code=code, defaults={'name':name})
            username = code
            if not User.objects.filter(username=username).exists():
                u = User.objects.create_user(username, f'{username}@example.com', 'districtpass')
                g = Group.objects.get(name='district')
                u.groups.add(g)
                Profile.objects.create(user=u, district=district)
                print(f'Created district user {username} -> {name}')
        # demo task with schema
        schema = {
            'columns': [
                {'field':'year','headerName':'Year','type':'text','editable':False},
                {'field':'crime_reported','headerName':'Crime Reported','type':'number','editable':True},
                {'field':'investigations','headerName':'Investigations','type':'number','editable':True},
            ],
            'rows': [{'year':2024},{'year':2025}]
        }
        Task.objects.get_or_create(title='Demo Task 2024-2025', defaults={'description':'Demo','status':'published','schema':schema,'published_by': User.objects.filter(username='hq_admin').first()})
        print('Seed complete')
