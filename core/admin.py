from django.contrib import admin
from .models import *
from django.contrib import messages
from django.db import transaction
from .telegram import send_course_to_telegram

admin.site.site_header = 'StudyFlow boshqaruv paneli'
admin.site.site_title = 'StudyFlow Admin'
admin.site.index_title = 'Boshqaruv markazi'


@admin.register(Newsletter)
class NewsletterAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "email",
        "discount",
        "promo_code",
        "email_sent",
        "created_at",
        "sent_at",
    )

    list_filter = ("email_sent", "created_at")
    search_fields = ("email", "promo_code")
    readonly_fields = ("email_sent", "created_at", "sent_at")
    list_per_page = 20


admin.site.register(StudentProfile)


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "email",
        "subject",
        "is_read",
        "created_at",
    )
    list_filter = (
        "is_read",
        "created_at",
    )
    search_fields = (
        "name",
        "email",
        "subject",
    )
    list_editable = ("is_read",)
    readonly_fields = ("created_at",)
    ordering = ("-created_at",)


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "category",
        "lessons",
        "is_published",
        "telegram_sent",
        "created_at",
    )

    list_filter = (
        "category",
        "is_published",
        "telegram_sent",
    )

    search_fields = ("title", "description")

    readonly_fields = (
        "telegram_sent",
        "telegram_message_id",
        "created_at",
    )

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)

        if not obj.is_published or obj.telegram_sent:
            return

        course_id=obj.pk

        def publish_to_telegram():
            course=Course.objects.get(pk=course_id)

            if not course.is_published or course.telegram_sent:
                return

            try:
                message_id=send_course_to_telegram(course)

                Course.objects.filter(pk=course_id).update(
                    telegram_sent=True,
                    telegram_message_id=message_id
                )

                messages.success(
                    request,
                    "Kurs Telegram kanalga muvaffaqiyatli yuborildi ✅"
                )

            except Exception as error:
                messages.error(
                    request,
                    f"Kurs saqlandi, lekin Telegramga yuborilmadi ❌ : {error}"
                )

        transaction.on_commit(publish_to_telegram)