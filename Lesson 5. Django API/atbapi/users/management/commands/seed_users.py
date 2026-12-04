from django.core.management.base import BaseCommand

from users.models import CustomUser

SEED_USERS = [
    {'username': 'admin', 'email': 'admin@example.com', 'first_name': 'Admin', 'last_name': 'Demo',
     'is_staff': True, 'is_superuser': True},
    {'username': 'ivan', 'email': 'ivan@example.com', 'first_name': 'Іван', 'last_name': 'Петренко'},
    {'username': 'olena', 'email': 'olena@example.com', 'first_name': 'Олена', 'last_name': 'Коваль'},
]


class Command(BaseCommand):
    help = 'Створює демо-користувачів (ідемпотентно, ключ — email).'

    def add_arguments(self, parser):
        parser.add_argument('--password', default='Test12345!', help='Пароль для всіх демо-користувачів')

    def handle(self, *args, **options):
        password = options['password']
        created_count = 0
        for data in SEED_USERS:
            user, created = CustomUser.objects.get_or_create(email=data['email'], defaults=data)
            if created:
                user.set_password(password)
                user.save()
                created_count += 1
        self.stdout.write(self.style.SUCCESS(
            f'Створено користувачів: {created_count} із {len(SEED_USERS)}'
        ))
