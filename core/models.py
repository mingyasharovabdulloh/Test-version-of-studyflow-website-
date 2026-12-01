from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator


class Newsletter(models.Model):
    email = models.EmailField("Email", unique=True)
    discount = models.PositiveIntegerField("Chegirma (%)", default=30)
    promo_code = models.CharField("Promo-kod", max_length=30, default="STUDY30")
    email_sent = models.BooleanField("Xat yuborilgan", default=False)
    created_at = models.DateTimeField("Obuna bo‘lgan vaqt", auto_now_add=True)
    sent_at = models.DateTimeField("Xat yuborilgan vaqt", null=True, blank=True)

    def __str__(self):
        return self.email

    class Meta:
        verbose_name = "Obunachi"
        verbose_name_plural = "Obunachilar"
        ordering = ["-created_at"]


class StudentProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="student_profile",
        verbose_name="Foydalanuvchi",
    )
    created_at = models.DateTimeField("Ro‘yxatdan o‘tgan vaqt", auto_now_add=True)

    def __str__(self):
        return self.user.get_username()

    class Meta:
        verbose_name = "Talaba profili"
        verbose_name_plural = "Talaba profillari"


class Contact(models.Model):
    name = models.CharField("Ism", max_length=120)
    email = models.EmailField("Email")
    subject = models.CharField("Mavzu", max_length=200, blank=True)
    message = models.TextField("Xabar matni")
    is_read = models.BooleanField("O‘qilgan", default=False)
    created_at = models.DateTimeField("Yuborilgan vaqt", auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.email}"

    class Meta:
        verbose_name = "Xabar"
        verbose_name_plural = "Xabarlar"
        ordering = ['-created_at']


class Course(models.Model):

    CATEGORY_CHOICES = [
        ("code", "Dasturlash"),
        ("language", "Tillar"),
        ("design", "Dizayn"),
        ("career", "Karyera"),
    ]

    COVER_CHOICES = [
        ("cover_blue", "Ko'k"),
        ("cover_dark", "Qora"),
        ("cover_purple", "Binafsha"),
        ("cover_pink", "Pushti"),
        ("cover_red", "Qizil"),
    ]

    title = models.CharField(
        verbose_name="Kurs nomi",
        max_length=120
    )

    description = models.CharField(
        verbose_name="Kurs tavsifi",
        max_length=300
    )

    category = models.CharField(
        verbose_name="Kategoriya",
        max_length=20,
        choices=CATEGORY_CHOICES
    )

    level = models.CharField(
        verbose_name="Kurs darajasi",
        max_length=40
    )

    lessons = models.PositiveIntegerField(
        verbose_name="Darslar soni",
        validators=[MinValueValidator(1)]
    )

    duration = models.CharField(
        verbose_name="Kurs davomiyligi",
        max_length=40
    )

    emoji = models.CharField(
        verbose_name="Kurs emojisi",
        max_length=10,
        default="🎓"
    )

    cover_color = models.CharField(
        verbose_name="Muqova rangi",
        max_length=30,
        choices=COVER_CHOICES,
        default="cover_red"
    )

    image = models.ImageField(
        verbose_name="Kurs rasmi",
        upload_to="courses/",
        blank=True,
        null=True
    )

    is_published = models.BooleanField(
        verbose_name="Saytda e'lon qilish",
        default=False,
        db_index=True
    )

    telegram_sent = models.BooleanField(
        verbose_name="Telegramga yuborilgan",
        default=False,
        editable=False
    )

    telegram_message_id = models.BigIntegerField(
        verbose_name="Telegram xabar ID",
        null=True,
        blank=True,
        editable=False
    )

    created_at = models.DateTimeField(
        verbose_name="Yaratilgan vaqt",
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        verbose_name="Yangilangan vaqt",
        auto_now=True
    )

    def __str__(self):
        return self.title

    @property
    def telegram_status(self):
        if self.telegram_sent:
            return "Yuborilgan"

        if self.is_published:
            return "Yuborilmagan"

        return "Qoralama"

    class Meta:
        verbose_name = "Kurs"
        verbose_name_plural = "Kurslar"
        ordering = ["-created_at"]