"""Create a small, repeatable dataset for local demonstration."""

from django.core.management.base import BaseCommand

from accounts.models import User
from projects.models import Project, Skill


class Command(BaseCommand):
    help = "Импортировать демонстрационных пользователей, проекты и навыки."

    def handle(self, *args, **options):
        demo_users = [
            ("Иван", "Петров", "ivan.demo@example.com"),
            ("Анна", "Смирнова", "anna.demo@example.com"),
            ("Максим", "Соколов", "maxim.demo@example.com"),
        ]
        users = []
        for first_name, last_name, email in demo_users:
            user, created = User.objects.get_or_create(
                email=email,
                defaults={"first_name": first_name, "last_name": last_name},
            )
            if created:
                user.set_password("DemoPass123!")
                user.save(update_fields=["password"])
            users.append(user)

        examples = [
            ("Планировщик задач", "Веб-приложение для совместного планирования задач.", users[0], ["Python", "Django", "PostgreSQL"]),
            ("Книжный клуб", "Сервис для поиска единомышленников и обсуждения книг.", users[1], ["Python", "Django", "JavaScript"]),
            ("Трекер привычек", "Приложение для отслеживания личных целей и привычек.", users[2], ["Python", "HTML", "CSS"]),
        ]
        for title, description, author, skill_names in examples:
            project, _ = Project.objects.get_or_create(
                title=title, author=author,
                defaults={"description": description},
            )
            project.members.add(author)
            for skill_name in skill_names:
                skill, _ = Skill.objects.get_or_create(name=skill_name)
                project.skills.add(skill)

        self.stdout.write(self.style.SUCCESS("Демонстрационные данные готовы."))
        self.stdout.write("Пароль для созданных демо-пользователей: DemoPass123!")
